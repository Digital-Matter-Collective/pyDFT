"""Bulk equation of state (EOS) of a Lennard-Jones fluid.

Evaluates the pressure of a bulk fluid from fitted Lennard-Jones
parameters.
"""

import numpy as np
from numpy import ndarray

from .consts import (
    ATOMIC_MASS_CONSTANT_KG,
    AVOGADRO_CONSTANT_PER_MOL,
    BOLTZMANN_CONSTANT_J_PER_K,
)
from .fluid import _convert_molecular_mass
from .inverse_eos_for_ph_tr import inverse_eos_for_ph_tr
from .misc import read_isotherm
from .results import EOSResults, LJGraphData


def eos(
    T: float,
    rho: ndarray,
    m: float,
    sigma_ff: float,
    epsilon_ff: float,
    r_cut: float,
    T_c: float | None = None,
    P_phtr: float | None = None,
    rho_min: float | None = None,
    rho_max: float | None = None,
) -> ndarray:
    """Evaluates pressure for particular fluid in bulk at given
    temperature and density.

    Parameters
    ----------
    T : float
        System temperature, K.
    rho : ndarray
        Fluid density in the bulk, kg/m^3.
    m : float
        Mass of fluid molecule, in unified atomic mass unit.
    sigma_ff : float
        Scale Lennard-Jones fluid parameter, m.
    epsilon_ff : float
        Energy Lennard-Jones fluid parameter, K.
    r_cut : float
        Cut-off distance of Lennard-Jones potential, in sigma_ff units.
    T_c : float, optional
        Critical temperature, K. Required for the phase transition branch.
    P_phtr : float, optional
        Pressure of phase transition, MPa. Required for the phase
        transition branch.
    rho_min : float, optional
        Minimum density of the phase transition range, kg/m^3. Usually
        calculated by :func:`~pyDFT.inverse_eos_for_ph_tr.inverse_eos_for_ph_tr`
        at the pressure of phase transition.
    rho_max : float, optional
        Maximum density of the phase transition range, kg/m^3. Usually
        calculated by :func:`~pyDFT.inverse_eos_for_ph_tr.inverse_eos_for_ph_tr`
        at the pressure of phase transition.

    Notes
    -----
    If you want to use the function but don't know fluid parameters you
    can put ``sigma_ff = 3.5``, ``epsilon_ff = 100`` and ``r_cut = inf``.

    Returns
    -------
    ndarray
        Fluid pressure, Pa. Inside the phase transition range
        (``T < T_c`` and ``rho_min <= rho <= rho_max``) the pressure is
        set to the phase transition pressure.
    """
    rho = np.asarray(rho, dtype=float)

    # parameters convertion
    epsilon_ff_dimless = epsilon_ff / T  # to dimensionless parameter
    m_kg = m * ATOMIC_MASS_CONSTANT_KG  # atomic mass unit to kg
    rho_num = rho / m_kg  # kg/m^3 to 1/m^3
    r_cut_m = r_cut * sigma_ff  # sigma_ff units to meter

    # fluid characterization
    R = 0.5 * sigma_ff  # radius of fluid particle model
    V_p = (4 * np.pi * R**3) / 3  # volume of fluid particle model
    eta = rho_num * V_p  # packaging fraction
    Attr = (
        (16 / 3)
        * np.pi
        * epsilon_ff_dimless
        * sigma_ff**3
        * (
            -(2**1.5) / 3
            + ((sigma_ff / r_cut_m) ** 3 - (1 / 3) * (sigma_ff / r_cut_m) ** 9)
        )
    )
    # integrated attractive interaction potential

    # pressure
    k_B = BOLTZMANN_CONSTANT_J_PER_K
    P_id = rho_num * k_B * T  # ideal term
    P_hs = (
        rho_num * k_B * T * ((1 + 2 * eta + 3 * eta**2) / (1 - eta) ** 2 - 1)
    )  # hard sphere term by Carnahan-Starling
    P_att = 0.5 * rho_num * k_B * T * (rho_num * Attr)  # attractive term

    P = P_id + P_hs + P_att  # fluid pressure

    if (T_c is not None) and (P_phtr is not None):
        in_transition = (
            (T < T_c)
            & (rho_min is not None)
            & (rho_max is not None)
            & (rho_min <= rho)
            & (rho <= rho_max)
        )
        P = np.where(in_transition, P_phtr * 1e6, P)

    return P


