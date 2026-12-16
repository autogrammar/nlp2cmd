"""Resolve the version of this wheel or of the active source tree."""

from pathlib import Path


def get_version() -> str:
    location = Path(__file__).resolve()
    if location.parents[1].name == "src":
        project_file = location.parents[2] / "pyproject.toml"
        if project_file.is_file():
            import tomllib

            with project_file.open("rb") as stream:
                project = tomllib.load(stream).get("project", {})
            if project.get("name") == "nlp2cmd":
                return project["version"]

    from importlib.metadata import PackageNotFoundError, version

    try:
        return version("nlp2cmd")
    except PackageNotFoundError:
        return "0+unknown"
