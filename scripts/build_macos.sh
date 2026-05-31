#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

uv sync --all-groups
uv run pyinstaller --clean --noconfirm registration_collector.spec

echo "Built: dist/registration-collector"
