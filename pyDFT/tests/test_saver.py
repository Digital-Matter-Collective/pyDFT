from pathlib import Path

import pytest

from ..exceptions import ConfigurationError
from ..saver import _prepare_save_options


def test_prepare_save_options_rejects_blank_path() -> None:
    config = {"results": {"path_to_save": "   "}}

    with pytest.raises(
        ConfigurationError,
        match="path_to_save must not be empty",
    ):
        _prepare_save_options(config)


def test_prepare_save_options_reuses_existing_directory(
    tmp_path: Path,
) -> None:
    results_directory = tmp_path / "results"
    results_directory.mkdir()

    options = _prepare_save_options(
        {"results": {"path_to_save": str(results_directory)}}
    )

    assert Path(options.path) == results_directory


def test_prepare_save_options_handles_repeated_file_collisions(
    tmp_path: Path,
) -> None:
    requested_path = tmp_path / "results"
    requested_path.write_text("occupied", encoding="utf-8")
    Path(f"{requested_path}_").write_text("occupied", encoding="utf-8")

    options = _prepare_save_options(
        {"results": {"path_to_save": str(requested_path)}}
    )

    expected_path = Path(f"{requested_path}__")
    assert Path(options.path) == expected_path
    assert expected_path.is_dir()
