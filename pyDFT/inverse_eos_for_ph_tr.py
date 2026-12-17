import numpy as np
from scipy.optimize import fsolve

from .consts import BOLTZMANN_CONSTANT_J_PER_K


def inverse_eos_for_ph_tr(
    T: float,
    P_phtr: float,
    m: float,
    sigma_ff: float,
    epsilon_ff: float,
    r_cut: float,
    rho_0: float,
) -> float:
    """Method to calculate inverse EOS from experimental data.

    Parameters
    ----------
    T : float
        Temperature of the system.
    P_phtr : float
        Pressure of phase transition.
    m : float
        Molecular mass.
    sigma_ff : float
        Distance at which the particle-particle potential energy is zero in
        Lennard-Jones potential.
    epsilon_ff : float
        Lennard-Jones potential well depth.
    r_cut : float
        Cut-off distance of Lennard-Jones potential.
    rho_0 : float
        Density.

    Returns
    -------
    float
        Density. Usually minimum or maximum density in phase transition.
    """

    rho_0 = rho_0 / m
    R = 0.5 * sigma_ff
    V_p: float = (4.0 * np.pi * R**3) / 3.0
    Attr: float = (
        (16.0 / 3.0)
        * np.pi
        * epsilon_ff
        * (sigma_ff**3)
        * (
            -(2.0 ** (1.5)) / 3.0
            + ((sigma_ff / r_cut) ** 3 - (1.0 / 3.0) * (sigma_ff / r_cut) ** 9)
        )
    )

    def P_obj(rho_obj: float) -> float:
        return P_phtr - rho_obj * BOLTZMANN_CONSTANT_J_PER_K * T * (
            (1 + 2 * rho_obj * V_p + 3 * rho_obj * V_p * rho_obj * V_p)
            / (1 - rho_obj * V_p) ** 2
            + 0.5 * (rho_obj * Attr)
        )

    rho_obj_solution = fsolve(P_obj, rho_0)[0]
    rho = rho_obj_solution * m
    return float(rho)
