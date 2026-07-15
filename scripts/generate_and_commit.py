#!/usr/bin/env python3
"""Generate AI Mechanical Virtual Lab API and make granular git commits."""
import os
import subprocess
import sys

API_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(API_ROOT)

FILES = {}


def add(path, content):
    FILES[path] = content


def commit(msg, paths):
    for p in paths:
        full = os.path.join(API_ROOT, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(FILES[p])
    subprocess.run(["git", "add"] + paths, check=True, cwd=API_ROOT)
    subprocess.run(["git", "commit", "-m", msg], check=True, cwd=API_ROOT)


if __name__ == "__main__":
    print("Scaffold generator — models defined in this script for reference.")
    print("Use scripts/make_commits.sh for granular commit history.")
    print(f"API root: {API_ROOT}")
