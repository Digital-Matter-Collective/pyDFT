from pathlib import Path

import numpy as np

from ..lj_search import FittingArea, LJSearch, Particles
from ..misc import read_config

TESTS_DIR = Path(__file__).parent
REFERENCE_PATH = TESTS_DIR / "data_comparison" / "lj_codata_reference.npz"


def test_4():
    config_path = TESTS_DIR / "configs" / "test_4.json"
    config = read_config(config_path)
    config["fluid"]["isotherm_file"] = str(
        TESTS_DIR / "data_comparison" / "isotherm_fluid_data.csv"
    )
    area = FittingArea(
        config=config,
    )
    custom_st_p = Particles(NOP=3, NOD=2, area=area)
    custom_st_p.x = [
        np.array([281.472368639318, 3.90579193707562e-10]),
        np.array([212.698681629351, 3.91337585613902e-10]),
        np.array([263.235924622541, 3.09754040499941e-10]),
    ]
    search = LJSearch(config)
    result = search(custom_start_points=custom_st_p)
    with np.load(REFERENCE_PATH) as reference:
        true_x = reference["best_x"]
        true_objF = reference["best_objF"].item()

    np.testing.assert_allclose(
        result.best_x,
        true_x,
        rtol=1e-6,
        atol=0.0,
    )
    np.testing.assert_allclose(
        result.best_objF,
        true_objF,
        rtol=1e-6,
        atol=0.0,
    )
