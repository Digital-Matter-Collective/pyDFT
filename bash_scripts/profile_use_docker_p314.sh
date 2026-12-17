#!/usr/bin/env bash

set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

docker_image="python:3.14-slim"
profiler_image="pydft-profile:python3.14"

if [[ "${PYDFT_PROFILE_IN_CONTAINER:-0}" != "1" ]]; then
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

    echo "Building $profiler_image..."
    docker build \
        --tag "$profiler_image" \
        --file "$project_root/bash_scripts/Dockerfile.profile" \
        "$project_root"

    echo "Running profiler in Python 3.14 container..."
    docker run --rm \
        --env MPLCONFIGDIR=/tmp/matplotlib \
        --env PYDFT_PROFILE_IN_CONTAINER=1 \
        --env PYTHONDONTWRITEBYTECODE=1 \
        --user "$(id -u):$(id -g)" \
        --volume "$project_root:/workspace" \
        --workdir /workspace \
        "$profiler_image" \
        bash ./bash_scripts/profile_use_docker_p314.sh "$@"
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

profile_directory=".profiling"
profile_data="$profile_directory/runner.prof"
call_graph="$profile_directory/runner_callgraph.dot"
call_graph_image="$profile_directory/runner_callgraph.png"

if (($# > 1)); then
    echo "Usage: $0 [configuration.json]" >&2
    exit 1
fi

source_config="${1:-data/input_test.json}"
if [[ ! -f "$source_config" ]]; then
    echo "Configuration file does not exist: $source_config" >&2
    exit 1
fi

profile_temp_directory="$(mktemp -d)"
trap 'rm -rf -- "$profile_temp_directory"' EXIT
profile_config="$profile_temp_directory/config.json"
profile_results="$profile_temp_directory/results"

python -c '
import json
import sys

with open(sys.argv[1], encoding="utf-8") as source:
    config = json.load(source)
results = config.setdefault("results", {})
results["path_to_save"] = sys.argv[3]
results["show_images"] = False
with open(sys.argv[2], "w", encoding="utf-8") as destination:
    json.dump(config, destination)
' "$source_config" "$profile_config" "$profile_results"

mkdir -p "$profile_directory"

python -m cProfile -o "$profile_data" runner.py "$profile_config"
gprof2dot -f pstats "$profile_data" -o "$call_graph"
dot -Tpng "$call_graph" -o "$call_graph_image"

echo "Profiling data: $profile_data"
echo "Call graph source: $call_graph"
echo "Call graph image: $call_graph_image"
