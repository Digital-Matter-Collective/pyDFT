import json
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parents[2]
TEST_CONFIGS_DIR = Path(__file__).parent / "configs"
RUNNER_CASES = (
    (
        "runner.py",
        "./data/input_test.json",
        "Run a pyDFT calculation.",
    ),
    (
        "runner_LJ_param.py",
        "./data/input_LJ.json",
        "Fit Lennard-Jones parameters with pyDFT.",
    ),
    (
        "runner_multiproc.py",
        "./data/input_test_multiproccessing.json",
        "Run a pyDFT parameter sweep.",
    ),
    (
        "runner_multiproc_dir.py",
        "./data/input_test_multirun_dir.json",
        "Run pyDFT configurations from a directory.",
    ),
)


def _run_script(
    script_name: str,
    *arguments: str,
    cwd: Path = PROJECT_ROOT,
    timeout: int = 30,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(PROJECT_ROOT / script_name), *arguments],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
        timeout=timeout,
    )


@pytest.mark.parametrize(
    ("script_name", "default_config", "description"),
    RUNNER_CASES,
)
def test_runner_help(
    script_name: str,
    default_config: str,
    description: str,
) -> None:
    completed = _run_script(script_name, "--help")

    assert completed.returncode == 0
    assert description in completed.stdout
    assert default_config in completed.stdout
    assert completed.stderr == ""


@pytest.mark.parametrize(
    "script_name",
    [case[0] for case in RUNNER_CASES],
)
def test_runner_reports_missing_config_without_traceback(
    script_name: str,
    tmp_path: Path,
) -> None:
    missing_config = tmp_path / "missing.json"

    completed = _run_script(
        script_name,
        str(missing_config),
        cwd=tmp_path,
    )

    assert completed.returncode == 1
    assert completed.stdout == ""
    assert f"{script_name}: error:" in completed.stderr
    expected_error = f"Configuration file not found: '{missing_config}'."
    assert expected_error in completed.stderr
    assert "Traceback" not in completed.stderr


def test_runner_completes_calculation(tmp_path: Path) -> None:
    config = json.loads(
        (TEST_CONFIGS_DIR / "test_1.json").read_text(encoding="utf-8")
    )
    results_path = tmp_path / "results"
    config["results"] = {
        "save_data": False,
        "save_images": False,
        "show_images": False,
        "save_report": False,
        "path_to_save": str(results_path),
    }
    config_path = tmp_path / "config.json"
    config_path.write_text(json.dumps(config), encoding="utf-8")

    completed = _run_script(
        "runner.py",
        str(config_path),
        timeout=180,
    )

    assert completed.returncode == 0, completed.stderr
    assert "Traceback" not in completed.stderr
    assert results_path.is_dir()
