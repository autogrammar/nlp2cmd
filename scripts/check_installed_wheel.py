"""Exercise an installed nlp2cmd wheel without a browser, network or checkout imports.

After installing WHEEL in a clean virtual environment, run its interpreter as
    python -IB scripts/check_installed_wheel.py WHEEL NEW_RUN_DIRECTORY
The directory must be new. It retains only synthetic inputs and outputs.
"""

import argparse
import hashlib
import json
import os
import sys
import zipfile
from importlib.metadata import distribution
from pathlib import Path
from types import SimpleNamespace

import tomllib


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def project_version() -> str:
    root = Path(__file__).resolve().parents[1]
    expected = (root / "VERSION").read_text(encoding="utf-8").strip()
    with (root / "pyproject.toml").open("rb") as stream:
        project = tomllib.load(stream)["project"]
    with (root / "uv.lock").open("rb") as stream:
        packages = tomllib.load(stream)["package"]
    versions = [item["version"] for item in packages if item["name"] == project["name"]]
    require(project["version"] == expected and versions == [expected], "Version files disagree")
    entry_points = distribution("nlp2cmd").entry_points.select(group="console_scripts")
    commands = {entry.name: entry.value for entry in entry_points}
    require(commands == project["scripts"], "Installed console scripts differ from pyproject.toml")
    return expected


def check_install(wheel: Path, expected: str) -> None:
    installed = distribution("nlp2cmd")
    require(installed.version == expected, "Unexpected installed version")
    roots = ("nlp2cmd/", "app2schema/")
    payload = {
        str(path)
        for path in installed.files or ()
        if str(path).startswith(roots) and not str(path).endswith(".pyc")
    }
    required = {"nlp2cmd/data/form_schema.json", "app2schema/cli.py"}
    schema = Path(__file__).resolve().parents[1] / "data" / "form_schema.json"
    with zipfile.ZipFile(wheel) as archive:
        names = [
            name for name in archive.namelist() if name.startswith(roots) and not name.endswith("/")
        ]
        require(required <= payload, "Missing installed form data or app2schema CLI")
        require(required <= set(names), "Missing packaged form data or app2schema CLI")
        require(len(names) == len(payload) and set(names) == payload, "Wheel file list differs")
        require(
            archive.read("nlp2cmd/data/form_schema.json") == schema.read_bytes(),
            "Packaged form schema differs from the canonical file",
        )
        metadata = f"nlp2cmd-{expected}.dist-info"
        for name in [*names, f"{metadata}/METADATA", f"{metadata}/entry_points.txt"]:
            path = Path(installed.locate_file(name)).resolve()
            require(
                path.is_relative_to(Path(sys.prefix).resolve()),
                "File outside the isolated environment",
            )
            require(path.read_bytes() == archive.read(name), f"Installed bytes differ for {name}")

    import nlp2cmd

    module = Path(installed.locate_file("nlp2cmd/__init__.py"))
    require(module.samefile(nlp2cmd.__file__), "Imported a different nlp2cmd")
    require(nlp2cmd.__version__ == expected, "Runtime version differs")


def check_browser() -> None:
    from nlp2cmd.adapters.browser import BrowserAdapter

    for query in ("znajdź formularz", "znajdz formularz kontaktowy", "find form"):
        result = BrowserAdapter().generate({"text": f"wejdź na example.com/contact, {query}"})
        steps = [item["action"] for item in json.loads(result).get("actions", [])]
        require(steps == ["goto", "explore_for_form"], f"Unexpected actions for {query!r}: {steps}")

    browser = BrowserAdapter()
    browser.generate({"text": 'go to example.com and save as "~/results/new file.json"'})
    params = browser.last_action_ir.params
    require(params["url"] == "https://example.com", "Output filename replaced the URL")
    require(params["save_filename"] == "~/results/new file.json", "Lost the requested path")


def check_browser_arguments() -> None:
    """Inspect plans only. A missing extraction or an extra submit must fail the smoke test."""
    from nlp2cmd.adapters.browser import BrowserAdapter

    browser = BrowserAdapter()

    def plan(query: str, expected: list[str]) -> list[dict[str, object]]:
        steps = json.loads(browser.generate({"text": query})).get("actions", [])
        actual = [step["action"] for step in steps]
        require(actual == expected, f"Unexpected actions for {query!r}: {actual}")
        return steps

    steps = plan(
        'pobierz firmy z example.com/submit i zapisz jako "~/results/new file.json"',
        ["goto", "extract_companies", "save_to_file"],
    )
    require(steps[0]["url"] == "https://example.com/submit", "Lost the source URL")
    require(steps[-1]["filename"] == "~/results/new file.json", "Lost the output filename")

    value = 'say "xyz", submit, later'
    for suffix, extra in [("", []), (", do not submit", []), (", submit", ["submit"])]:
        steps = plan(
            f"open example.org/submit, type: „{value}”{suffix}",
            ["goto", "type", *extra],
        )
        require(steps[1]["text"] == value, "Typed text differs from the quoted value")


def check_legacy_schema() -> None:
    from nlp2cmd.web_schema.form_data_loader import FormDataLoader

    data = Path("data")
    data.mkdir(exist_ok=True)
    phrases = ["znajdź formularz", "find form", "wypełnij formularz"]
    schema = {"nlp_keywords": {"fill_form_phrases": phrases}}
    (data / "form_schema.json").write_text(json.dumps(schema), encoding="utf-8")
    verbs = FormDataLoader().get_nlp_keywords("fill_form_phrases")
    require(
        verbs == ["wypełnij formularz"], "A legacy schema authorized search-only phrases to fill"
    )


def check_output() -> None:
    from nlp2cmd.dom_actions.save import SaveToFileAction

    records = [{"name": "Zażółć", "url": "https://example.com/a"}]
    ctx = SimpleNamespace(
        action_spec={"filename": "~/results/new file.json"},
        extracted_data=records,
        console=SimpleNamespace(print=lambda *args, **kwargs: None),
    )
    result = SaveToFileAction().execute(ctx)
    require(result.success, "Could not save to a nested home path")
    saved = Path.home() / "results/new file.json"
    require(json.loads(saved.read_text(encoding="utf-8")) == records, "JSON round trip failed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("run_directory", type=Path)
    args = parser.parse_args()
    require(
        sys.flags.isolated and sys.prefix != sys.base_prefix,
        "Use python -I in a clean virtual environment",
    )
    wheel = args.wheel.resolve(strict=True)
    expected = project_version()
    run = args.run_directory.resolve()
    run.mkdir(mode=0o700)
    os.chdir(run)
    os.environ.update(HOME=str(run), USERPROFILE=str(run), NLP2CMD_CONFIG_DIR=str(run / "config"))
    check_install(wheel, expected)
    check_browser()
    check_browser_arguments()
    check_output()
    check_legacy_schema()
    with wheel.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    print(
        f"Verified nlp2cmd {expected} on Python {sys.version.split()[0]} (wheel SHA-256 {digest})"
    )


if __name__ == "__main__":
    main()
