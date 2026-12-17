"""Command-line helpers for the repository runner scripts."""

import argparse
from collections.abc import Callable, Sequence

from ._version import __version__
from .exceptions import PyDFTError

Runner = Callable[[str], object]


def run_cli(
    runner: Runner,
    default_config: str,
    description: str,
    argv: Sequence[str] | None = None,
) -> None:
    """Run a calculation with an optional configuration path argument.

    Expected pyDFT errors are rendered as concise command-line messages and
    terminate the process with status 1. Unexpected exceptions are not caught,
    so their traceback remains available for debugging.
    """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.add_argument(
        "config",
        nargs="?",
        default=default_config,
        help="path to a JSON configuration file (default: %(default)s)",
    )
    args = parser.parse_args(argv)

    try:
        runner(args.config)
    except PyDFTError as exc:
        parser.exit(status=1, message=f"{parser.prog}: error: {exc}\n")
