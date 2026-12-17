from copy import deepcopy

import numpy as np

from .consts import (
    AVOGADRO_CONSTANT_PER_MOL,
    BOLTZMANN_CONSTANT_J_PER_K,
)
from .exceptions import ConfigurationError
from .fluid import FluidLJ
from .inverse_eos_for_ph_tr import inverse_eos_for_ph_tr
from .misc import read_isotherm
from .results import LJGraphData, LJResults

_NM_RELATIVE_TOLERANCE = float(np.sqrt(np.finfo(np.float64).eps))


class FittingArea:
    """Calculation area limits class"""

    min: np.ndarray
    max: np.ndarray
    V: np.ndarray

    def __init__(self, config: dict):
        """Calculation area limits constructor

        Parameters
        ----------
        config : dict
            Parameters config.
        """
        config_fit = config["calc_misc"]
        self.min = np.zeros(2)
        self.max = np.zeros(2)
        self.V = np.zeros(2)
        self.min[0] = config_fit["e_min"]
        self.max[0] = config_fit["e_max"]
        self.min[1] = config_fit["s_min"] * 1e-10
        self.max[1] = config_fit["s_max"] * 1e-10


class BBParameters:
    """Black box solver parameters"""

    T: float
    """system temperature, K"""
    rho: np.ndarray
    """system density, particles/m^3"""
    P: np.ndarray
    """system pressure, Pa"""
    n_vapour: int
    """distinguishing number for vapour and liquid data points in
    the case of lower than critical temperature"""
    P_phtr: float
    """phase transition pressure, Pa
    """
    r_cut: float
    """cut-off distance of Lennard-Jones potential, sigma_ff
    """

    def __init__(
        self,
        isotherm_data: np.ndarray,
        config: dict,
    ):
        """
            Black box solver parameters constructor.

        Parameters
        ----------
        isotherm_data : np.ndarray
           Experimental data.
        config : dict
            Parameters config.
        """

        T_c = config["fluid"]["T_c"]

        r_cut = config["calc_misc"]["r_cut"]
        self.r_cut = np.inf if r_cut == "inf" else float(r_cut)

        self.T = isotherm_data[0, 0]
        self.rho = isotherm_data[:, 2] * AVOGADRO_CONSTANT_PER_MOL * 1e3
        self.P = isotherm_data[:, 1] * 1e6

        if self.T <= T_c:
            self.n_vapour = int(isotherm_data[0, 3])
            self.P_phtr = self.P[self.n_vapour - 1]


class NMParams:
    """Nelder-Mead parameters class"""

    NOD: int = 2
    """number of optimized parameters"""
    NOP: int = NOD + 1
    """number of points"""
    calls_max: int
    """number of function calls; defaults to 1000"""
    alpha: float = 1.0
    gamma: float = 2.0
    rho: float = 0.5
    sigma: float = 0.5

    def __init__(self, config: dict):
        """Nelder-Mead parameters constructor.

        Parameters
        ----------
        config : dict
            Parameters config.
        """
        config_nm = config["NM_params"]
        self.alpha = config_nm["alpha"]
        self.gamma = config_nm["gamma"]
        self.rho = config_nm["rho"]
        self.sigma = config_nm["sigma"]
        self.calls_max = config_nm.get("calls_Max", 1000)


