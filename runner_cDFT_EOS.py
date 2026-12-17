#!/usr/bin/env python3

from pyDFT.cli import run_cli
from pyDFT.runners import run_cDFT_EOS


def main() -> None:
    run_cli(
        runner=run_cDFT_EOS,
        default_config="./data/input_test_cDFT_EOS.json",
        description="Evaluate the bulk c-DFT equation of state with pyDFT.",
    )


if __name__ == '__main__':
    main()
