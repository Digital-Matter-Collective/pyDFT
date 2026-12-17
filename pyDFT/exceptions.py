"""Exceptions raised by pyDFT calculations."""


class PyDFTError(Exception):
    """Base class for errors reported by pyDFT."""


class ConfigurationError(PyDFTError):
    """Base class for invalid or unavailable configuration data."""


class ConfigurationReadError(ConfigurationError):
    """Raised when configuration input cannot be read or decoded."""


class ConfigurationValidationError(ConfigurationError):
    """Raised when configuration data does not satisfy its JSON Schema."""


class NumericalError(PyDFTError):
    """Base class for numerical calculation errors."""


class IncorrectSolutionError(NumericalError):
    """Raised when a calculation reaches a physically invalid solution."""


class ConvergenceError(NumericalError):
    """Raised when an iterative calculation does not converge."""
