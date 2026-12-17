from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest

from ..exceptions import ConvergenceError
from ..iterative_calc import PicardIterCalc


def test_picard_iteration_limit_raises_convergence_error() -> None:
    calculator = PicardIterCalc.__new__(PicardIterCalc)
    calculator.num = 3
    calculator.rho = np.full(3, 2.0)
    calculator.rho_bulk = np.ones(3)
    calculator.alpha = 0.5
    calculator.max_picard_iter = 1

    zeros = np.zeros(3)
    calculator.Inter = cast(
        Any,
        SimpleNamespace(
            delta=1.0,
            omega_3=zeros,
            omega_2=zeros,
            omega_1=zeros,
            omega_0=zeros,
            omega_2_vec=zeros,
            omega_1_vec=zeros,
            G=zeros,
            bV_ext=zeros,
            bmu_HS=0.0,
            bmu_att=0.0,
            c_sf=zeros,
            z=np.array([-1.0, 0.0, 1.0]),
        ),
    )
    calculator.f = cast(
        Any,
        SimpleNamespace(T=1.0, L=1.0, R=0.1),
    )

    with pytest.raises(
        ConvergenceError,
        match=r"iteration limit \(1\) exhausted",
    ):
        calculator()
