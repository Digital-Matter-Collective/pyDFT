from dataclasses import dataclass

import numpy as np
from numpy import ndarray, zeros


class Result:
    Omega: ndarray
    """values of the free energy of the system"""
    alpha: float
    """parameter for Picard iteration"""
    rho: ndarray
    """fluid density in nanopore [1/m^3]"""
    z: ndarray
    """computational grid"""
    rho_avg: float
    """average fluid density in nanopore [1/m^3]"""
    N_ads: float
    """point for adsorption isotherm calculation [mmol/m^2]
    """

    def __init__(self, num, num_iter):
        """Results constructor."""
        self.alpha = 0.0
        self.rho = zeros(num)
        self.Omega = zeros(num_iter)
        self.z = zeros(num)
        self.rho_avg = 0.0
        self.N_ads = 0.0

    def print(self):
        """Print basic results."""
        print("last alpha - parameter for Picard iteration\n")
        print(self.alpha)
        print("\n")
        print("last rho - fluid density in nanopore[1/m^3]\n")
        print(self.rho)
        print("\n")
        print(
            "Omega - values of the free energy of the system during calculation"
        )
        print(self.Omega)
        print("\n")
        print("z - computational grid")
        print(self.z)
        print("\n")


@dataclass
class LJGraphData:
    """Complete data for one graph."""

    x: ndarray
    y: ndarray
    x_label: str
    y_label: str
    legend: str
    x_exp: ndarray | None = None
    y_exp: ndarray | None = None
    legend_exp: str | None = None

    def __post_init__(self) -> None:
        """Normalize arrays and validate optional experimental data."""
        self.x = np.asarray(self.x)
        self.y = np.asarray(self.y)
        if self.x.ndim != 1 or self.y.ndim != 1:
            raise ValueError("x and y must be one-dimensional arrays.")
        if self.x.shape != self.y.shape:
            raise ValueError("x and y must have the same shape.")

        experimental_values = (self.x_exp, self.y_exp, self.legend_exp)
        if any(value is None for value in experimental_values) and not all(
            value is None for value in experimental_values
        ):
            raise ValueError(
                "x_exp, y_exp and legend_exp must be provided together."
            )

        if self.x_exp is not None and self.y_exp is not None:
            self.x_exp = np.asarray(self.x_exp)
            self.y_exp = np.asarray(self.y_exp)
            if self.x_exp.ndim != 1 or self.y_exp.ndim != 1:
                raise ValueError(
                    "x_exp and y_exp must be one-dimensional arrays."
                )
            if self.x_exp.shape != self.y_exp.shape:
                raise ValueError("x_exp and y_exp must have the same shape.")


class LJResults:
    objF: list[float]
    iterations: list[int]
    best_objF: float
    best_x: ndarray
    epsilon_ff: float
    sigma_ff: float
    graphs_data: dict[str, LJGraphData]

    def __init__(self) -> None:
        """Results constructor."""
        self.objF = []
        self.iterations = []
        self.best_objF = 0.0
        self.best_x = zeros(2)
        self.epsilon_ff = 0.0
        self.sigma_ff = 0.0
        self.graphs_data = {}

    def save_point(self, objF: float, iter: int) -> None:
        """Saves point to results.

        Parameters
        ----------
        objF : float
            Objective function.
        iter : int
            Iteration number.
        """

        self.objF.append(objF)
        self.iterations.append(iter)

    def save_last_point(self, objF: float, x: ndarray, T: float) -> None:
        """Saves last point to results and converts results to
        epsilon_ff and sigma_ff.

        Parameters
        ----------
        objF : float
            Objective function.
        x : ndarray
            Iteration number.
        T : float
            Temperature of the system.
        """
        self.best_objF = objF
        self.best_x = x
        self.epsilon_ff = self.best_x[0] / T
        self.sigma_ff = self.best_x[1]

    def print(self) -> None:
        """Print basic results."""
        print("Best x: ")
        print(self.best_x)
        print("Objective function value: ")
        print(self.best_objF)


class EOSResults:
    """Results of bulk equation of state calculation."""

    rho: ndarray
    """fluid density in the bulk [kg/m^3]"""
    P: ndarray
    """fluid pressure [Pa]"""
    P_exp: ndarray
    """experimental fluid pressure [Pa]"""
    graphs_data: dict[str, LJGraphData]

    def __init__(self, rho: ndarray, P: ndarray, P_exp: ndarray) -> None:
        """Results constructor."""
        self.rho = np.asarray(rho)
        self.P = np.asarray(P)
        self.P_exp = np.asarray(P_exp)
        self.graphs_data = {}

    def print(self) -> None:
        """Print basic results."""
        print("rho - fluid density in the bulk [kg/m^3]")
        print(self.rho)
        print("\n")
        print("P - fluid pressure [Pa]")
        print(self.P)
        print("\n")
        print("P_exp - experimental fluid pressure [Pa]")
        print(self.P_exp)
