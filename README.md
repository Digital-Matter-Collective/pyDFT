# pyDFT

[![DOI](https://img.shields.io/badge/DOI-10.1016%2Fj.ces.2021.117383-blue)](https://doi.org/10.1016/j.ces.2021.117383)

## Description

pyDFT is a Python implementation of classical Density Functional Theory
(c-DFT) for one-component Lennard-Jones fluids. It provides tools for:

- calculating equilibrium fluid-density distributions in slit-like
  nanopores;
- evaluating a c-DFT equation of state for a bulk fluid;
- fitting Lennard-Jones parameters to isothermal data from the
  [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/fluid/);
- running parameter sweeps and directory-based calculations in parallel.

The project currently targets **Python 3.14**.

## Installation

Clone or download the repository, open its root directory, and create an
isolated Python 3.14 environment.

On Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks the activation script, see Microsoft's
[execution-policy documentation](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies).

The repository is currently run directly from its checkout. Packaging metadata
for `pip install pyDFT` has not been added yet.

## Quick start

Run the included single-calculation example from the repository root:

```bash
python runner.py
```

It uses [`data/input_test.json`](data/input_test.json) by default. Pass another
configuration as an optional positional argument:

```bash
python ./runner.py path/to/config.json
```

The same interface is available in every repository runner. Use `--help` to
show its default configuration and description. On Windows, or when executable
permissions are unavailable, prefix the same commands with `python`:

```powershell
python runner.py path\to\config.json
```

Show the version stored in the checkout:

```bash
python runner.py --version
```

To start a calculation from Python code:

```python
from pyDFT.runners import run_all

result = run_all("data/input_test.json")
```

Additional entry scripts demonstrate the other supported modes:

| Script | Purpose | Default configuration |
|---|---|---|
| `runner_multiproc.py` | Parameter sweep | `data/input_test_multiproccessing.json` |
| `runner_multiproc_dir.py` | Run configurations from a directory | `data/input_test_multirun_dir.json` |
| `runner_LJ_param.py` | Fit Lennard-Jones parameters | `data/input_LJ.json` |
| `runner_cDFT_EOS.py` | Evaluate the bulk c-DFT equation of state | `data/input_test_cDFT_EOS.json` |

Result output and its destination are controlled by the `results` section of
the selected JSON configuration. The library raises `PyDFTError` subclasses
for expected pyDFT failures. Repository runners catch these exceptions at the
command-line boundary, write a concise message to standard error, and exit with
status 1. Unexpected exceptions remain uncaught and include a traceback for
debugging. Calculations do not continue with an empty or partially valid
configuration.

## Documentation

- [Single c-DFT calculations](docs/cDFT.md)
- [Parallel c-DFT calculations](docs/multiprocessing_cDFT.md)
- [Lennard-Jones parameters search](docs/LJ_params_search.md)
- [Bulk c-DFT equation of state](docs/cDFT_EOS.md)
- [Contribution guide](CONTRIBUTING.md)

The files in `data/` are working configuration examples. The utility
[`misc_scripts/prepare_NIST_data.py`](misc_scripts/prepare_NIST_data.py)
prepares NIST isothermal data for Lennard-Jones fitting.

## Tests

Run formatting and static-analysis checks from the repository root:

```bash
./bash_scripts/prepare.sh
```

Then run the test suite:

```bash
python -m pytest -n 3
```

Both commands are expected to run in Python 3.14. The preparation script may
format files in place, so review the resulting diff before committing.

## Scientific references

The software is associated with:

> Vaganova, M. et al. *Linking theoretical and simulation approaches to study
> fluids in nanoporous media: Molecular dynamics and classical density
> functional theory*. Chemical Engineering Science 250 (2022), 117383.
> [https://doi.org/10.1016/j.ces.2021.117383](https://doi.org/10.1016/j.ces.2021.117383)

Additional background:

- Ravikovitch, P. I., Vishnyakov, A., and Neimark, A. V. *Density functional
  theories and molecular simulations of adsorption and phase transitions in
  nanopores*. Physical Review E 64 (2001), 011602.
- Wu, J. *Density functional theory for chemical engineering: From capillarity
  to soft materials*. AIChE Journal 52 (2006), 1169–1193.
- Roth, R. *Fundamental measure theory for hard-sphere mixtures: a review*.
  Journal of Physics: Condensed Matter 22 (2010), 063102.

See [`CITATION.cff`](CITATION.cff) for citation metadata.

## License

pyDFT is distributed under the [MIT License](LICENSE).
