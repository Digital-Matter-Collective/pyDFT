#!/usr/bin/env python3

from pyDFT.cli import run_cli
from pyDFT.runners import run_all


def main() -> None:
    run_cli(
        runner=run_all,
        default_config="./data/input_test_multirun_dir.json",
        description="Run pyDFT configurations from a directory.",
    )


if __name__ == '__main__':
    main()
