import numpy as np
from numpy import pi

from .config_validation import require_config_section
from .consts import BOLTZMANN_CONSTANT_J_PER_K
from .exceptions import IncorrectSolutionError
from .fluid import Fluid
from .solid import Solid


class Interaction:
    """
    Interaction - Class of Interaction parameters
    """

    H: float
    """available for fluid pore width; [m]"""
    H_cc: float
    """distance between the centers of atoms in opposite pore walls; [m]"""
    sigma_sf: float
    """length parameter for Still potential; [m]"""
    epsilon_sf: float
    """energy parameter for Still potential (dimensionless)"""
    num: int
    """number of points on a discrete grid"""
    delta: float
    """distance between the nodes of the computational grid"""
    z: np.ndarray
    """computational grid"""
    G: np.ndarray
    """convolution kernel for calculating attraction interaction"""
    omega_3: np.ndarray
    """weight function 3 for Hard-Sphere interaction"""
    omega_2: np.ndarray
    """weight function 2 for Hard-Sphere interaction"""
    omega_1: np.ndarray
    """weight function 1 for Hard-Sphere interaction"""
    omega_0: np.ndarray
    """weight function 0 for Hard-Sphere interaction"""
    omega_2_vec: np.ndarray
    """vector weight function 2 for Hard-Sphere interaction"""
    omega_1_vec: np.ndarray
    """vector weight function 1 for Hard-Sphere interaction"""
    c_sf: np.ndarray | float
    """term for the free energy"""
    bV_ext: np.ndarray
    """dimensionless wall potential"""
    bmu: np.ndarray | float
    """dimensionless chemical potential"""
    bmu_HS: np.ndarray | float
    """dimensionless chemical potential Hard-Sphere interaction"""
    bmu_att: np.ndarray | float
    """dimensionless chemical potential Attraction interaction"""
    bmu_id: np.ndarray | float
    """dimensionless chemical potential for ideal gas"""
    rho_bulk_long: np.ndarray
    """array with bulk density"""

    def __init__(self, s: Solid, f: Fluid, config: dict) -> None:
        """
        Interactions class constructor

        Parameters
        ----------
        s : Solid
            Solid parameters.
        f : Fluid
            Fluid parameters.
        config : dict
            configuration parameters.

        Raises
        ------
        ConfigurationError
            If the calculation section is missing or empty.
        """
        calc_config = require_config_section(config, "calc_misc")

        self.sigma_sf = 0.5 * (s.sigma_ss + f.sigma_ff)
        self.epsilon_sf = np.sqrt(f.epsilon_ff * s.epsilon_ss / f.T)
        """penetration rate fluid into solid"""
        self.H_cc = calc_config["H_cc"]

        z0: float = 0
        if ("z0" in calc_config.keys()) and ("fixed" == calc_config["z0"]):
            z0 = 0.9 * self.sigma_sf
        else:
            z0 = self.calc_z0(s, f)

        self.H = self.H_cc - 2.0 * z0 + f.sigma_ff

        step = 100
        """Multiplier for calculating the grid spacing"""
        num_ = np.round(0.5 * self.H / (f.R / step))

        if "num" in calc_config.keys():
            if calc_config["num"] > 0:
                num_ = int(calc_config["num"])

        z_1 = np.linspace(-self.H / 2.0, 0, num_)
        z_2 = np.linspace(0, self.H / 2.0, num_)
        self.z = np.hstack((z_1[:-1], z_2))
        self.delta = abs(self.z[1] - self.z[0])
        self.num = 2 * num_ - 1

        self.rho_bulk_long = f.rho_bulk * np.ones(self.num)
        self.bV_ext = self.wall_interaction(s, self.z)

        self.particle_interaction(f)
        self.calc_eos(f)

    def calc_z0(self, s: Solid, f: Fluid) -> float:
        """Calculates zero-potential level.

        Parameters
        ----------
        s : Solid
            Solid parameters.
        f : Fluid
            Fluid parameters.

        Returns
        -------
        float
            resulting z0
        """

        num = 25000
        z = np.linspace(-self.H_cc / 2.0, 0, num)

        bV_ext = self.wall_interaction(s, z)
        idx = np.flatnonzero(bV_ext < 0)[0]
        z0 = z[idx] + self.H_cc / 2.0
        return float(z0)

    def wall_interaction(self, s: Solid, z: np.ndarray) -> np.ndarray:
        """Calculate the external potential (Still) of pore walls in planar
        geometry.

        Parameters
        ----------
        s : Solid
            Solid parameters.
        z: np.ndarray
            calculation grid

        Returns
        -------
        np.ndarray
            resulting bV_ext
        """
        return (
            2
            * pi
            * s.rho_s
            * self.epsilon_sf
            * (self.sigma_sf**2)
            * s.delta_s
            * (
                0.4 * np.pow((self.sigma_sf / (z + 0.5 * self.H_cc)), 10)
                - pow((self.sigma_sf / (z + 0.5 * self.H_cc)), 4)
                - ((self.sigma_sf) ** 4)
                / (
                    3.0
                    * s.delta_s
                    * np.pow((0.61 * s.delta_s + (z + 0.5 * self.H_cc)), 3)
                )
                + 0.4 * np.pow((self.sigma_sf / (0.5 * self.H_cc - z)), 10)
                - np.pow((self.sigma_sf / (0.5 * self.H_cc - z)), 4)
                - ((self.sigma_sf) ** 4)
                / (
                    3.0
                    * s.delta_s
                    * np.pow((0.61 * s.delta_s + (0.5 * self.H_cc - z)), 3)
                )
            )
        )

    def particle_interaction(self, f: Fluid) -> None:
        """Calculate convolution kernels for attraction and hard-sphere
        interactions between fluid molecules.

        Parameters
        ----------
        f : Fluid
            Fluid parameters.
        """
        self.omega_3 = np.zeros(self.num)
        self.omega_2 = np.zeros(self.num)
        self.omega_2_vec = np.zeros(self.num)
        self.G = np.zeros(self.num)

        indexes = f.R > np.abs(self.z)
        """reusable as index for calculated ndarrays"""
        self.omega_3[indexes] = pi * (f.R**2 - np.pow((self.z[indexes]), 2))
        self.omega_2[indexes] = 2 * pi * f.R
        self.omega_2_vec[indexes] = 2 * pi * (self.z[indexes])

        self.omega_1 = self.omega_2 / (4.0 * pi * f.R)
        self.omega_0 = self.omega_2 / (4.0 * pi * f.R * f.R)
        self.omega_1_vec = self.omega_2_vec / (4 * pi * f.R)

        indexes = np.abs(self.z) < f.lmbda
        self.G[indexes] = (
            pi * f.epsilon_ff * (np.pow((self.z[indexes]), 2) - f.lmbda**2)
            + 0.8
            * pi
            * f.epsilon_ff
            * f.sigma_ff**12
            * (1 / f.lmbda**10 - 1 / f.r_cut**10)
            - 2
            * pi
            * f.epsilon_ff
            * f.sigma_ff**6
            * (1 / f.lmbda**4 - 1 / f.r_cut**4)
        )

        indexes = (np.abs(self.z) > f.lmbda) * (np.abs(self.z) < f.r_cut)
        self.G[indexes] = 0.8 * pi * f.epsilon_ff * f.sigma_ff**12 * (
            1.0 / np.pow(self.z[indexes], 10) - 1 / f.r_cut**10
        ) - 2 * pi * f.epsilon_ff * f.sigma_ff**6 * (
            1.0 / np.pow(self.z[indexes], 4) - 1 / f.r_cut**4
        )

    def calc_eos(self, f: Fluid) -> None:
        """Calculate the chemical potential of a system from the equation of
        state. The chemical potential is divided into three terms.

        Parameters
        ----------
        f : Fluid
            Fluid parameters.
        """
        if 0 == f.eta:
            self.bmu = 0.0
            self.bmu_id = 0.0
            self.bmu_HS = 0.0
            self.bmu_att = 0.0
            self.c_sf = 0.0
        else:
            attraction = -np.sqrt(2.0) * (32.0 / 9.0) * pi * f.epsilon_ff * (
                f.sigma_ff**3
            ) + (16.0 / 3.0) * (pi * f.epsilon_ff * (f.sigma_ff**3)) * (
                (f.sigma_ff / f.r_cut) ** 3
                - (1.0 / 3.0) * (f.sigma_ff / f.r_cut) ** 9
            )
            """Integral of the Lennard-Jones potential"""

            # Weighted Densities (FMT)
            n_3 = self.delta * np.convolve(
                self.rho_bulk_long, self.omega_3, "same"
            )
            n_2 = self.delta * np.convolve(
                self.rho_bulk_long, self.omega_2, "same"
            )
            n_1 = self.delta * np.convolve(
                self.rho_bulk_long, self.omega_1, "same"
            )
            n_0 = self.delta * np.convolve(
                self.rho_bulk_long, self.omega_0, "same"
            )
            n_2_vec = self.delta * np.convolve(
                self.rho_bulk_long, self.omega_2_vec, "same"
            )
            n_1_vec = self.delta * np.convolve(
                self.rho_bulk_long, self.omega_1_vec, "same"
            )

            # check for complex numbers
            if np.any(n_3 > 1.0):
                raise IncorrectSolutionError("Imaginary numbers in calculation")
            # Rosenfield derivative
            dPhi_0 = -np.log(1 - n_3)
            dPhi_1 = n_2 / (1 - n_3)
            dPhi_2 = n_1 / (1 - n_3) + (np.pow(n_2, 2) - np.pow(n_2_vec, 2)) / (
                8 * pi * np.pow((1 - n_3), 2)
            )
            dPhi_3 = (
                n_0 / (1 - n_3)
                + (n_1 * n_2 - n_1_vec * n_2_vec) / (np.pow((1 - n_3), 2))
                + (np.pow(n_2, 3) - 3 * n_2 * np.pow(n_2_vec, 2))
                / (12 * pi * np.pow((1 - n_3), 3))
            )
            # check for imaginary energy
            self.bmu_id = np.log(self.rho_bulk_long * f.L**3)
            self.bmu_HS = (
                dPhi_3 * f.Vp
                + dPhi_2 * 4 * pi * (f.R**2)
                + dPhi_1 * f.R
                + dPhi_0
            )
            self.bmu_att = self.rho_bulk_long * attraction
            self.bmu = self.bmu_HS + self.bmu_att + self.bmu_id

            self.c_sf = (
                BOLTZMANN_CONSTANT_J_PER_K * f.T * (self.bV_ext - self.bmu)
            )
