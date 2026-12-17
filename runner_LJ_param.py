#!/usr/bin/env python3

from pyDFT.cli import run_cli
from pyDFT.runners import run_LJ


def main() -> None:
    run_cli(
        runner=run_LJ,
        default_config="./data/input_LJ.json",
        description="Fit Lennard-Jones parameters with pyDFT.",
    )


if __name__ == '__main__':
    main()
