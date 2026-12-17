from copy import deepcopy

import numpy as np

from .config_validation import require_config_section
from .consts import (
    AVOGADRO_CONSTANT_PER_MOL,
    BOLTZMANN_CONSTANT_J_PER_K,
    M_INV3_TO_ANGSTROM_INV3,
    pi,
    pi_4,
    pi_8,
    pi_12,
)
from .exceptions import ConvergenceError, IncorrectSolutionError
from .fluid import Fluid
from .interactions import Interaction
from .results import Result
from .solid import Solid


class PicardIterCalc:
    """Picard iterations class"""

    num: int
    """number of points on a discrete grid"""
    rho: np.ndarray
    """fluid density in pore, changes during calculation; [1/m^3]"""
    rho_bulk: np.ndarray
    """fluid density in the bulk; [1/m^3], zero if not necessary"""
    alpha: float
    """optimal parameter for Picard iteration method"""
    max_picard_iter: int
    """max number of iterations for Picard method"""
    max_alpha_iter: int
    """max number of iterations for calculation of alpha Picard parameter"""
    Inter: Interaction
    """reference to Interaction data class"""
    f: Fluid
    """reference to Fluid data class"""
    s: Solid
    """reference to Solid data class"""
    result: Result
    """here lies the great result"""

    def __init__(self, s: Solid, f: Fluid, Inter: Interaction, config: dict):
        """Runner constructor

        Parameters
        ----------
        s : Solid
            Solid parameters
        f : Fluid
            Fluid parameters
        Inter : Interaction
            Interaction parameters
        config : dict
            configuration parameters

        Raises
        ------
        ConfigurationError
            If the calculation section is missing or empty.
        """

        self.num = deepcopy(Inter.num)
        self.rho = Inter.rho_bulk_long
        self.rho_bulk = Inter.rho_bulk_long
        self.Inter = Inter
        self.s = s
        self.f = f

        calc_config = require_config_section(config, "calc_misc")

        self.max_picard_iter = 500000
        if "max_picard_iter" in calc_config.keys():
            if calc_config["max_picard_iter"] > 0:
                self.max_picard_iter = int(calc_config["max_picard_iter"])

        self.max_alpha_iter = 1000
        if "max_alpha_iter" in calc_config.keys():
            if calc_config["max_alpha_iter"] > 0:
                self.max_alpha_iter = int(calc_config["max_alpha_iter"])

        self.alpha = self.search_picard_param()

    def __call__(self) -> Result:
        """Main loop of calculation.

        Returns
        -------
        Result
            results of calculation

        Raises
        ------
        IncorrectSolutionError
            Imaginary numbers in calculation
        IncorrectSolutionError
            Imaginary numbers in energy calculation
        ConvergenceError
            The Picard iteration limit is exhausted before convergence.
        """
        self.result = Result(num=self.num, num_iter=self.max_picard_iter + 1)

        for i in range(1, self.max_picard_iter + 1):
            # weighted density calculation
            n_3 = self.Inter.delta * np.convolve(
                self.rho, self.Inter.omega_3, mode='same'
            )

            # check for imaginary numbers in result
            if np.any(n_3 > 1.0):
                raise IncorrectSolutionError("Imaginary numbers in calculation")

            n_2 = self.Inter.delta * np.convolve(
                self.rho, self.Inter.omega_2, mode='same'
            )
            n_1 = self.Inter.delta * np.convolve(
                self.rho, self.Inter.omega_1, mode='same'
            )
            n_0 = self.Inter.delta * np.convolve(
                self.rho, self.Inter.omega_0, mode='same'
            )
            n_2_vec = self.Inter.delta * np.convolve(
                self.rho, self.Inter.omega_2_vec, mode='same'
            )
            n_1_vec = self.Inter.delta * np.convolve(
                self.rho, self.Inter.omega_1_vec, mode='same'
            )

            # calculation of the Rosenfeld derivative function
            divn_3 = 1 / (1 - n_3)

            dPhi_0 = -np.log(1 - n_3)
            dPhi_1 = n_2 * divn_3
            dPhi_2 = (
                n_1 * divn_3
                + divn_3 * divn_3 * (n_2 * n_2 - n_2_vec * n_2_vec) * pi_8
            )
            dPhi_3 = (
                n_0 * divn_3
                + (n_1 * n_2 - n_1_vec * n_2_vec) * divn_3 * divn_3
                + divn_3
                * divn_3
                * divn_3
                * (n_2 * n_2 * n_2 - 3 * n_2 * n_2_vec * n_2_vec)
                * pi_12
            )
            dPhi_1_vec = -n_2_vec * divn_3
            dPhi_2_vec = (
                -n_1_vec * divn_3 - divn_3 * divn_3 * (n_2 * n_2_vec) * pi_4
            )

            # one-body direct correlation function for hard-sphere
            c_HS = -self.Inter.delta * (
                np.convolve(dPhi_3, self.Inter.omega_3, 'same')
                + np.convolve(dPhi_2, self.Inter.omega_2, 'same')
                + np.convolve(dPhi_1, self.Inter.omega_1, 'same')
                + np.convolve(dPhi_0, self.Inter.omega_0, 'same')
                - np.convolve(dPhi_2_vec, self.Inter.omega_2_vec, 'same')
                - np.convolve(dPhi_1_vec, self.Inter.omega_1_vec, 'same')
            )

            # one-body direct correlation function for attraction
            c_att = -self.Inter.delta * np.convolve(
                self.rho, self.Inter.G, 'same'
            )

            # Picard iteration step
            rho_new = self.rho_bulk * np.exp(
                -self.Inter.bV_ext
                + c_HS
                + self.Inter.bmu_HS
                + c_att
                + self.Inter.bmu_att
            )
            prev_rho = deepcopy(self.rho)
            self.rho = self.alpha * rho_new + (1 - self.alpha) * prev_rho
            # check for imaginary energy
            if np.any(self.rho <= 0.0):
                raise IncorrectSolutionError(
                    "Imaginary numbers in energy calculation"
                )
            # free energy calculation
            F_id = (
                BOLTZMANN_CONSTANT_J_PER_K
                * self.f.T
                * np.trapezoid(
                    self.rho * (np.log(self.rho * self.f.L**3) - 1.0),
                    self.Inter.z,
                )
            )
            Phi = (
                -n_0 * np.log(1 - n_3)
                + (n_1 * n_2 - n_1_vec * n_2_vec) / (1 - n_3)
                + (n_2 * n_2 * n_2 - 3 * n_2 * n_2_vec * n_2_vec)
                * divn_3
                * divn_3
                / (24 * pi)
            )
            F_HS = (
                BOLTZMANN_CONSTANT_J_PER_K
                * self.f.T
                * np.trapezoid(Phi, self.Inter.z)
            )
            F_att = (
                -0.5
                * BOLTZMANN_CONSTANT_J_PER_K
                * self.f.T
                * np.trapezoid(self.rho * c_att, self.Inter.z)
            )
            Integral = np.trapezoid(self.rho * self.Inter.c_sf, self.Inter.z)
            self.result.Omega[i] = Integral + F_att + F_HS + F_id
            self.result.alpha = deepcopy(self.alpha)
            #   convergence check
            deviation_Omega = np.linalg.norm(
                self.result.Omega[i] - self.result.Omega[i - 1]
            ) / np.linalg.norm(self.alpha * self.result.Omega[i])
            deviation_rho = np.linalg.norm(
                prev_rho - self.rho
            ) / np.linalg.norm(self.result.alpha * self.rho)

            if ((deviation_Omega < 1e-8) and (deviation_rho < 1e-8)) or (
                -np.inf == F_id
            ):
                self.result.rho = deepcopy(self.rho)
                self.result.alpha = deepcopy(self.alpha)
                self.result.z = deepcopy(self.Inter.z)
                if -np.inf == self.result.Omega[i]:
                    self.result.Omega = self.result.Omega[1:i]
                else:
                    self.result.Omega = self.result.Omega[1 : i + 1]
                self.calc_additional_results()
                return self.result
            if 0 == i % 10000:
                self.alpha = self.search_picard_param()

        raise ConvergenceError(
            "Picard iteration did not converge; iteration limit "
            f"({self.max_picard_iter}) exhausted."
        )

    def calc_additional_results(self) -> None:
        """Starts calculation of additional results: average density and
        adsorption."""
        self.calc_avg_density()
        self.calc_adsorb()

    def calc_avg_density(self) -> None:
        """Calculates resulting average density."""
        bound = int(np.floor(self.f.R / (self.Inter.z[1] - self.Inter.z[0])))
        num = self.result.rho.size
        self.result.rho_avg = np.sum(
            self.result.rho[bound + 1 : num - bound + 1]
            * M_INV3_TO_ANGSTROM_INV3
        ) / (num - 2 * bound)

    def calc_adsorb(self) -> None:
        """Calculates resulting adsorption."""
        self.result.N_ads = (
            1e3
            * np.trapezoid(self.result.rho - self.rho_bulk, self.Inter.z)
            / (2.0 * AVOGADRO_CONSTANT_PER_MOL)
        )

    def search_picard_param(self) -> float:
        """Calculates Picard parameter alpha."""
        alpha_mesh = np.logspace(-2, -7, 100)
        """grid for the optimal parameter search"""
        for alpha_idx in range(len(alpha_mesh)):
            alpha: float = alpha_mesh[alpha_idx]
            rho = deepcopy(self.rho)
            for i in range(self.max_alpha_iter):
                # weighted density calculation
                n_3 = self.Inter.delta * np.convolve(
                    rho, self.Inter.omega_3, mode='same'
                )

                # check for imaginary numbers in result.
                # condition under which the parameter does not fit
                if np.any(n_3 > 1.0):
                    break

                n_2 = self.Inter.delta * np.convolve(
                    rho, self.Inter.omega_2, mode='same'
                )
                n_1 = self.Inter.delta * np.convolve(
                    rho, self.Inter.omega_1, mode='same'
                )
                n_0 = self.Inter.delta * np.convolve(
                    rho, self.Inter.omega_0, mode='same'
                )
                n_2_vec = self.Inter.delta * np.convolve(
                    rho, self.Inter.omega_2_vec, mode='same'
                )
                n_1_vec = self.Inter.delta * np.convolve(
                    rho, self.Inter.omega_1_vec, mode='same'
                )

                # calculation of the Rosenfeld derivative function
                divn_3 = 1 / (1 - n_3)

                dPhi_0 = -np.log(1 - n_3)
                dPhi_1 = n_2 * divn_3
                dPhi_2 = (
                    n_1 * divn_3
                    + divn_3 * divn_3 * (n_2 * n_2 - n_2_vec * n_2_vec) * pi_8
                )
                dPhi_3 = (
                    n_0 * divn_3
                    + (n_1 * n_2 - n_1_vec * n_2_vec) * divn_3 * divn_3
                    + divn_3
                    * divn_3
                    * divn_3
                    * (n_2 * n_2 * n_2 - 3 * n_2 * n_2_vec * n_2_vec)
                    * pi_12
                )
                dPhi_1_vec = -n_2_vec * divn_3
                dPhi_2_vec = (
                    -n_1_vec * divn_3 - divn_3 * divn_3 * (n_2 * n_2_vec) * pi_4
                )
                # one-body direct correlation function for hard-sphere
                c_HS = -self.Inter.delta * (
                    np.convolve(dPhi_3, self.Inter.omega_3, 'same')
                    + np.convolve(dPhi_2, self.Inter.omega_2, 'same')
                    + np.convolve(dPhi_1, self.Inter.omega_1, 'same')
                    + np.convolve(dPhi_0, self.Inter.omega_0, 'same')
                    - np.convolve(dPhi_2_vec, self.Inter.omega_2_vec, 'same')
                    - np.convolve(dPhi_1_vec, self.Inter.omega_1_vec, 'same')
                )
                # one-body direct correlation function for attraction
                c_att = -self.Inter.delta * np.convolve(
                    rho, self.Inter.G, 'same'
                )
                # Picard iteration step
                rho_new = self.rho_bulk * np.exp(
                    -self.Inter.bV_ext
                    + c_HS
                    + self.Inter.bmu_HS
                    + c_att
                    + self.Inter.bmu_att
                )
                rho = alpha * rho_new + (1 - alpha) * rho

            if (self.max_alpha_iter - 1 == i) and (np.all(n_3 < 1)):
                return alpha
        if np.any(n_3 > 1.0):
            raise IncorrectSolutionError(
                "Imaginary numbers when calculating with default alpha"
            )
        return alpha
