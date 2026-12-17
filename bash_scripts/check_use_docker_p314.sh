#!/usr/bin/env bash

set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

docker_image="python:3.14-slim"
checker_image="pydft-check:python3.14"

if [[ "${PYDFT_CHECK_IN_CONTAINER:-0}" != "1" ]]; then
    if ! command -v docker >/dev/null 2>&1; then
        echo "Docker is not installed or is not available in PATH." >&2
        exit 1
    fi

    if ! docker info >/dev/null 2>&1; then
        echo "Docker daemon is unavailable." >&2
        echo "Start Docker and check that the current user can access it." >&2
        exit 1
    fi

    echo "Pulling $docker_image..."
    docker pull "$docker_image"

    echo "Building $checker_image..."
    docker build \
        --tag "$checker_image" \
        --file "$project_root/bash_scripts/Dockerfile.check" \
        "$project_root"

    echo "Running checks in Python 3.14 container..."
    docker run --rm \
        --env PYDFT_CHECK_IN_CONTAINER=1 \
        --env PYTHONDONTWRITEBYTECODE=1 \
        --volume "$project_root:/workspace" \
        --workdir /workspace \
        "$checker_image" \
        bash ./bash_scripts/check_use_docker_p314.sh
    exit
fi

required_python_version="3.14"
current_python_version="$(
    python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")'
)"
if [[ "$current_python_version" != "$required_python_version" ]]; then
    echo "Python $required_python_version is required; container has $current_python_version." >&2
    exit 1
fi

mapfile -d '' python_files < <(
    find . \
        -path ./.mamba -prune -o \
        -path ./gitlab_env -prune -o \
        -path ./.git -prune -o \
        -path './.venv*' -prune -o \
        -path ./venv -prune -o \
        -path ./build -prune -o \
        -path ./dist -prune -o \
        -name '*.py' -print0
)

if ((${#python_files[@]} == 0)); then
    echo "No Python files found."
    exit 1
fi

git config --global --add safe.directory "$project_root"
git diff --check origin/develop
/opt/cffconvert/bin/cffconvert --validate
python -m black --check --diff --config=pyproject.toml "${python_files[@]}"
python -m isort --check --diff --settings-path=pyproject.toml \
    "${python_files[@]}"
python -m flake8 --config=.flake8 "${python_files[@]}"
python -m mypy \
    --cache-dir=/tmp/pydft-mypy-cache \
    --config-file=mypy-numpy.ini \
    "${python_files[@]}"
python -m pytest -q -p no:cacheprovider
