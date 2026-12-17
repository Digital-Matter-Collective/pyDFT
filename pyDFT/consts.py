from numpy import pi
from scipy.constants import Avogadro, Boltzmann, atomic_mass, hbar

ATOMIC_MASS_CONSTANT_KG: float = atomic_mass
"""Atomic mass constant; [kg]."""
REDUCED_PLANCK_CONSTANT_J_S: float = hbar
"""Reduced Planck constant; [J s]."""
BOLTZMANN_CONSTANT_J_PER_K: float = Boltzmann
"""Boltzmann constant; [J K^-1]."""
AVOGADRO_CONSTANT_PER_MOL: float = Avogadro
"""Avogadro constant; [mol^-1]."""
M_INV3_TO_ANGSTROM_INV3: float = 1e-30
"""Number-density conversion factor from [m^-3] to [Å^-3]"""
pi_4: float = 1 / (4 * pi)
"""1/(4*pi)"""
pi_8: float = 1 / (8 * pi)
"""1/(8*pi)"""
pi_12: float = 1 / (12 * pi)
"""1/(12*pi)"""
