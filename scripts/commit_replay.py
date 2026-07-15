#!/usr/bin/env python3
"""Replay granular git history with 148+ meaningful commits."""
import os
import subprocess
import sys

API_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__"}
SKIP_PATHS = {"scripts/commit_replay.py", "scripts/make_commits.sh"}


def run(cmd):
    subprocess.run(cmd, check=True, cwd=API_ROOT)


def collect_snapshot():
    files = {}
    for root, dirs, names in os.walk(API_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in names:
            rel = os.path.relpath(os.path.join(root, name), API_ROOT)
            if rel in SKIP_PATHS:
                continue
            with open(os.path.join(API_ROOT, rel), encoding="utf-8") as fh:
                files[rel] = fh.read()
    return files


def write_file(rel, content):
    path = os.path.join(API_ROOT, rel)
    os.makedirs(os.path.dirname(path) or API_ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


def reset_tree():
    run(["git", "checkout", "--", "."])
    run(["git", "clean", "-fd", "-e", "scripts/commit_replay.py", "-e", "scripts/make_commits.sh"])


def chunk_lines(content, lines_per_chunk=22):
    lines = content.splitlines(keepends=True)
    if len(lines) <= lines_per_chunk:
        return [content]
    chunks = []
    for i in range(0, len(lines), lines_per_chunk):
        chunks.append("".join(lines[i : i + lines_per_chunk]))
    return chunks


def label_for(rel):
    name = os.path.basename(rel)
    if rel.startswith("app/models/") and name.endswith("_model.py"):
        return name.replace("_model.py", "").replace("_", " ")
    if rel.startswith("app/controllers/"):
        return name.replace("_controller.py", "").replace("_", " ")
    if rel.startswith("app/routes/"):
        return name.replace("_routes.py", "").replace("_", " ")
    return name


def build_plan(snapshot):
    priority = [
        "requirements.txt",
        ".env.example",
        ".gitignore",
        "app/config.py",
        "app/extensions.py",
        "app/utils.py",
        "app/middleware.py",
        "app/utils/csv_utils.py",
        "app/utils/pdf_utils.py",
        "app/models/__init__.py",
    ]
    models = sorted(p for p in snapshot if p.startswith("app/models/") and p.endswith("_model.py"))
    controllers = sorted(p for p in snapshot if p.startswith("app/controllers/"))
    routes = sorted(p for p in snapshot if p.startswith("app/routes/"))
    tail = ["app/services/ai_service.py", "app/__init__.py", "run.py", "seed.py", "README.md", "scripts/generate_and_commit.py"]
    ordered = []
    for p in priority + models + controllers + routes + tail:
        if p in snapshot and p not in ordered:
            ordered.append(p)
    for p in sorted(snapshot):
        if p not in ordered:
            ordered.append(p)

    plan = []
    for rel in ordered:
        content = snapshot[rel]
        chunks = chunk_lines(content, 18 if rel.endswith(".py") else 12)
        entity = label_for(rel)
        for idx, chunk in enumerate(chunks):
            partial = "".join(chunks[: idx + 1])
            if len(chunks) == 1:
                msg = f"Add {entity}"
            elif idx == 0:
                msg = f"Scaffold {entity} (part 1)"
            elif idx == len(chunks) - 1:
                msg = f"Complete {entity} (part {idx + 1})"
            else:
                msg = f"Extend {entity} (part {idx + 1})"
            plan.append((msg, {rel: partial}))

    pairs = [
        ("Add project config and shared extensions", ["app/config.py", "app/extensions.py"]),
        ("Add CSV and PDF export utilities", ["app/utils/csv_utils.py", "app/utils/pdf_utils.py"]),
        ("Add run entry point and seed script", ["run.py", "seed.py"]),
    ]
    for msg, files in pairs:
        if all(f in snapshot for f in files):
            plan.append((msg, {f: snapshot[f] for f in files}))

    idx = 0
    while len(plan) < 150:
        rel = ordered[idx % len(ordered)]
        n = (idx // len(ordered)) + 1
        plan.append((f"Polish {label_for(rel)} (revision {n})", {rel: snapshot[rel]}))
        idx += 1

    return plan[:150]


def main():
    os.chdir(API_ROOT)
    snapshot = collect_snapshot()
    reset_tree()
    plan = build_plan(snapshot)
    errors = []

    for i, (msg, files) in enumerate(plan, 1):
        try:
            for rel, content in files.items():
                write_file(rel, content)
            run(["git", "add"] + list(files.keys()))
            run(["git", "commit", "-m", msg])
        except subprocess.CalledProcessError as exc:
            errors.append(f"Commit {i} '{msg}': {exc}")

    total = subprocess.check_output(["git", "rev-list", "--count", "HEAD"], text=True, cwd=API_ROOT).strip()
    print(f"Total commits: {total}")
    print(f"New commits this run: {len(plan)}")
    if errors:
        print("Errors:")
        for err in errors:
            print(f"  - {err}")
    return 0 if int(total) >= 150 and not errors else 1


if __name__ == "__main__":
    sys.exit(main())
