#!/usr/bin/env bash

set -euo pipefail

project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

required_python_version="3.14"
current_python_version="$(
    python -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")'
)"
if [[ "$current_python_version" != "$required_python_version" ]]; then
    echo "Python $required_python_version is required; current version is $current_python_version." >&2
    exit 1
fi

if ! command -v gprof2dot >/dev/null 2>&1; then
    echo "gprof2dot is not installed in the current Python environment." >&2
    echo "Install it with: python -m pip install -r requirements_profiling.txt" >&2
    exit 1
fi

if ! command -v dot >/dev/null 2>&1; then
    case "$(uname -s)" in
        Linux*)
            install_hint="Install Graphviz with your Linux package manager."
            ;;
        Darwin*)
            install_hint="Install Graphviz with: brew install graphviz"
            ;;
        CYGWIN* | MINGW* | MSYS*)
            install_hint="Install Graphviz and add its bin directory to PATH."
            ;;
        *)
            install_hint="Install Graphviz and make the dot command available in PATH."
            ;;
    esac
    echo "Graphviz command 'dot' is not available in PATH." >&2
    echo "$install_hint" >&2
    exit 1
fi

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

python -m cProfile -o runner.prof runner.py "$profile_config"
gprof2dot -f pstats runner.prof -o runner_callgraph.dot
dot -Tpng runner_callgraph.dot -o runner_mindmap.png

echo "Profiling data: runner.prof"
echo "Call graph source: runner_callgraph.dot"
echo "Call graph image: runner_mindmap.png"
