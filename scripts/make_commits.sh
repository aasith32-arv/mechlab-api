#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
echo "Building granular commit history (target: 150 total commits)..."
python3 scripts/commit_replay.py
echo "Done. Total commits:"
git rev-list --count HEAD
