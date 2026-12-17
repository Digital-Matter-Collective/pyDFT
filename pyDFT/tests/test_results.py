import numpy as np
import pytest

from ..lj_search import BBParameters, FittingArea, NMParams, Particles
from ..results import LJGraphData, LJResults, Result


def _make_graph_data() -> LJGraphData:
    return LJGraphData(
        x=np.array([0.0]),
        y=np.array([1.0]),
        x_label="x",
        y_label="y",
        legend="data",
    )


def test_lj_results_instances_have_independent_mutable_state() -> None:
    first = LJResults()
    second = LJResults()

    first.save_point(objF=1.0, iter=1)
    first.graphs_data["test"] = _make_graph_data()

    assert second.objF == []
    assert second.iterations == []
    assert second.graphs_data == {}


def test_lj_graph_data_initializes_all_fields() -> None:
    graph_data = _make_graph_data()

    assert isinstance(graph_data.x, np.ndarray)
    assert isinstance(graph_data.y, np.ndarray)
    assert graph_data.x_label == "x"
    assert graph_data.y_label == "y"
    assert graph_data.legend == "data"
    assert graph_data.x_exp is None
    assert graph_data.y_exp is None
    assert graph_data.legend_exp is None


def test_lj_graph_data_requires_complete_experimental_data() -> None:
    with pytest.raises(
        ValueError,
        match="must be provided together",
    ):
        LJGraphData(
            x=np.array([0.0]),
            y=np.array([1.0]),
            x_label="x",
            y_label="y",
            legend="data",
            x_exp=np.array([0.0]),
        )


def test_nm_params_uses_default_calls_max() -> None:
    config = {
        "NM_params": {
            "alpha": 1.0,
            "gamma": 2.0,
            "rho": 0.5,
            "sigma": 0.5,
        }
    }

    assert NMParams(config).calls_max == 1000


def test_bb_parameters_accepts_integer_r_cut() -> None:
    isotherm_data = np.array([[600.0, 1.0, 1.0, 0.0]])
    config = {
        "fluid": {"T_c": 500.0},
        "calc_misc": {"r_cut": 5},
    }

    parameters = BBParameters(isotherm_data, config)

    assert parameters.r_cut == 5.0


def test_fitting_area_instances_have_independent_arrays() -> None:
    config = {
        "calc_misc": {
            "e_min": 200.0,
            "e_max": 300.0,
            "s_min": 3.0,
            "s_max": 4.0,
        }
    }
    first = FittingArea(config)
    second = FittingArea(config)

    first.min[0] = 0.0
    first.max[0] = 0.0
    first.V[0] = 1.0

    assert second.min[0] == 200.0
    assert second.max[0] == 300.0
    assert second.V[0] == 0.0


def test_particles_instances_have_independent_mutable_state() -> None:
    config = {
        "calc_misc": {
            "e_min": 200.0,
            "e_max": 300.0,
            "s_min": 3.0,
            "s_max": 4.0,
        }
    }
    area = FittingArea(config)
    first = Particles(NOP=3, NOD=2, area=area)
    second = Particles(NOP=3, NOD=2, area=area)

    first.objF[0] = 1.0
    first.centroid_point[0] = 1.0
    first.x.append(first.x[0])

    assert second.objF == [0.0, 0.0, 0.0]
    assert second.centroid_point[0] == 0.0
    assert len(second.x) == 3


def test_result_initializes_all_fields() -> None:
    result = Result(num=3, num_iter=2)

    assert result.rho.shape == (3,)
    assert result.Omega.shape == (2,)
    assert result.z.shape == (3,)
