# Contributing to pyDFT

Thank you for contributing to pyDFT. This project targets Python 3.14.

## Development environment

Create and activate an isolated environment with Python 3.14:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Do not reuse a virtual environment created with another Python version or on
another operating system. A Python 3.14 Docker container is also suitable for
development and verification.

## Making changes

1. Create a focused branch from the current development branch.
2. Keep unrelated formatting, data conversion, and functional changes in
   separate commits.
3. Add or update tests for every behavior change and bug fix.
4. Preserve backward compatibility of the public API unless the change is
   explicitly documented as breaking.
5. Do not commit generated results, virtual environments, caches, or profiling
   output.

Use PEP 8 names for new code: `snake_case` for functions and methods,
`PascalCase` for classes, and `UPPER_CASE` for constants. Public functions and
classes should have type annotations and concise docstrings that state units
for physical quantities.

## Configuration changes

Configuration files are part of the user-facing interface. When adding or
changing a parameter:

- update the corresponding JSON Schema in `pyDFT/config_validation.py`;
- validate types, ranges, required keys, and accepted units;
- update the relevant document in `docs/` and an example configuration;
- add tests for both valid and invalid values;
- raise a descriptive exception for invalid input instead of printing an error
  and continuing the calculation.

## Formatting and static analysis

Run the project preparation script from the repository root:

```bash
./bash_scripts/prepare.sh
```

The script runs mypy, isort, Black, and Flake8. Isort and Black may modify
files, so review the resulting diff before committing. Make sure each command
reports success; the script is currently interactive and its final exit code
alone is not sufficient to prove that every check passed.

Also check whitespace errors:

```bash
git diff --check
```

## Tests

Run the complete test suite from the repository root:

```bash
pytest -n 3
```

Tests must not depend on the caller's working directory. Build paths relative
to the test module, for example:

```python
from pathlib import Path

_HERE = Path(__file__).parent
config_path = _HERE / "configs" / "test_1.json"
```

Use physically and numerically justified tolerances for floating-point
comparisons. Prefer `numpy.testing.assert_allclose` where appropriate.

## Versioning

`pyDFT/_version.py` is the single source of the application version. Every
repository runner exposes it through `--version`.

After formatting and tests pass on `develop` or `main`, the GitLab
`update_version` job runs `scripts/update_version.sh`, commits the updated
version, and creates the corresponding internal tag. The generated
`Auto-update-version` commit is skipped by the next versioning pipeline to
avoid a loop. Local Git hooks are not required.

Version increments are selected from the source commit message:

- `[API]` increments the third component;
- `[STAGE]` increments the second component;
- both markers increment both components;
- a commit without either marker increments the fourth component.

The short source-commit hash is appended to the value reported by
`--version`; the internal tag contains only the numeric components.

## Profiling

For profiling in the current Python 3.14 environment, install the profiling
dependency and make sure the platform-specific Graphviz `dot` command is
available in `PATH`:

```bash
python -m pip install -r requirements_profiling.txt
./bash_scripts/profile.sh
```

The local script checks the Python version and required commands. To use
another configuration, pass its path as an argument:

```bash
./bash_scripts/profile.sh data/input_test_multirun_dir.json
```

Alternatively, run the isolated Docker variant:

```bash
./bash_scripts/profile_use_docker_p314.sh
```

The Docker script checks Docker availability and builds a Linux image with
Python 3.14 and Graphviz. It accepts the same optional configuration argument.
The local script writes its files to the repository root; the Docker script
writes them to `.profiling/`. All generated profiling files are ignored by
Git. Both variants profile a temporary copy of the selected configuration and
write calculation results to a temporary directory, leaving the configured
results directory unchanged.

## Pull requests

A pull request should include:

- a short explanation of the problem and the chosen solution;
- tests demonstrating the new behavior or preventing the regression;
- documentation and schema updates when configuration or public API changes;
- confirmation that static checks and pytest pass on Python 3.14;
- no unrelated generated files or bulk formatting changes.

By contributing, you agree that your contribution is distributed under the
project's MIT License.