class EOSCheck:
    """Bulk EOS evaluation from a configuration.

    Python port of the ``eos_check1.m`` validation script: evaluates
    the bulk pressure of a fluid from fitted Lennard-Jones parameters
    and compares it against experimental isotherm data.
    """

    T: float
    """system temperature, K"""
    T_c: float
    """critical fluid temperature, K"""
    m: float
    """mass of fluid molecule, in kg"""
    m_dalton: float
    """mass of fluid molecule, in unified atomic mass unit"""
    sigma_ff: float
    """scale Lennard-Jones fluid parameter, m"""
    epsilon_ff: float
    """energy Lennard-Jones fluid parameter, K"""
    r_cut: float
    """cut-off distance of Lennard-Jones potential, in sigma_ff units"""
    P_phtr: float | None
    """phase transition pressure, MPa"""
    rho_min: float | None
    """minimum density of the phase transition range, kg/m^3"""
    rho_max: float | None
    """maximum density of the phase transition range, kg/m^3"""

    def __init__(self, config: dict) -> None:
        """EOSCheck class constructor.

        Parameters
        ----------
        config : dict
            configuration parameters
        """
        config_fluid = config["fluid"]
        config_calc = config["calc_misc"]

        self.T = config_fluid["T"]
        self.T_c = config_fluid["T_c"]
        self.sigma_ff = config_fluid["sigma_ff"]
        self.epsilon_ff = config_fluid["epsilon_ff"]

        self.m, self.m_dalton = _convert_molecular_mass(
            config_fluid["mol_mass"]
        )

        r_cut = config_calc["r_cut"]
        self.r_cut = np.inf if r_cut == "inf" else float(r_cut)

        self.P_phtr = config_calc.get("P_phtr")
        self.rho_min = config_calc.get("rho_min")
        self.rho_max = config_calc.get("rho_max")

        self.config = config

    def __call__(self) -> EOSResults:
        """Evaluate the bulk EOS and compare with experimental data.

        Returns
        -------
        EOSResults
            results of calculation
        """
        isotherm_data = read_isotherm(self.config)

        # system density, kg/m^3 (isotherm density is in mol/l)
        rho_bulk = (
            isotherm_data[:, 2] * AVOGADRO_CONSTANT_PER_MOL * 1e3 * self.m
        )
        # system pressure, MPa -> Pa
        P_exp = isotherm_data[:, 1] * 1e6

        rho_min, rho_max = self._phase_transition_bounce(
            rho_bulk, isotherm_data
        )

        P = eos(
            T=self.T,
            rho=rho_bulk,
            m=self.m_dalton,
            sigma_ff=self.sigma_ff,
            epsilon_ff=self.epsilon_ff,
            r_cut=self.r_cut,
            T_c=self.T_c,
            P_phtr=self.P_phtr,
            rho_min=rho_min,
            rho_max=rho_max,
        )

        result = EOSResults(rho=rho_bulk, P=P, P_exp=P_exp)
        result.graphs_data["PVT"] = LJGraphData(
            x=rho_bulk,
            y=P * 1e-6,
            x_label="Density, kg/m$^3$",
            y_label="Pressure, MPa",
            legend="DFT EOS",
            x_exp=rho_bulk,
            y_exp=P_exp * 1e-6,
            legend_exp="NIST data",
        )
        return result

    def _phase_transition_bounce(
        self, rho_bulk: ndarray, isotherm_data: ndarray
    ) -> tuple[float | None, float | None]:
        """Resolve the phase transition density range.

        Uses the densities provided in the configuration. If they are
        not provided, they are calculated with the inverse EOS function
        from the vapour and liquid branch points of the isotherm data,
        the same way as in the Lennard-Jones parameters search.

        Parameters
        ----------
        rho_bulk : ndarray
            fluid density in the bulk, kg/m^3
        isotherm_data : ndarray
            experimental isotherm data

        Returns
        -------
        tuple[float | None, float | None]
            rho_min and rho_max of the phase transition range, kg/m^3
        """
        if (
            self.P_phtr is None
            or self.T >= self.T_c
            or (self.rho_min is not None and self.rho_max is not None)
        ):
            return self.rho_min, self.rho_max

        n_vapour = int(isotherm_data[0, 3])
        rho_0_v = rho_bulk[0]
        rho_0_l = rho_bulk[n_vapour + 10]

        r_cut_m = self.r_cut * self.sigma_ff

        rho_min = inverse_eos_for_ph_tr(
            self.T,
            self.P_phtr * 1e6,
            self.m,
            self.sigma_ff,
            self.epsilon_ff / self.T,
            r_cut_m,
            rho_0_v,
        )
        rho_max = inverse_eos_for_ph_tr(
            self.T,
            self.P_phtr * 1e6,
            self.m,
            self.sigma_ff,
            self.epsilon_ff / self.T,
            r_cut_m,
            rho_0_l,
        )
        return rho_min, rho_max