class Particles:
    """Class with particles data"""

    x: list[np.ndarray]
    """point position
    """
    objF: list[float]
    """point objective function value
    """
    centroid_point: np.ndarray

    reflection_point: np.ndarray
    reflection_objF: float
    expansion_point: np.ndarray
    expansion_objF: float
    contraction_point: np.ndarray
    contraction_objF: float

    num_points: int
    calls: int
    """current number of calls
    """

    def __init__(self, NOP: int, NOD: int, area: FittingArea):
        """Points constructor for NM calculations.

        Parameters
        ----------
        NOP : int
            Number of points.
        NOD : int
            Number of dimensions.
        area : FittingArea
            Calculation area limits.
        """
        self.x = []
        self.objF = []
        self.centroid_point = np.zeros(NOD)
        self.reflection_point = np.zeros(NOD)
        self.reflection_objF = 0.0
        self.expansion_point = np.zeros(NOD)
        self.expansion_objF = 0.0
        self.contraction_point = np.zeros(NOD)
        self.contraction_objF = 0.0
        self.num_points = NOP
        self.calls = 0
        for i in range(self.num_points):
            self.x.append(generateX(d=NOD, bmin=area.min, bmax=area.max))
            self.objF.append(0.0)

    def add_calls(self, n=1) -> None:
        """Add iteration number.

        Parameters
        ----------
        n : int, optional
            Number iterations to add, by default 1
        """
        self.calls += n

    def evaluate(
        self, pos: int, area: FittingArea, bb_params: BBParameters
    ) -> None:
        """Calculate objective function for a point

        Parameters
        ----------
        pos : int
            number of a point (position in array)
        area : FittingArea
            Calculation area limits.
        bb_params : BBParameters
            Black box solver parameters
        """
        self.x[pos] = (
            ((self.x[pos] <= area.max) * (self.x[pos] >= area.min))
            * self.x[pos]
            + (self.x[pos] > area.max) * area.max
            + (self.x[pos] < area.min) * area.min
        )
        self.objF[pos] = black_box_solver(x=self.x[pos], BBparameters=bb_params)

    def evaluate_new_point(
        self, point_type: str, area: FittingArea, bb_params: BBParameters
    ):
        """Calculate objective function for a new point.

        Parameters
        ----------
        point_type : str
            Type of new point: "reflection", "expansion",
            "contraction" or "shrink"
        area : FittingArea
            Calculation area limits.
        bb_params : BBParameters
            Black box solver parameters
        """
        match point_type:
            case "reflection":
                self.reflection_point = (
                    (
                        (self.reflection_point <= area.max)
                        * (self.reflection_point >= area.min)
                    )
                    * self.reflection_point
                    + (self.reflection_point > area.max) * area.max
                    + (self.reflection_point < area.min) * area.min
                )
                self.reflection_objF = black_box_solver(
                    x=self.reflection_point, BBparameters=bb_params
                )
            case "expansion":
                self.expansion_point = (
                    (
                        (self.expansion_point <= area.max)
                        * (self.expansion_point >= area.min)
                    )
                    * self.expansion_point
                    + (self.expansion_point > area.max) * area.max
                    + (self.expansion_point < area.min) * area.min
                )
                self.expansion_objF = black_box_solver(
                    x=self.expansion_point, BBparameters=bb_params
                )
            case "contraction":
                self.contraction_point = (
                    (
                        (self.contraction_point <= area.max)
                        * (self.contraction_point >= area.min)
                    )
                    * self.contraction_point
                    + (self.contraction_point > area.max) * area.max
                    + (self.contraction_point < area.min) * area.min
                )
                self.contraction_objF = black_box_solver(
                    x=self.contraction_point, BBparameters=bb_params
                )
            case "shrink":
                for i in range(1, self.num_points):
                    self.objF[i] = black_box_solver(
                        x=self.x[i], BBparameters=bb_params
                    )

    def reset_calls(self) -> None:
        """Reset iteration to 0."""
        self.calls = 0

    def sort_P(self) -> None:
        """Sort points by objective function value."""
        index = np.argsort(self.objF)
        self.x = [self.x[ind] for ind in index]
        self.objF = [self.objF[ind] for ind in index]

    def replace_point(self, point_type: str) -> None:
        """Replace point from array with a new one.

        Parameters
        ----------
        point_type : str
            Type of new point: "reflection", "expansion",
            "contraction" or "shrink"
        """
        match point_type:
            case "reflection":
                self.x[-1] = deepcopy(self.reflection_point)
                self.objF[-1] = deepcopy(self.reflection_objF)
            case "expansion":
                self.x[-1] = deepcopy(self.expansion_point)
                self.objF[-1] = deepcopy(self.expansion_objF)
            case "contraction":
                self.x[-1] = deepcopy(self.contraction_point)
                self.objF[-1] = deepcopy(self.contraction_objF)

    def calc_centroid(self) -> None:
        """Calculates centroid position"""
        n = self.num_points - 1
        s = self.x[0].size
        self.centroid_point = np.zeros(s)
        for i in range(n):
            self.centroid_point += self.x[i]
        self.centroid_point /= n

    def calc_reflection(
        self, area: FittingArea, nm_params: NMParams, bb_params: BBParameters
    ) -> None:
        """Calculates position of reflected point
        and evaluates objective function.

        Parameters
        ----------
        area : FittingArea
            Calculation area limits.
        nm_params : NMParams
            Nelder-Mead parameters.
        bb_params : BBParameters
            Black box solver parameters
        """
        self.reflection_point = (
            self.centroid_point
            + (self.centroid_point - self.x[-1]) * nm_params.alpha
        )
        self.evaluate_new_point(
            point_type="reflection", area=area, bb_params=bb_params
        )

    def calc_expansion(
        self, area: FittingArea, nm_params: NMParams, bb_params: BBParameters
    ) -> None:
        """Calculates position of expansion point
        and evaluates objective function.

        Parameters
        ----------
        area : FittingArea
            Calculation area limits.
        nm_params : NMParams
            Nelder-Mead parameters.
        bb_params : BBParameters
            Black box solver parameters
        """
        self.expansion_point = (
            self.centroid_point
            + (self.reflection_point - self.centroid_point) * nm_params.gamma
        )
        self.evaluate_new_point(
            point_type="expansion", area=area, bb_params=bb_params
        )

    def calc_contraction(
        self, area: FittingArea, nm_params: NMParams, bb_params: BBParameters
    ) -> None:
        """Calculates position of contraction point
        and evaluates objective function.

        Parameters
        ----------
        area : FittingArea
            Calculation area limits.
        nm_params : NMParams
            Nelder-Mead parameters.
        bb_params : BBParameters
            Black box solver parameters
        """
        self.contraction_point = (
            self.centroid_point
            + (self.x[-1] - self.centroid_point) * nm_params.rho
        )
        self.evaluate_new_point(
            point_type="contraction", area=area, bb_params=bb_params
        )

    def shrink(
        self, area: FittingArea, nm_params: NMParams, bb_params: BBParameters
    ) -> None:
        """Calculates position of shrink point
        and evaluates objective function.

        Parameters
        ----------
        area : FittingArea
            Calculation area limits.
        nm_params : NMParams
            Nelder-Mead parameters.
        bb_params : BBParameters
            Black box solver parameters.
        """
        for i in range(1, self.num_points):
            self.x[i] = self.x[0] + (self.x[i] - self.x[0]) * nm_params.sigma
        self.evaluate_new_point(
            point_type="shrink", area=area, bb_params=bb_params
        )


