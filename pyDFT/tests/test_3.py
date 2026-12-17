from pathlib import Path

import numpy as np

from ..fluid import Fluid
from ..interactions import Interaction
from ..iterative_calc import PicardIterCalc
from ..misc import read_config
from ..solid import Solid

TESTS_DIR = Path(__file__).parent


def test_1():
    config_path = TESTS_DIR / "configs" / "test_3.json"
    config = read_config(config_path)
    f = Fluid(config)
    s = Solid(config)
    inter = Interaction(s, f, config)
    ic = PicardIterCalc(s, f, inter, config)
    result = ic()

    with np.load(
        TESTS_DIR / "data_comparison" / "results_test_3_codata.npz"
    ) as reference_data:
        rho = reference_data["rho"].reshape(-1)
        Omega = reference_data["Omega"].reshape(-1)
        alpha = reference_data["alpha"]
    delta_Omega = abs((Omega[-1] - result.Omega[-1]) / Omega[-1])
    delta_rho_mean = np.mean(abs((result.rho - rho) / rho))
    delta_rho_median = np.median(abs((result.rho - rho) / rho))
    delta_alpha = abs((alpha - result.alpha) / alpha)

    Omega_matches = delta_Omega < 1e-12
    rho_mean_roughly_matches = delta_rho_mean < 1.4e-5
    rho_median_roughly_matches = delta_rho_median < 1e-10
    alpha_matches = delta_alpha < 1e-12

    assert Omega_matches, delta_Omega
    assert rho_mean_roughly_matches, delta_rho_mean
    assert rho_median_roughly_matches, delta_rho_median
    assert alpha_matches, delta_alpha
