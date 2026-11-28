import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
project = tomllib.loads((ROOT / "pyproject.toml").read_text())
vercel = json.loads((ROOT / "vercel.json").read_text())
requirements = [line.strip() for line in (ROOT / "requirements.txt").read_text().splitlines() if line.strip() and not line.lstrip().startswith("#")]


def _name(spec):
    return re.split(r"[<>=!~]", spec, maxsplit=1)[0].strip()


def test_dependency_manifests_are_aligned_and_include_document_readers():
    pyproject_deps = project["project"]["dependencies"]
    assert {_name(x) for x in requirements} == {_name(x) for x in pyproject_deps}
    names = {_name(x).lower() for x in requirements}
    assert {"pypdf", "python-docx", "openpyxl", "python-pptx", "psycopg[pool,binary]"} <= names
    assert project["project"]["requires-python"] == ">=3.12,<3.13"
    assert project["tool"]["vercel"]["entrypoint"] == "main:app"


def test_vercel_function_and_crons_match_the_protected_app_routes():
    function = vercel["functions"]["main.py"]
    assert function["maxDuration"] == 60
    assert "tests/**" in function["excludeFiles"]
    assert ".env*" in function["excludeFiles"] and "**/*.sqlite" in function["excludeFiles"]
    cron_map = {item["path"]: item["schedule"] for item in vercel["crons"]}
    assert cron_map["/cron/agent-worker"] == "*/15 * * * *"
    assert cron_map["/cron/digest"] == "0 7 * * *"
    main_source = (ROOT / "main.py").read_text()
    assert 'if path == "/cron/agent-worker"' in main_source
    assert 'if path == "/cron/digest"' in main_source


def test_gitignore_excludes_secrets_and_personal_database_files():
    ignore = (ROOT / ".gitignore").read_text()
    assert ".env.*" in ignore and "!.env.example" in ignore
    assert "*.sqlite" in ignore and "*.db" in ignore and "backups/" in ignore


def test_release_packager_excludes_secrets_and_local_databases(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("cora_package_release", ROOT / "scripts" / "package_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    for required in module.REQUIRED_FILES:
        path = tmp_path / required
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("release fixture")
    (tmp_path / ".env").write_text("SECRET=do-not-package")
    (tmp_path / ".env.production").write_text("SECRET=do-not-package")
    (tmp_path / ".env.example").write_text("EXAMPLE=value")
    (tmp_path / "private.sqlite").write_bytes(b"db")
    (tmp_path / "cache").mkdir()
    (tmp_path / "cache" / "__pycache__").mkdir()
    (tmp_path / "cache" / "__pycache__" / "x.pyc").write_bytes(b"bytecode")

    names = {path.relative_to(tmp_path).as_posix() for path in module.release_files(tmp_path)}
    assert ".env.example" in names
    assert ".env" not in names and ".env.production" not in names
    assert "private.sqlite" not in names
    assert "cache/__pycache__/x.pyc" not in names


def test_release_archive_builds_and_verifies_without_local_state(tmp_path):
    import importlib.util
    import zipfile
    spec = importlib.util.spec_from_file_location("cora_package_release_build", ROOT / "scripts" / "package_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    for required in module.REQUIRED_FILES:
        path = tmp_path / required
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("release fixture")
    (tmp_path / "local.sqlite").write_bytes(b"private database")
    (tmp_path / ".env").write_text("SECRET=private")
    output = tmp_path.parent / (tmp_path.name + "-release-test.zip")
    result = module.build_release_zip(tmp_path, output)
    assert result["verified"] is True
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()
        assert all(not name.endswith((".sqlite", ".db", "/.env")) for name in names)
        assert any(name.endswith("/.env.example") for name in names) is False
    output.unlink()


def test_release_cli_refuses_to_certify_a_non_target_python_runtime(monkeypatch):
    import importlib.util
    import pytest
    spec = importlib.util.spec_from_file_location("cora_package_release_runtime", ROOT / "scripts" / "package_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from collections import namedtuple
    VersionInfo = namedtuple("version_info", "major minor micro releaselevel serial")
    monkeypatch.setattr(module.sys, "version_info", VersionInfo(3, 13, 5, "final", 0))
    with pytest.raises(RuntimeError, match="pinned to Python 3.12"):
        module.run_prepackage_checks(ROOT)


def test_release_packager_skips_symlinks_and_rejects_archive_inside_source(tmp_path):
    import importlib.util
    import pytest
    spec = importlib.util.spec_from_file_location("cora_package_release_symlinks", ROOT / "scripts" / "package_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    for required in module.REQUIRED_FILES:
        path = tmp_path / required
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("release fixture")
    outside = tmp_path.parent / (tmp_path.name + "-private-secret.txt")
    outside.write_text("must not be included")
    link = tmp_path / "linked-secret.txt"
    try:
        link.symlink_to(outside)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks are not available in this test environment")

    names = {path.relative_to(tmp_path).as_posix() for path in module.release_files(tmp_path)}
    assert "linked-secret.txt" not in names
    with pytest.raises(ValueError, match="outside the source tree"):
        module.build_release_zip(tmp_path, tmp_path / "release.zip")
    outside.unlink(missing_ok=True)
