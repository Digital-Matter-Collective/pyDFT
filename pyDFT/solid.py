from .config_validation import require_config_section


class Solid:
    """
    Solid - Class of fluid parameters
    """

    sigma_ss: float
    """molecule size parameter for LJ potential; [m]"""
    epsilon_ss: float
    """dimensionless energy parameter of the Lennard-Jones (LJ)
    potential minimum"""
    rho_s: float
    """density of solid; [1/m^3], zero if not necessary"""
    delta_s: float
    """Distance between layers of atoms in the wall; [m]"""

    def __init__(self, config: dict) -> None:
        """
        Solid class constructor

        Parameters
        ----------
        config : dict
            configuration parameters.

        Raises
        ------
        ConfigurationError
            If the solid section is missing or empty.
        """
        solid_params = require_config_section(config, "solid")

        self.sigma_ss = solid_params["sigma_ss"]
        self.epsilon_ss = solid_params["epsilon_ss"]
        self.rho_s = solid_params["rho_s"]
        self.delta_s = solid_params["delta_s"]