def generateX(d: int, bmin: np.ndarray, bmax: np.ndarray) -> np.ndarray:
    """Generates starting points for NM algorithm.

    Parameters
    ----------
    d : int
        Number of dimensions.
    bmin : np.ndarray
        Lower bounds of search.
    bmax : np.ndarray
        Higher bounds of search.

    Returns
    -------
    np.ndarray
        point with d coordinates
    """
    coords: np.ndarray = np.random.rand(d) * (bmax - bmin) + bmin
    return coords


def black_box_solver(x: np.ndarray, BBparameters: BBParameters) -> float:
    """Calculates objective function of the point

    Parameters
    ----------
    x : np.ndarray
        Point coordinates.
    BBparameters : BBParameters
        Black box solver parameters

    Returns
    -------
    float
        Objective function value.
    """
    Attr = (
        (16 / 3)
        * np.pi
        * (x[0] / BBparameters.T)
        * (
            (x[1] ** 3)
            * (
                -(2 ** (3.0 / 2.0)) / 3.0
                + (
                    (1.0 / BBparameters.r_cut) ** 3
                    - (1.0 / 3.0) * (1.0 / BBparameters.r_cut) ** 9
                )
            )
        )
    )
    eta = BBparameters.rho * np.pi * (x[1] ** 3) / 6.0
    P = (
        0.5
        * BBparameters.rho
        * BOLTZMANN_CONSTANT_J_PER_K
        * BBparameters.T
        * (
            BBparameters.rho * Attr
            + 2.0 * ((1.0 + 2.0 * eta + 3.0 * eta * eta) / ((1.0 - eta) ** 2))
        )
    )
    C = np.diag(1.0 / (BBparameters.P * BBparameters.P))
    objF: float = (
        (P - BBparameters.P).T @ C @ (P - BBparameters.P) / BBparameters.P.size
    )
    return objF


