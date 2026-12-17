import pytest

from .._version import __version__
from ..cli import run_cli


def test_run_cli_prints_application_version(
    capsys: pytest.CaptureFixture[str],
) -> None:
    def runner(_: str) -> object:
        raise AssertionError("Runner must not be called for --version")

    with pytest.raises(SystemExit) as error:
        run_cli(
            runner=runner,
            default_config="config.json",
            description="test",
            argv=["--version"],
        )

    assert error.value.code == 0
    assert capsys.readouterr().out.endswith(f" {__version__}\n")
