import jsonschema

from .exceptions import ConfigurationError, ConfigurationValidationError

schema_DFT: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["fluid", "solid", "calc_misc"],
    "properties": {
        "fluid": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "name",
                "density",
                "epsilon_ff",
                "sigma_ff",
                "T",
                "mol_mass",
            ],
            "properties": {
                "name": {"type": "string"},
                "density": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["unit", "value"],
                    "properties": {
                        "unit": {
                            "type": "string",
                            "enum": ["dimensionless", "kgm3", "gsm3"],
                        },
                        "value": {"type": "number", "minimum": 0},
                    },
                },
                "epsilon_ff": {"type": "number", "exclusiveMinimum": 0},
                "sigma_ff": {"type": "number", "exclusiveMinimum": 0},
                "T": {"type": "number", "exclusiveMinimum": 0},
                "mol_mass": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["unit", "value"],
                    "properties": {
                        "unit": {
                            "type": "string",
                            "enum": ["dalton", "kg", "g", "gmol"],
                        },
                        "value": {"type": "number", "exclusiveMinimum": 0},
                    },
                },
            },
        },
        "solid": {
            "type": "object",
            "additionalProperties": False,
            "required": ["name", "sigma_ss", "epsilon_ss", "rho_s", "delta_s"],
            "properties": {
                "name": {"type": "string"},
                "sigma_ss": {"type": "number", "exclusiveMinimum": 0},
                "epsilon_ss": {"type": "number", "exclusiveMinimum": 0},
                "rho_s": {"type": "number", "exclusiveMinimum": 0},
                "delta_s": {"type": "number", "exclusiveMinimum": 0},
            },
        },
        "calc_misc": {
            "type": "object",
            "additionalProperties": False,
            "required": ["H_cc"],
            "properties": {
                "H_cc": {"type": "number", "exclusiveMinimum": 0},
                "num": {"type": "integer", "minimum": 2},
                "max_picard_iter": {"type": "integer", "minimum": 1},
                "max_alpha_iter": {"type": "integer", "minimum": 1},
                "z0": {"type": ["string"]},
            },
        },
        "results": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "save_data": {"type": "boolean"},
                "save_images": {"type": "boolean"},
                "show_images": {"type": "boolean"},
                "save_report": {"type": "boolean"},
                "path_to_save": {"type": "string", "minLength": 1},
            },
        },
    },
}

schema_DFT_multirun: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["multiprocessing"],
    "properties": {
        "multiprocessing": {
            "type": "object",
            "additionalProperties": False,
            "required": ["run_parameters"],
            "properties": {
                "process_number": {"type": "integer", "minimum": 0},
                "run_parameters": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": [
                            "name_of_variable_parameter",
                            "subclass_of_variable_parameter",
                            "min_value",
                            "max_value",
                            "type_of_spacing",
                            "num_bins",
                        ],
                        "properties": {
                            "name_of_variable_parameter": {"type": "string"},
                            "subclass_of_variable_parameter": {
                                "type": "string",
                                "enum": ["fluid", "solid", "calc_misc"],
                            },
                            "min_value": {"type": "number"},
                            "max_value": {"type": "number"},
                            "type_of_spacing": {
                                "type": "string",
                                "enum": ["lin", "log"],
                            },
                            "num_bins": {"type": "integer", "minimum": 1},
                        },
                    },
                },
            },
        }
    },
}

schema_DFT_dir_run: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["multiprocessing"],
    "properties": {
        "results": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "save_data": {"type": "boolean"},
                "save_images": {"type": "boolean"},
                "show_images": {"type": "boolean"},
                "save_report": {"type": "boolean"},
                "path_to_save": {"type": "string", "minLength": 1},
            },
        },
        "multiprocessing": {
            "type": "object",
            "additionalProperties": False,
            "required": ["configs_directory"],
            "properties": {
                "process_number": {"type": "integer", "minimum": 0},
                "configs_directory": {"type": "string"},
            },
        },
    },
}

