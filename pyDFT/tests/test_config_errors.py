import json
from pathlib import Path

import jsonschema
import pytest

from ..config_validation import require_config_section, validate_config
from ..exceptions import (
    ConfigurationError,
    ConfigurationReadError,
    ConfigurationValidationError,
)
from ..misc import read_config
from ..runners import make_pool_dir

TEST_CONFIGS_DIR = Path(__file__).parent / "configs"


def _load_test_config(name: str) -> dict:
    config: object = json.loads(
        (TEST_CONFIGS_DIR / name).read_text(encoding="utf-8")
    )
    if not isinstance(config, dict):
        raise TypeError(f"Test configuration '{name}' must be a JSON object.")
    return config


def test_missing_config_file_raises_with_cause(tmp_path: Path) -> None:
    config_path = tmp_path / "missing.json"

    with pytest.raises(ConfigurationReadError) as error:
        read_config(str(config_path))

    assert str(config_path) in str(error.value)
    assert isinstance(error.value.__cause__, FileNotFoundError)


def test_invalid_json_raises_without_printing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    config_path = tmp_path / "invalid.json"
    config_path.write_text("{", encoding="utf-8")

    with pytest.raises(ConfigurationReadError) as error:
        read_config(str(config_path))

    assert str(config_path) in str(error.value)
    assert isinstance(error.value.__cause__, json.JSONDecodeError)
    assert capsys.readouterr().out == ""


def test_schema_error_contains_path_and_rule(tmp_path: Path) -> None:
    config_path = tmp_path / "invalid_dft.json"
    config_path.write_text(
        json.dumps({"fluid": {}, "solid": {}, "calc_misc": {}}),
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationValidationError) as error:
        read_config(str(config_path))

    message = str(error.value)
    assert str(config_path) in message
    assert "Invalid DFT configuration" in message
    assert "rule: required" in message
    assert isinstance(error.value.__cause__, jsonschema.ValidationError)


def test_required_section_reports_its_name() -> None:
    with pytest.raises(
        ConfigurationError, match="Missing 'fluid' section"
    ) as error:
        require_config_section({}, "fluid")

    assert isinstance(error.value.__cause__, KeyError)


def test_empty_section_is_rejected() -> None:
    with pytest.raises(
        ConfigurationError,
        match="Configuration section 'calc_misc' must not be empty",
    ):
        require_config_section({"calc_misc": {}}, "calc_misc")


def test_unavailable_config_directory_raises_with_cause(tmp_path: Path) -> None:
    config_directory = tmp_path / "missing"

    with pytest.raises(ConfigurationReadError) as error:
        make_pool_dir({"configs_directory": str(config_directory)}, {})

    assert str(config_directory) in str(error.value)
    assert isinstance(error.value.__cause__, FileNotFoundError)


def test_dft_schema_rejects_zero_temperature_and_fractional_grid() -> None:
    config = _load_test_config("test_1.json")
    config["fluid"]["T"] = 0

    with pytest.raises(ConfigurationValidationError, match="exclusiveMinimum"):
        validate_config(config, config_type="DFT", config_path="test")

    config = _load_test_config("test_1.json")
    config["calc_misc"]["num"] = 10.5

    with pytest.raises(ConfigurationValidationError, match="rule: type"):
        validate_config(config, config_type="DFT", config_path="test")

    config = _load_test_config("test_1.json")
    config["results"] = {"path_to_save": ""}

    with pytest.raises(ConfigurationValidationError, match="minLength"):
        validate_config(config, config_type="DFT", config_path="test")


def test_multiprocessing_schema_requires_integer_counts() -> None:
    config: dict = {
        "multiprocessing": {
            "process_number": 1.5,
            "run_parameters": [
                {
                    "name_of_variable_parameter": "T",
                    "subclass_of_variable_parameter": "fluid",
                    "min_value": 100.0,
                    "max_value": 200.0,
                    "type_of_spacing": "lin",
                    "num_bins": 2,
                }
            ],
        }
    }

    with pytest.raises(ConfigurationValidationError, match="rule: type"):
        validate_config(
            config,
            config_type="DFT_multirun",
            config_path="test",
        )

    config["multiprocessing"]["process_number"] = 1
    config["multiprocessing"]["run_parameters"][0]["num_bins"] = 0

    with pytest.raises(ConfigurationValidationError, match="rule: minimum"):
        validate_config(
            config,
            config_type="DFT_multirun",
            config_path="test",
        )


def test_lj_schema_rejects_unsafe_numeric_values() -> None:
    config = _load_test_config("test_4.json")
    config["NM_params"]["gamma"] = 1

    with pytest.raises(ConfigurationValidationError, match="exclusiveMinimum"):
        validate_config(config, config_type="LJ", config_path="test")

    config = _load_test_config("test_4.json")
    config["NM_params"]["calls_Max"] = 10.5

    with pytest.raises(ConfigurationValidationError, match="rule: type"):
        validate_config(config, config_type="LJ", config_path="test")

    config = _load_test_config("test_4.json")
    config["calc_misc"]["r_cut"] = "finite"

    with pytest.raises(
        ConfigurationValidationError,
        match=r"calc_misc -> r_cut",
    ):
        validate_config(config, config_type="LJ", config_path="test")


def test_schemas_reject_unknown_properties() -> None:
    config = _load_test_config("test_1.json")
    config["fluid"]["temperatur"] = 77.4

    with pytest.raises(
        ConfigurationValidationError,
        match="additionalProperties",
    ):
        validate_config(config, config_type="DFT", config_path="test")

    multirun_config = {
        "multiprocessing": {
            "run_parameters": [
                {
                    "name_of_variable_parameter": "T",
                    "subclass_of_variable_parameter": "fluid",
                    "min_value": 100.0,
                    "max_value": 200.0,
                    "type_of_spacing": "lin",
                    "num_bins": 2,
                    "num_bin": 2,
                }
            ]
        }
    }

    with pytest.raises(
        ConfigurationValidationError,
        match="additionalProperties",
    ):
        validate_config(
            multirun_config,
            config_type="DFT_multirun",
            config_path="test",
        )


def test_lj_schema_requires_correctly_spelled_isotherm_key() -> None:
    config = _load_test_config("test_4.json")
    validate_config(config, config_type="LJ", config_path="test")

    config["fluid"].pop("isotherm_file")

    with pytest.raises(ConfigurationValidationError):
        validate_config(config, config_type="LJ", config_path="test")
