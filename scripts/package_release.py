"""Build a clean CORA source release without local secrets or personal databases.

This script packages source only. It deliberately does not claim that a release is
production-ready; run the deployment readiness checks in the target Vercel project.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile

REQUIRED_FILES = (
    "main.py",
    "pyproject.toml",
    "requirements.txt",
    "vercel.json",
    "public/index.html",
    "public/brain.html",
    "README.md",
    "TEST_REPORT.md",
    "RELEASE_CHECKLIST.md",
)
EXCLUDED_DIRS = {
    ".git", ".vercel", ".venv", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "htmlcov",
}
EXCLUDED_SUFFIXES = {
    ".db", ".sqlite", ".sqlite3", ".pyc", ".pyo", ".log", ".bak", ".backup",
}


def _is_excluded(path: Path) -> bool:
    parts = set(path.parts)
    if parts & EXCLUDED_DIRS:
        return True
    name = path.name
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        return True
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    if name.endswith((".sqlite-wal", ".sqlite-shm", ".db-wal", ".db-shm")):
        return True
    return False


def release_files(root: Path) -> list[Path]:
    root = root.resolve()
    missing = [name for name in REQUIRED_FILES if not (root / name).is_file()]
    if missing:
        raise FileNotFoundError("Release source is missing required files: " + ", ".join(missing))
    selected = []
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file() or _is_excluded(path.relative_to(root)):
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            raise RuntimeError(f"A release source path escapes the project root: {path.relative_to(root)}")
        selected.append(path)
    return sorted(selected, key=lambda path: path.relative_to(root).as_posix())



def run_prepackage_checks(root: Path) -> None:
    """Run the complete local release gate before the CLI creates an archive."""
    root = root.resolve()
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError(
            f"This release is pinned to Python 3.12, but the packager is running on {sys.version_info.major}.{sys.version_info.minor}. "
            "Run the release gate with Python 3.12; do not certify a different runtime."
        )
    env = dict(os.environ)
    env["PYTHONPATH"] = str(root) + os.pathsep + env.get("PYTHONPATH", "")
    commands = [
        ["python", "-m", "compileall", "-q", "."],
        ["python", "-m", "pytest", "-q"],
        ["python", "tests/phase1_modules_check.py"],
        ["python", "tests/phase1_integration_check.py"],
        ["python", "tests/test_brain_foundation.py"],
        ["python", "tests/test_brain_api.py"],
        ["python", "tests/test_extensions.py"],
        ["python", "tests/test_integrations_research.py"],
        ["python", "tests/test_command_first_research.py"],
        ["python", "tests/test_00_connectors.py"],
        ["python", "tests/test_ui_upgrade.py"],
    ]
    for command in commands:
        completed = subprocess.run(command, cwd=root, env=env, text=True)
        if completed.returncode:
            raise RuntimeError("Release check failed: " + " ".join(command))

    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js is required to validate the dashboard JavaScript before packaging.")
    for page in ("public/index.html", "public/brain.html"):
        html = (root / page).read_text(encoding="utf-8")
        import re
        scripts = re.findall(r"<script\b[^>]*>(.*?)</script\s*>", html, re.I | re.S)
        for index, source in enumerate(scripts):
            if not source.strip():
                continue
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
                handle.write(source)
                temporary = Path(handle.name)
            try:
                checked = subprocess.run([node, "--check", str(temporary)], capture_output=True, text=True)
                if checked.returncode:
                    raise RuntimeError(f"JavaScript syntax failed: {page} script {index}: {checked.stderr}")
            finally:
                temporary.unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as handle:
        handle.write((root / "public/sw.js").read_text(encoding="utf-8"))
        temporary = Path(handle.name)
    try:
        checked = subprocess.run([node, "--check", str(temporary)], capture_output=True, text=True)
        if checked.returncode:
            raise RuntimeError("Service-worker JavaScript syntax failed: " + checked.stderr)
    finally:
        temporary.unlink(missing_ok=True)

    json.loads((root / "vercel.json").read_text(encoding="utf-8"))
    tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))


def build_release_zip(root: Path, output: Path) -> dict:
    root = root.resolve()
    output = output.resolve()
    if output == root or root in output.parents:
        raise ValueError("The release archive must be written outside the source tree.")
    files = release_files(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in files:
            relative = (Path(root.name) / path.relative_to(root)).as_posix()
            info = zipfile.ZipInfo(relative, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(output, "r") as archive:
        bad = archive.testzip()
        if bad:
            raise zipfile.BadZipFile(f"Archive verification failed at {bad}")
        names = archive.namelist()
        if any(_is_excluded(Path(name)) for name in names):
            raise RuntimeError("The release archive contains a forbidden local or secret file.")
    return {"path": str(output), "files": len(files), "bytes": output.stat().st_size, "verified": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run_prepackage_checks(args.root)
    result = build_release_zip(args.root, args.output)
    print(f"Verified source archive: {result['path']} ({result['files']} files, {result['bytes']} bytes)")
    print("All local release checks passed. Archive verification is not production deployment certification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
