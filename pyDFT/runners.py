from copy import deepcopy
from multiprocessing import Pool, cpu_count
from numbers import Real
from pathlib import Path
from typing import Callable

import numpy as np
from tqdm import tqdm

from .eos import EOSCheck
from .exceptions import (
    ConfigurationError,
    ConfigurationReadError,
    NumericalError,
)
from .fluid import Fluid
from .interactions import Interaction
from .iterative_calc import PicardIterCalc
from .lj_search import LJSearch
from .misc import read_config, without_keys
from .results import EOSResults, LJResults, Result
from .saver import normalize_results_config, save_results
from .solid import Solid


def run_exp(config: dict) -> Result:
    """Runs single experiment

    Parameters
    ----------
    config : dict
        configuration parameters

    Returns
    -------
    _type_
        results of calculation
    """
    fluid = Fluid(config)
    solid = Solid(config)
    Inter = Interaction(solid, fluid, config)
    iterative_calc = PicardIterCalc(solid, fluid, Inter, config)
    result = iterative_calc()
    save_results(result, config)
    return result


def run_all(
    config_path: str, show_graphs_override: bool = False
) -> Result | list[Result]:
    """Runs experiments. Automatically chooses
    multiprocessing or single-threaded run
    depending on config.

    Parameters
    ----------
    config_path : str
        path to config file
    show_graphs_override: bool
        If set to true script will attempt to show graphs  in parallel run.
        False by defaults.

    Returns
    -------
    Result | list[Result]
        result of single run or list of results of all runs
    """

    config = read_config(config_path)
    config_pool: list[dict] = []
    n_processes = None
    results_config = normalize_results_config(config)
    results_config["show_images"] = show_graphs_override

    if "multiprocessing" in config.keys():
        multiproc_config = config["multiprocessing"]
        base_config = without_keys(config, ["multiprocessing"])
        if ("process_number" in multiproc_config.keys()) and (
            multiproc_config["process_number"] > 0
        ):
            n_processes = multiproc_config["process_number"]
        if "configs_directory" in multiproc_config.keys():
            config_pool, full_num_of_calc = make_pool_dir(
                multiproc_config, base_config
            )
        else:
            config_pool, full_num_of_calc = make_pool_parameters(
                multiproc_config, base_config
            )

        if len(config_pool) != full_num_of_calc:
            raise NumericalError(
                "Internal error."
                "Wrong number of configurations for parallel run.",
            )
    else:
        return run_exp(config)

    return custom_imap_unordered(run_exp, config_pool, n_processes)


def make_pool_dir(
    multiproc_config: dict, base_config: dict
) -> tuple[list, int]:
    """Make config pool in case of variable parameters

    Parameters
    ----------
    multiproc_config : _type_
        Config with parameters
    base_config : _type_
        base config for pool generation

    Returns
    -------
    config_pool, full_num_of_calc
        config pool and number of calculations
    """
    path_dir = Path(multiproc_config["configs_directory"])
    config_pool: list[dict] = []

    try:
        if not path_dir.exists():
            raise FileNotFoundError(path_dir)
        if not path_dir.is_dir():
            raise NotADirectoryError(path_dir)
        config_paths = sorted(
            (
                path
                for path in path_dir.iterdir()
                if path.is_file() and path.suffix.lower() == ".json"
            ),
            key=lambda path: path.name,
        )
    except OSError as exc:
        raise ConfigurationReadError(
            f"Could not read configuration directory '{path_dir}': {exc}."
        ) from exc

    for config_path in config_paths:
        config = read_config(str(config_path))
        if "results" in base_config:
            results_config = deepcopy(config.get("results", {}))
            results_config.update(deepcopy(base_config["results"]))
            config["results"] = results_config
        else:
            results_config = normalize_results_config(config)
            results_config["show_images"] = False

        results_path = (
            Path(results_config["path_to_save"])
            / "multirun_dir_results"
            / config_path.stem
        )
        results_config["path_to_save"] = str(results_path)
        config_pool.append(config)

    full_num_of_calc = len(config_pool)

    return config_pool, full_num_of_calc


def make_pool_parameters(
    multiproc_config: dict, base_config: dict
) -> tuple[list, int]:
    """Make config pool in case of variable parameters

    Parameters
    ----------
    multiproc_config : _type_
        Config with parameters
    base_config : _type_
        base config for pool generation

    Returns
    -------
    config_pool, full_num_of_calc
        config pool and number of calculations
    """
    num_variable_params = len(multiproc_config["run_parameters"])
    full_num_of_calc = 1
    ranges: list[np.ndarray] = []
    param_keys: list[str] = []
    param_subclasses: list[str] = []
    iterators: list[int] = []
    for i in range(num_variable_params):
        params = multiproc_config["run_parameters"][i]
        param_subclasses.append(params["subclass_of_variable_parameter"])
        param_keys.append(params["name_of_variable_parameter"])
        min = params["min_value"]
        max = params["max_value"]
        num_points = int(params["num_bins"]) + 1
        points: np.ndarray
        if "lin" == params["type_of_spacing"]:
            points = np.linspace(min, max, num_points)
        if "log" == params["type_of_spacing"]:
            points = np.logspace(
                np.log10(min), np.log10(max), num_points, base=10
            )
        ranges.append(points)
        iterators.append(num_points)
        full_num_of_calc *= num_points
        _set_variable_parameter(
            base_config,
            section=param_subclasses[i],
            parameter=param_keys[i],
            value=ranges[i][0],
        )
    base_config["results"]["path_to_save"] += "/multirun_results"

    config_pool = recursive_config_generation(
        ranges,
        param_keys,
        param_subclasses,
        len(param_keys) - 1,
        base_config,
    )

    return config_pool, full_num_of_calc


