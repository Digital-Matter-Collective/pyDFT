import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .exceptions import ConfigurationError
from .graphs_printer import plot_results
from .misc import make_report
from .results import EOSResults, LJResults, Result

_RESULTS_DEFAULTS: dict[str, bool | str] = {
    "save_data": True,
    "save_images": True,
    "show_images": False,
    "save_report": True,
    "path_to_save": "result",
}


@dataclass(frozen=True)
class SaveOptions:
    path: str
    save_data: bool
    save_images: bool
    show_images: bool
    save_report: bool


def normalize_results_config(config: dict) -> dict:
    """Add the documented defaults for the optional results section."""
    results_config: dict = config.setdefault("results", {})
    for name, default in _RESULTS_DEFAULTS.items():
        results_config.setdefault(name, default)
    return results_config


def _prepare_save_options(config: dict) -> SaveOptions:
    results_config = normalize_results_config(config)
    configured_path = results_config["path_to_save"]

    if not configured_path.strip():
        raise ConfigurationError("Results path_to_save must not be empty.")

    save_path = Path(configured_path)
    while True:
        try:
            save_path.mkdir(parents=True, exist_ok=True)
        except FileExistsError:
            save_path = save_path.with_name(f"{save_path.name}_")
            continue
        except OSError as exc:
            raise ConfigurationError(
                f"Could not create results directory '{save_path}': {exc}."
            ) from exc
        break

    return SaveOptions(
        path=str(save_path),
        save_data=results_config["save_data"],
        save_images=results_config["save_images"],
        show_images=results_config["show_images"],
        save_report=results_config["save_report"],
    )


def save_results(res: Result | LJResults | EOSResults, config: dict) -> None:
    """Save results and prints graphs

    Parameters
    ----------
    res : Result | LJResults | EOSResults
        results of calculation
    config : dict
        configuration parameters
    """
    if isinstance(res, Result):
        save_dft(res=res, config=config)
    elif isinstance(res, LJResults):
        save_LJ(res=res, config=config)
    elif isinstance(res, EOSResults):
        save_EOS(res=res, config=config)


def save_dft(res: Result, config: dict) -> None:
    """Save results of DFT calculation and prints graphs

    Parameters
    ----------
    res : Result
        results of calculation
    config : dict
        configuration parameters
    """

    options = _prepare_save_options(config)

    if options.save_report:
        report = make_report(config)
        path = os.path.join(options.path, 'report.json')
        with open(path, 'w') as f:
            json.dump(report, f, indent=4)
    if options.save_data:
        path = os.path.join(options.path, 'results')
        np.savez_compressed(
            path,
            rho=res.rho,
            Omega=res.Omega,
            alpha=res.alpha,
            z=res.z,
            rho_avg=res.rho_avg,
            N_ads=res.N_ads,
        )
    if options.save_images or options.show_images:
        path = os.path.join(options.path, 'Results')
        plot_results(
            res,
            show=options.show_images,
            save=options.save_images,
            save_path=path,
        )


def save_LJ(res: LJResults, config: dict) -> None:
    """Save results of LJ calculation and prints graphs

    Parameters
    ----------
    res : LJResults
        results of calculation
    config : dict
        configuration parameters
    """

    options = _prepare_save_options(config)

    if options.save_report:
        report = make_report(config)
        path = os.path.join(options.path, 'report.json')
        with open(path, 'w') as f:
            json.dump(report, f, indent=4)
    if options.save_data:
        path = os.path.join(options.path, 'results')
        np.savez_compressed(
            path,
            best_x=res.best_x,
            best_objF=res.best_objF,
            epsilon_ff=res.epsilon_ff,
            sigma_ff=res.sigma_ff,
        )
    if options.save_images or options.show_images:
        path = os.path.join(options.path, 'Results')
        plot_results(
            res,
            show=options.show_images,
            save=options.save_images,
            save_path=path,
        )


def save_EOS(res: EOSResults, config: dict) -> None:
    """Save results of bulk EOS calculation and prints graphs

    Parameters
    ----------
    res : EOSResults
        results of calculation
    config : dict
        configuration parameters
    """

    options = _prepare_save_options(config)

    if options.save_report:
        report = make_report(config)
        path = os.path.join(options.path, 'report.json')
        with open(path, 'w') as f:
            json.dump(report, f, indent=4)
    if options.save_data:
        path = os.path.join(options.path, 'results')
        np.savez_compressed(
            path,
            rho=res.rho,
            P=res.P,
            P_exp=res.P_exp,
        )
    if options.save_images or options.show_images:
        path = os.path.join(options.path, 'Results')
        plot_results(
            res,
            show=options.show_images,
            save=options.save_images,
            save_path=path,
        )
