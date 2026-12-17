"""Console entry points for optional nlp2cmd tools."""

import argparse
from importlib.resources import as_file, files
from pathlib import Path
import os
import shutil
import subprocess

from nlp2cmd.version_probe import VersionAction


def setup_main(argv: list[str] | None = None) -> int:
    """Set up the user-level cache for optional browser dependencies."""
    parser = argparse.ArgumentParser(
        prog="nlp2cmd-setup",
        description="Configure the cache for optional browser dependencies.",
    )
    parser.add_argument("--version", action=VersionAction, nargs=0, help="Show version provenance")
    cache_home = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    parser.add_argument("--cache-dir", type=Path, default=cache_home / "nlp2cmd" / "external")
    args = parser.parse_args(argv)
    try:
        from nlp2cmd.utils.external_cache import ExternalCacheManager

        manager = ExternalCacheManager(cache_dir=args.cache_dir)
        if not manager.setup_environment():
            print("Could not configure the cache environment.")
            return 1
        if not manager.is_playwright_cached() and not manager.install_playwright_if_needed():
            print("Could not complete Playwright setup.")
            return 1
    except (ImportError, OSError) as exc:
        print(f"Setup failed: {exc}")
        return 1
    print(f"Cache directory: {manager.cache_dir}")
    return 0


def desktop_main(argv: list[str] | None = None) -> int:
    """Run the packaged Linux installer after parsing command-line options."""
    parser = argparse.ArgumentParser(
        prog="nlp2cmd-install-desktop",
        description="Install Linux desktop integration tools with the system package manager.",
    )
    parser.add_argument("--version", action=VersionAction, nargs=0, help="Show version provenance")
    parser.parse_args(argv)
    bash = shutil.which("bash")
    if bash is None:
        parser.exit(1, "nlp2cmd-install-desktop requires Bash.\n")
    resource = files("nlp2cmd").joinpath("data", "install_desktop_tools.sh")
    with as_file(resource) as script:
        return subprocess.run([bash, str(script)], check=False).returncode