def _set_variable_parameter(
    config: dict,
    section: str,
    parameter: str,
    value: Real,
) -> None:
    """Set a numeric parameter after validating its configuration path."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ConfigurationError(
            f"Variable parameter '{section}.{parameter}' must be numeric."
        )
    numeric_value = float(value)
    if not np.isfinite(numeric_value):
        raise ConfigurationError(
            f"Variable parameter '{section}.{parameter}' must be finite."
        )

    try:
        section_config = config[section]
    except KeyError as exc:
        raise ConfigurationError(
            f"Unknown variable-parameter section '{section}'."
        ) from exc

    if not isinstance(section_config, dict):
        raise ConfigurationError(
            f"Variable-parameter section '{section}' must be an object."
        )

    try:
        current_value = section_config[parameter]
    except KeyError as exc:
        raise ConfigurationError(
            f"Unknown variable parameter '{section}.{parameter}'."
        ) from exc

    if parameter == "density":
        if not isinstance(current_value, dict):
            raise ConfigurationError(
                f"Variable parameter '{section}.density' must be an object "
                "containing a numeric 'value'."
            )
        density_value = current_value.get("value")
        if isinstance(density_value, bool) or not isinstance(
            density_value, Real
        ):
            raise ConfigurationError(
                f"Variable parameter '{section}.density.value' must be numeric."
            )
        current_value["value"] = numeric_value
        return

    if isinstance(current_value, bool) or not isinstance(current_value, Real):
        raise ConfigurationError(
            f"Variable parameter '{section}.{parameter}' must reference "
            "a numeric value."
        )
    section_config[parameter] = numeric_value


def run_LJ(config_path: str) -> LJResults:
    """_summary_

    Parameters
    ----------
    config_path : str
        Path to config file.

    Returns
    -------
    ResultLJ
        results of calculation
    """
    config = read_config(config_path)
    search = LJSearch(config)
    result = search()
    result.print()
    save_results(result, config)
    return result


def run_cDFT_EOS(config_path: str) -> EOSResults:
    """Evaluates the bulk equation of state of a fluid from fitted
    Lennard-Jones parameters and compares it with experimental
    isotherm data.

    Parameters
    ----------
    config_path : str
        Path to config file.

    Returns
    -------
    EOSResults
        results of calculation
    """
    config = read_config(config_path)
    eos_check = EOSCheck(config)
    result = eos_check()
    result.print()
    save_results(result, config)
    return result


def recursive_config_generation(
    ranges: list[np.ndarray],
    param_keys: list[str],
    param_subclasses: list[str],
    position: int,
    base_config: dict,
) -> list[dict]:
    """Generator for config pool in case of variable parameters.

    Parameters
    ----------
    ranges : list[np.ndarray]
        ranges of parameters
    param_keys : list[str]
        keys of parameters in config file
    param_subclasses : list[str]
        keys of parameters blocks (e.g. "fluid")
    position : int
        position (needed to end recursion)
    base_config : dict
        base config for pool generation

    Returns
    -------
    list[dict]
        config pool
    """
    pool: list[dict] = []
    if position > 0:
        for i in range(len(ranges[position])):
            new_base = deepcopy(base_config)
            _set_variable_parameter(
                new_base,
                section=param_subclasses[position],
                parameter=param_keys[position],
                value=ranges[position][i],
            )
            new_base["results"]["path_to_save"] += (
                "/"
                + param_subclasses[position]
                + "_"
                + param_keys[position]
                + "_"
                + str(ranges[position][i])
            )
            extention = recursive_config_generation(
                ranges,
                param_keys,
                param_subclasses,
                position - 1,
                new_base,
            )
            pool.extend(extention)
    elif 0 == position:
        for i in range(len(ranges[position])):
            new_base = deepcopy(base_config)
            _set_variable_parameter(
                new_base,
                section=param_subclasses[position],
                parameter=param_keys[position],
                value=ranges[position][i],
            )
            new_base["results"]["path_to_save"] += (
                "/"
                + param_subclasses[position]
                + "_"
                + param_keys[position]
                + "_"
                + str(ranges[position][i])
            )
            pool.append(new_base)

    return pool


def custom_imap_unordered(
    func: Callable, args: list, n_processes: int | None = None
) -> list[Result]:
    """Custom multiprocessing.Pool runner,
    merged with tqdm for progress tracking.

    Parameters
    ----------
    func : Callable
        runner function
    args : list
        list of configs
    n_processes : int, optional
        number of parallel processes to spawn.

        Half of the available CPUs minus one will be used if not provided.
        The value is limited to the range from one to the number of tasks.

        Depending on your CPU configuration this may not be
        optimal.

    Returns
    -------
    list[Result]
        List with results of calculation.
    """

    if not args:
        return []

    n_processes = _resolve_process_count(len(args), n_processes)

    results = []
    with (
        Pool(n_processes) as p,
        tqdm(total=len(args), desc="Runs completed", ncols=200) as pbar,
    ):
        for result in p.imap_unordered(func, args):
            results.append(result)
            pbar.update()
    return results


def _resolve_process_count(
    task_count: int, requested_processes: int | None
) -> int:
    """Choose a positive process count that does not exceed task count."""
    if task_count < 1:
        return 0

    if requested_processes is None:
        requested_processes = cpu_count() // 2 - 1

    return min(max(1, requested_processes), task_count)
