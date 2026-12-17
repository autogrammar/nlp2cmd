"""Report source, installation and wheel provenance on explicit request."""

from argparse import Action
from pathlib import Path

_DISTRIBUTION = "nlp2cmd"
_PACKAGES = ("nlp2cmd", "app2schema")


def _source_project(root: Path) -> str | None:
    import tomllib

    if not (root / "src/nlp2cmd").is_dir():
        return None
    try:
        with (root / "pyproject.toml").open("rb") as stream:
            project = tomllib.load(stream).get("project", {})
    except (OSError, ValueError):
        return None
    if isinstance(project, dict) and project.get("name") == _DISTRIBUTION:
        version = project.get("version")
        return version if isinstance(version, str) else None
    return None


def _source_head(root: Path) -> str | None:
    import subprocess

    if not (root / ".git").exists():
        return None
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
            timeout=3,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip()


def _installed_facts() -> dict | None:
    import json
    from importlib.metadata import PackageNotFoundError, distribution

    try:
        package = distribution(_DISTRIBUTION)
    except PackageNotFoundError:
        return None

    try:
        direct = json.loads(package.read_text("direct_url.json") or "{}")
        editable = direct.get("dir_info", {}).get("editable") is True
    except (OSError, ValueError, AttributeError):
        editable = None
    return {"version": package.version, "editable": editable}


def _wheel_parity(wheel: Path, source: Path) -> str:
    from zipfile import BadZipFile, ZipFile

    try:
        modules = {
            path.relative_to(source).as_posix(): path
            for package in _PACKAGES
            for path in (source / package).rglob("*.py")
            if path.is_file()
        }
        with ZipFile(wheel) as archive:
            entries = [item for item in archive.infolist() if item.filename.endswith(".py")]
            names = {item.filename for item in entries}
            if not modules or len(entries) != len(names) or names != modules.keys():
                return "build_file_mismatch"
            for entry in entries:
                path = modules[entry.filename]
                if (
                    entry.file_size != path.stat().st_size
                    or archive.read(entry) != path.read_bytes()
                ):
                    return "build_content_differs"
    except (OSError, BadZipFile, RuntimeError, NotImplementedError):
        return "unreadable"
    return "match"


def _wheel_facts(root: Path) -> dict | None:
    from datetime import UTC, datetime

    try:
        wheels = [
            (path.stat(), path)
            for path in (root / "dist").glob(f"{_DISTRIBUTION}-*.whl")
            if path.is_file()
        ]
    except OSError:
        return None
    if not wheels:
        return None
    stat, wheel = max(wheels, key=lambda item: (item[0].st_mtime_ns, item[1].name))
    return {
        "name": wheel.name,
        "version": wheel.name.split("-", 2)[1],
        "size": stat.st_size,
        "mtime": datetime.fromtimestamp(stat.st_mtime, UTC).isoformat(),
        "parity": _wheel_parity(wheel, root / "src"),
    }


def probe(root: Path | None = None) -> dict:
    """Compare the active source tree, installed metadata and newest wheel."""
    installed = _installed_facts()
    location = Path(__file__).resolve()
    candidates = (
        (location.parents[2], Path.cwd()) if location.parents[1].name == "src" else (Path.cwd(),)
    )
    if root is not None:
        candidates = (root,)
    for candidate in candidates:
        version = _source_project(candidate)
        if version is not None:
            return {
                "source": {"version": version, "head": _source_head(candidate)},
                "installed": installed,
                "built": _wheel_facts(candidate),
            }
    return {"source": None, "installed": installed, "built": None}


def version_report(program: str) -> str:
    """Keep the CLI version header and present all observed facts separately."""
    from nlp2cmd import __version__

    facts = probe()
    lines = [f"{program} version {__version__}"]
    source = facts["source"]
    installed = facts["installed"]
    built = facts["built"]

    lines.append(
        f"source: {source['version']} (HEAD {source['head'] or 'unavailable'})"
        if source
        else "source: unavailable"
    )
    if installed:
        mode = {True: "editable", False: "standard", None: "mode unknown"}[installed["editable"]]
        lines.append(f"installed: {installed['version']} ({mode})")
    else:
        lines.append("installed: unavailable")
    if built:
        lines.append(
            f"built: {built['name']} ({built['size']} bytes, {built['mtime']}, {built['parity']})"
        )
    else:
        lines.append("built: unavailable")
    if source and any(item and item["version"] != source["version"] for item in (installed, built)):
        lines.append("warning: version_mismatch")
    return "\n".join(lines)


class VersionAction(Action):
    """Emit the shared version report before starting an argparse command."""

    def __call__(self, parser, namespace, values, option_string=None):
        print(version_report(parser.prog))
        parser.exit()
