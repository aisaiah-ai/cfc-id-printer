#!/usr/bin/env bash
# Run CFC ID generator from project root (works from any cwd).
set -e
cd "$(dirname "$0")"
python3 main.py "$@"
