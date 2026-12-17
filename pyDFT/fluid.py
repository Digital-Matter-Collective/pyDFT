from numpy import pi

from .config_validation import require_config_section
from .consts import (
    ATOMIC_MASS_CONSTANT_KG,
    BOLTZMANN_CONSTANT_J_PER_K,
    REDUCED_PLANCK_CONSTANT_J_S,
)
from .exceptions import ConfigurationError


def _convert_molecular_mass(mass: dict) -> tuple[float, float]:
    """Return molecular mass in kilograms per molecule and in daltons."""
    unit = mass["unit"]
    value = float(mass["value"])

    if unit in {"dalton", "gmol"}:
        mass_dalton = value
        mass_kg = mass_dalton * ATOMIC_MASS_CONSTANT_KG
    elif unit == "kg":
        mass_kg = value
        mass_dalton = mass_kg / ATOMIC_MASS_CONSTANT_KG
    elif unit == "g":
        mass_kg = value / 1000.0
        mass_dalton = mass_kg / ATOMIC_MASS_CONSTANT_KG
    else:
        raise ConfigurationError(f"Unsupported molecular mass unit '{unit}'.")

    return mass_kg, mass_dalton


class Fluid:
    """
    Fluid - Class of fluid parameters
    """

    R: float
    """radius of the fluid molecule; [m]"""
    T: float
    """temperature of the system; [K]"""
    eta: float
    """dimensionless density in the bulk"""
    epsilon_ff: float
    """dimensionless energy parameter of the Lennard-Jones (LJ)
    potential minimum"""
    Vp: float
    """molecule volume; [m^3], zero if not necessary"""
    rho_bulk: float
    """fluid density in the bulk; [1/m^3], zero if not necessary"""
    sigma_ff: float
    """molecule size parameter for LJ potential; [m]"""
    lmbda: float
    """LJ potential minimum position; [m]"""
    r_cut: float
    """LJ cut-off distance potential; [m]"""
    L: float
    """de Broglie wavelength (thermal); [m]"""

    def __init__(self, config: dict) -> None:
        """Fluid class constructor

        Parameters
        ----------
        config : dict
            configuration parameters

        Raises
        ------
        ConfigurationError
            If the fluid section is missing or empty.
        """
        config_fluid = require_config_section(config, "fluid")
        self.sigma_ff = config_fluid["sigma_ff"]

        self.R = self.sigma_ff / 2.0
        self.Vp = (4.0 / 3.0) * pi * (self.R) ** 3.0
        self.r_cut = 5.0 * self.sigma_ff
        self.lmbda = 2.0 ** (1.0 / 6.0) * self.sigma_ff
        self.T = config_fluid["T"]
        self.epsilon_ff = config_fluid["epsilon_ff"] / self.T

        mol_mass, _ = _convert_molecular_mass(config_fluid["mol_mass"])

        self.L = (
            2
            * pi
            * REDUCED_PLANCK_CONSTANT_J_S**2
            / (mol_mass * BOLTZMANN_CONSTANT_J_PER_K * self.T)
        ) ** 0.5

        self.parse_eta(config_fluid, mol_mass)

    def parse_eta(self, config_fluid: dict, mol_mass: float):
        """Parsing fluid density

        Parameters
        ----------
        config_fluid : dict
            fluid related part of config
        mol_mass : float
            molecular mass
        """
        unit: str = ""
        value: float = 0.0
        if "density" in config_fluid.keys():
            unit = config_fluid["density"]["unit"]
            value = config_fluid["density"]["value"]
            match unit:
                case "dimensionless":
                    self.eta = value
                case "kgm3":
                    self.eta = value / mol_mass * self.Vp
                case "gsm3":
                    self.eta = value / mol_mass * self.Vp * 1e3
            self.rho_bulk = self.eta / self.Vp
        else:
            self.eta = 0
            self.rho_bulk = 0


class FluidLJ:
    """
    Fluid - Class of fluid parameters for LJ parameters calculation
    """

    fluid_name: str
    """name of the fluid"""
    m_dalton: float
    """mass of fluid molecule, in unified atomic mass unit"""
    m: float
    """mass of fluid molecule, in kg"""
    T_c: float
    """critical fluid temperature, K"""

    def __init__(self, config: dict):
        """LJ Fluid class constructor

        Parameters
        ----------
        config : dict
            configuration parameters
        """
        config_fluid = config["fluid"]

        self.fluid_name = config_fluid["name"]

        self.T_c = config_fluid["T_c"]

        self.m, self.m_dalton = _convert_molecular_mass(
            config_fluid["mol_mass"]
        )
