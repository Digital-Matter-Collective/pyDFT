import json

import numpy as np

from .config_validation import validate_config
from .exceptions import ConfigurationReadError


def read_config(filepath: str) -> dict:
    """Reads config

    Parameters
    ----------
    filepath : str
        path to config file

    Returns
    -------
    dict
        config in dictionary form
    """
    try:
        with open(filepath, 'r', encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ConfigurationReadError(
            f"Invalid JSON in configuration file '{filepath}': {exc}."
        ) from exc
    except FileNotFoundError as exc:
        raise ConfigurationReadError(
            f"Configuration file not found: '{filepath}'."
        ) from exc
    except PermissionError as exc:
        raise ConfigurationReadError(
            f"Permission denied while reading configuration file '{filepath}'."
        ) from exc
    except OSError as exc:
        raise ConfigurationReadError(
            f"Could not read configuration file '{filepath}': {exc}."
        ) from exc

    if not isinstance(data, dict):
        raise ConfigurationReadError(
            f"Configuration file '{filepath}' must contain a JSON object."
        )

    validation(config=data, name=filepath)
    return data


def make_report(config: dict) -> dict:
    """Makes report from config. Strips out unnecessary parameters.

    Parameters
    ----------
    config : dict
        configuration parameters

    Returns
    -------
    dict
        Report dictionary.
    """
    data = config
    report = {}
    for key in ["fluid", "solid", "calc_misc", "NM_params"]:
        if key in data.keys():
            report[key] = data[key]
    return report


def read_isotherm(config: dict) -> np.ndarray:
    """Read isotherm data from a file.

    Data must be prepared according to
    ``misc_scripts/prepare_NIST_data.py``.

    Parameters
    ----------
    config : dict
        Parameters config.

    Returns
    -------
    np.ndarray
        Experimental data.
    """
    isotherm_path = config["fluid"]["isotherm_file"]

    isotherm_data = np.loadtxt(
        isotherm_path, delimiter=',', skiprows=1, dtype=float
    )
    return isotherm_data


def validation(config: dict, name: str) -> None:
    """Chooses validation type for config and runs validate_config.

    Parameters
    ----------
    config : dict
        config to validate
    config : str
        config filename
    """
    if "NM_params" in config.keys():
        validate_config(config=config, config_type="LJ", config_path=name)
        return
    if "isotherm_file" in config.get("fluid", {}):
        validate_config(config=config, config_type="EOS", config_path=name)
        return
    if "multiprocessing" in config.keys():
        if "configs_directory" in config["multiprocessing"]:
            validate_config(
                config=config, config_type="DFT_dir_run", config_path=name
            )
            return
        else:
            base_config = without_keys(config, ["multiprocessing"])
            multirun_config = without_keys(config, list(base_config.keys()))
            validate_config(base_config, "DFT", config_path=name)
            validate_config(multirun_config, "DFT_multirun", config_path=name)
            return
    dft_keys = ["fluid", "solid", "calc_misc"]
    if all(key in config.keys() for key in dft_keys):
        validate_config(config, "DFT", config_path=name)
        return
    else:
        validate_config(config, "Unknown", config_path=name)


def without_keys(d: dict, keys: list) -> dict:
    """Copies dictionary, excluding mentioned keys

    Parameters
    ----------
    d : dict
        Dictionary to copy
    keys : list
        keys to exclude

    Returns
    -------
    dict
        Dictionary without keys
    """
    return {x: d[x] for x in d if x not in keys}