schema_LJ: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["fluid", "NM_params", "calc_misc"],
    "properties": {
        "fluid": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "name",
                "T_c",
                "mol_mass",
                "isotherm_file",
            ],
            "properties": {
                "name": {"type": "string"},
                "T_c": {"type": "number", "exclusiveMinimum": 0},
                "isotherm_file": {"type": "string", "minLength": 1},
                "mol_mass": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["unit", "value"],
                    "properties": {
                        "unit": {
                            "type": "string",
                            "enum": ["dalton", "kg", "g", "gmol"],
                        },
                        "value": {"type": "number", "exclusiveMinimum": 0},
                    },
                },
            },
        },
        "NM_params": {
            "type": "object",
            "additionalProperties": False,
            "required": ["alpha", "gamma", "rho", "sigma"],
            "properties": {
                "alpha": {"type": "number", "exclusiveMinimum": 0},
                "gamma": {"type": "number", "exclusiveMinimum": 1},
                "rho": {
                    "type": "number",
                    "exclusiveMinimum": 0,
                    "exclusiveMaximum": 1,
                },
                "sigma": {
                    "type": "number",
                    "exclusiveMinimum": 0,
                    "exclusiveMaximum": 1,
                },
                "calls_Max": {"type": "integer", "minimum": 1},
            },
        },
        "calc_misc": {
            "type": "object",
            "additionalProperties": False,
            "required": ["e_min", "e_max", "s_min", "s_max", "r_cut"],
            "properties": {
                "e_min": {"type": "number", "exclusiveMinimum": 0},
                "e_max": {"type": "number", "exclusiveMinimum": 0},
                "s_min": {"type": "number", "exclusiveMinimum": 0},
                "s_max": {"type": "number", "exclusiveMinimum": 0},
                "r_cut": {
                    "oneOf": [
                        {"type": "string", "const": "inf"},
                        {"type": "number", "exclusiveMinimum": 0},
                    ]
                },
            },
        },
        "results": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "save_data": {"type": "boolean"},
                "save_images": {"type": "boolean"},
                "show_images": {"type": "boolean"},
                "save_report": {"type": "boolean"},
                "path_to_save": {"type": "string", "minLength": 1},
            },
        },
    },
}


schema_EOS: dict = {
    "type": "object",
    "additionalProperties": False,
    "required": ["fluid", "calc_misc"],
    "properties": {
        "fluid": {
            "type": "object",
            "additionalProperties": False,
            "required": [
                "name",
                "T",
                "T_c",
                "epsilon_ff",
                "sigma_ff",
                "mol_mass",
                "isotherm_file",
            ],
            "properties": {
                "name": {"type": "string"},
                "T": {"type": "number", "exclusiveMinimum": 0},
                "T_c": {"type": "number", "exclusiveMinimum": 0},
                "epsilon_ff": {"type": "number", "exclusiveMinimum": 0},
                "sigma_ff": {"type": "number", "exclusiveMinimum": 0},
                "mol_mass": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["unit", "value"],
                    "properties": {
                        "unit": {
                            "type": "string",
                            "enum": ["dalton", "kg", "g", "gmol"],
                        },
                        "value": {"type": "number", "exclusiveMinimum": 0},
                    },
                },
                "isotherm_file": {"type": "string", "minLength": 1},
            },
        },
        "calc_misc": {
            "type": "object",
            "additionalProperties": False,
            "required": ["r_cut"],
            "properties": {
                "r_cut": {
                    "oneOf": [
                        {"type": "string", "const": "inf"},
                        {"type": "number", "exclusiveMinimum": 0},
                    ]
                },
                "P_phtr": {"type": "number", "exclusiveMinimum": 0},
                "rho_min": {"type": "number", "exclusiveMinimum": 0},
                "rho_max": {"type": "number", "exclusiveMinimum": 0},
            },
        },
        "results": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "save_data": {"type": "boolean"},
                "save_images": {"type": "boolean"},
                "show_images": {"type": "boolean"},
                "save_report": {"type": "boolean"},
                "path_to_save": {"type": "string", "minLength": 1},
            },
        },
    },
}


def require_config_section(config: dict, section: str) -> dict:
    """Return a non-empty object from a configuration.

    Raises
    ------
    ConfigurationError
        If the top-level configuration or requested section is invalid.
    """
    if not isinstance(config, dict):
        raise ConfigurationError("Configuration must be a JSON object.")

    try:
        value = config[section]
    except KeyError as exc:
        raise ConfigurationError(
            f"Missing '{section}' section in configuration."
        ) from exc

    if not isinstance(value, dict):
        raise ConfigurationError(
            f"Configuration section '{section}' must be a JSON object."
        )
    if not value:
        raise ConfigurationError(
            f"Configuration section '{section}' must not be empty."
        )
    return value


def validate_config(
    config: dict, config_type: str = "Not set", config_path: str = "Not set"
) -> None:
    """Validate a configuration and raise a descriptive error on failure."""
    schemas = {
        "DFT": schema_DFT,
        "DFT_multirun": schema_DFT_multirun,
        "DFT_dir_run": schema_DFT_dir_run,
        "LJ": schema_LJ,
        "EOS": schema_EOS,
    }

    try:
        schema = schemas[config_type]
    except KeyError as exc:
        valid_types = ", ".join(schemas)
        raise ConfigurationValidationError(
            f"Unknown configuration type '{config_type}' for '{config_path}'. "
            f"Expected one of: {valid_types}."
        ) from exc

    try:
        jsonschema.validate(instance=config, schema=schema)
    except jsonschema.ValidationError as exc:
        property_path = " -> ".join(map(str, exc.absolute_path)) or "<root>"
        raise ConfigurationValidationError(
            f"Invalid {config_type} configuration '{config_path}' at "
            f"'{property_path}': {exc.message}; rule: "
            f"{exc.validator} == {exc.validator_value!r}."
        ) from exc