class LJSearch:
    """Class to calculate LJ parameters."""

    nm_param: NMParams
    bb_param: BBParameters
    fluid_params: FluidLJ
    fitting_area: FittingArea
    isotherm_data: np.ndarray
    result: LJResults
    points: Particles
    relative_tolerance: float

    def __init__(self, config: dict):
        """LJ search initiation

        Parameters
        ----------
        config : dict
            Parameters config.
        """

        if not config:
            raise ConfigurationError("LJ configuration must not be empty.")

        self.relative_tolerance = _NM_RELATIVE_TOLERANCE
        self.fluid_params = FluidLJ(config)
        self.fitting_area = FittingArea(config)
        self.nm_param = NMParams(config)
        self.isotherm_data = read_isotherm(config)
        self.bb_param = BBParameters(
            isotherm_data=self.isotherm_data,
            config=config,
        )
        self.result = LJResults()

    def __call__(
        self,
        custom_start_points: Particles | None = None,
    ) -> LJResults:
        """LJ search basic run function.

        Parameters
        ----------
        custom_start_points : Particles | None, optional
            allows to use custom start points, by default None

        Returns
        -------
        LJResults
            LJ results.
        """
        self.mp_opt_pure_python(custom_start_points=custom_start_points)
        self.prepare_graph_data()
        return self.result

    def mp_opt_pure_python(
        self,
        custom_start_points: Particles | None = None,
    ) -> None:
        """Nelder-Mead method realization.

        Parameters
        ----------
        custom_start_points : Particles | None, optional
            allows to use custom start points, by default None
        """
        if custom_start_points is not None:
            self.points = custom_start_points
        else:
            self.points = Particles(
                NOP=self.nm_param.NOP,
                NOD=self.nm_param.NOD,
                area=self.fitting_area,
            )
        for i in range(self.points.num_points):
            self.points.evaluate(
                pos=i, area=self.fitting_area, bb_params=self.bb_param
            )
        self.points.reset_calls()
        while self.points.calls < self.nm_param.calls_max:
            self.save_point()
            stop_iterations = self.nm_iteration()
            if stop_iterations:
                break
        self.points.sort_P()

        self.save_point()
        self.save_last_point()

    def nm_iteration(self) -> bool:
        """N-M single iteration.

        Returns
        -------
        bool
            Flag to stop calculation in case of convergence.
        """
        self.points.add_calls()
        self.points.sort_P()
        self.points.calc_centroid()

        self.points.calc_reflection(
            area=self.fitting_area,
            nm_params=self.nm_param,
            bb_params=self.bb_param,
        )
        if self.check_reflection():
            self.points.replace_point(point_type="reflection")
            return False
        elif self.check_expansion():
            self.points.calc_expansion(
                area=self.fitting_area,
                nm_params=self.nm_param,
                bb_params=self.bb_param,
            )
            ptype_ = self.choose_exp_refl()
            self.points.replace_point(point_type=ptype_)
            return False

        self.points.calc_contraction(
            area=self.fitting_area,
            nm_params=self.nm_param,
            bb_params=self.bb_param,
        )

        if self.check_contraction():
            self.points.replace_point(point_type="contraction")
            return False

        self.points.shrink(
            area=self.fitting_area,
            nm_params=self.nm_param,
            bb_params=self.bb_param,
        )
        return self.check_same_point()

    def check_same_point(self) -> bool:
        """Checks if point converged in one.

        Returns
        -------
        bool
            Flag to stop calculation in case of convergence.
        """
        return np.allclose(
            self.points.x[0],
            self.points.x[1],
            rtol=self.relative_tolerance,
            atol=0.0,
        ) and np.allclose(
            self.points.x[0],
            self.points.x[2],
            rtol=self.relative_tolerance,
            atol=0.0,
        )

    def check_reflection(self) -> bool:
        """Checks if to use reflection

        Returns
        -------
        bool
            flag to use reflection
        """
        return (self.points.objF[0] <= self.points.reflection_objF) and (
            self.points.reflection_objF < self.points.objF[-1]
        )

    def check_expansion(self) -> bool:
        """Checks if to use expansion

        Returns
        -------
        bool
            flag to use expansion
        """
        return self.points.reflection_objF < self.points.objF[0]

    def check_contraction(self) -> bool:
        """Checks if to use contraction

        Returns
        -------
        bool
            flag to use contraction
        """
        return self.points.contraction_objF < self.points.objF[-1]

    def choose_exp_refl(self) -> str:
        """Checks if to use expansion or reflection

        Returns
        -------
        str
            "expansion" or "reflection"
        """
        if self.points.expansion_objF < self.points.reflection_objF:
            return "expansion"
        else:
            return "reflection"

    def save_last_point(self) -> None:
        """Saves resulting point of calculations"""
        self.result.save_last_point(
            objF=self.points.objF[0], x=self.points.x[0], T=self.bb_param.T
        )

    def save_point(self) -> None:
        """Saves point of calculations"""
        self.result.save_point(objF=self.points.objF[0], iter=self.points.calls)

    def prepare_graph_data(self) -> None:
        """Saves calculations data to print graphs later"""

        self.result.graphs_data["Objective function"] = LJGraphData(
            x=np.asarray(self.result.iterations),
            y=np.asarray(self.result.objF),
            x_label="Iteration",
            y_label="objF",
            legend="objF(iter)",
        )

        r_cut = self.bb_param.r_cut * self.result.sigma_ff
        eta = self.bb_param.rho * np.pi * (self.result.sigma_ff**3) / 6.0
        Attr = (
            (16.0 / 3.0)
            * np.pi
            * self.result.epsilon_ff
            * (self.result.sigma_ff**3)
            * (
                -(2.0 ** (1.5)) / 3.0
                + (
                    (self.result.sigma_ff / self.bb_param.r_cut) ** 3
                    - (1.0 / 3.0)
                    * (self.result.sigma_ff / self.bb_param.r_cut) ** 9
                )
            )
        )
        P = (
            0.5
            * self.bb_param.rho
            * BOLTZMANN_CONSTANT_J_PER_K
            * self.bb_param.T
            * (
                self.bb_param.rho * Attr
                + 2.0
                * ((1.0 + 2.0 * eta + 3.0 * eta * eta) / ((1.0 - eta) ** 2))
            )
        )

        if self.bb_param.T < self.fluid_params.T_c:
            rho_0_v = self.bb_param.rho[0] * self.fluid_params.m
            rho_0_l = (
                self.bb_param.rho[self.bb_param.n_vapour + 10]
                * self.fluid_params.m
            )
            rho_min = inverse_eos_for_ph_tr(
                self.bb_param.T,
                self.bb_param.P_phtr,
                self.fluid_params.m,
                self.result.sigma_ff,
                self.result.epsilon_ff,
                r_cut,
                rho_0_v,
            )
            rho_max = inverse_eos_for_ph_tr(
                self.bb_param.T,
                self.bb_param.P_phtr,
                self.fluid_params.m,
                self.result.sigma_ff,
                self.result.epsilon_ff,
                r_cut,
                rho_0_l,
            )
            rho_p = np.concatenate(
                [
                    self.bb_param.rho[
                        self.bb_param.rho * self.fluid_params.m < rho_min
                    ],
                    self.bb_param.rho[
                        self.bb_param.rho * self.fluid_params.m > rho_max
                    ],
                ]
            )
            P_p = np.concatenate(
                [
                    P[self.bb_param.rho * self.fluid_params.m < rho_min],
                    P[self.bb_param.rho * self.fluid_params.m > rho_max],
                ]
            )
            self.result.graphs_data["PVT"] = LJGraphData(
                x=rho_p * self.fluid_params.m,
                y=P_p * 1e-6,
                x_label="Density, kg/m$^3$",
                y_label="Pressure, MPa",
                legend="DFT EOS",
                x_exp=self.bb_param.rho * self.fluid_params.m,
                y_exp=self.bb_param.P * 1e-6,
                legend_exp="NIST data",
            )

        if self.bb_param.T >= self.fluid_params.T_c:
            self.result.graphs_data["PVT"] = LJGraphData(
                x=self.bb_param.rho * self.fluid_params.m,
                y=P * 1e-6,
                x_label="Density, kg/m$^3$",
                y_label="Pressure, MPa",
                legend="DFT EOS",
                x_exp=self.bb_param.rho * self.fluid_params.m,
                y_exp=self.bb_param.P * 1e-6,
                legend_exp="NIST data",
            )
        else:
            vapour_slice = slice(None, self.bb_param.n_vapour - 1)
            self.result.graphs_data["Vapour"] = LJGraphData(
                x=self.bb_param.rho[vapour_slice] * self.fluid_params.m,
                y=P[vapour_slice] * 1e-6,
                x_label="Density, kg/m$^3$",
                y_label="Pressure, MPa",
                legend="DFT EOS",
                x_exp=(self.bb_param.rho[vapour_slice] * self.fluid_params.m),
                y_exp=self.bb_param.P[vapour_slice] * 1e-6,
                legend_exp="NIST data",
            )

            liquid_slice = slice(self.bb_param.n_vapour, None)
            self.result.graphs_data["Liquid"] = LJGraphData(
                x=self.bb_param.rho[liquid_slice] * self.fluid_params.m,
                y=P[liquid_slice] * 1e-6,
                x_label="Density, kg/m$^3$",
                y_label="Pressure, MPa",
                legend="DFT EOS",
                x_exp=(self.bb_param.rho[liquid_slice] * self.fluid_params.m),
                y_exp=self.bb_param.P[liquid_slice] * 1e-6,
                legend_exp="NIST data",
            )
