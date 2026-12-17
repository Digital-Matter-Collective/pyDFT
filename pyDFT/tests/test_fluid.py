import pytest
from numpy import pi

from ..consts import (
    ATOMIC_MASS_CONSTANT_KG,
    BOLTZMANN_CONSTANT_J_PER_K,
    REDUCED_PLANCK_CONSTANT_J_S,
)
from ..fluid import Fluid, FluidLJ


def test_gmol_mass_is_supported_by_both_fluid_models() -> None:
    mass_value = 18.0
    mass = {"unit": "gmol", "value": mass_value}
    temperature = 300.0
    fluid = Fluid(
        {
            "fluid": {
                "sigma_ff": 3.0e-10,
                "T": temperature,
                "epsilon_ff": 100.0,
                "mol_mass": mass,
            }
        }
    )
    fluid_lj = FluidLJ(
        {
            "fluid": {
                "name": "test",
                "T_c": 500.0,
                "mol_mass": mass,
            }
        }
    )

    expected_mass_kg = mass_value * ATOMIC_MASS_CONSTANT_KG
    expected_wavelength = (
        2
        * pi
        * REDUCED_PLANCK_CONSTANT_J_S**2
        / (expected_mass_kg * BOLTZMANN_CONSTANT_J_PER_K * temperature)
    ) ** 0.5

    assert fluid.L == pytest.approx(expected_wavelength)
    assert fluid_lj.m == pytest.approx(expected_mass_kg)
    assert fluid_lj.m_dalton == pytest.approx(mass_value)
