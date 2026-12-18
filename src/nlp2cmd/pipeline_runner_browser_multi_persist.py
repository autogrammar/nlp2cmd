from __future__ import annotations

import time
from typing import Any, Literal
from urllib.parse import urlparse

from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState
from nlp2cmd.pipeline_runner_utils import (
    _debug,
    _filter_form_fields,
    RunnerResult,
    get_timestamp,
    ask_for_screenshot,
    take_screenshot,
)
from nlp2cmd.utils.clipboard import copy_to_clipboard
from nlp2cmd.utils.company_website import is_company_website
from nlp2cmd.utils.output_path import prepare_output_path, write_entries
from nlp2cmd.utils.yaml_compat import yaml

ActionOutcome = RunnerResult | Literal["continue"] | None


def _is_website(url: str) -> bool:
    url = url.lower()
    return url.startswith(("http://", "https://")) and is_company_website(url)


def _first_value(item: dict[str, Any], *keys: str) -> str:
    return next((str(item[key]).strip() for key in keys if item.get(key)), "")


def _entry_lines(records: list[Any]) -> list[str]:
    """One line for each different record: its address, or all of its values."""
    websites = [_first_value(it, "website") for it in records if isinstance(it, dict) and "website" in it]
    only_websites = any(map(_is_website, websites))

    def line(item: Any) -> str:
        if not isinstance(item, dict):
            return str(item).strip()
        if only_websites:
            website = _first_value(item, "website")
            return website if _is_website(website) else ""
        if websites:  # the profiles show no company website, so save the profile addresses
            return _first_value(item, "oferteo_url", "url")
        if item.get("url") or item.get("oferteo_url"):
            return _first_value(item, "url", "oferteo_url")
        return " ".join(str(value) for value in item.values()).strip()

    unique: dict[str, str] = {}
    for text in map(line, records):
        if text:
            unique.setdefault(text.lower(), text)
    return list(unique.values())


def _print_report(state: MultiActionState, **report: Any) -> None:
    state.console_wrapper.print(
        yaml.safe_dump(report, sort_keys=False, allow_unicode=True).rstrip(), language="yaml"
    )


def _copy_lines(state: MultiActionState, lines: list[str]) -> None:
    copied, error = copy_to_clipboard("\n".join(lines) + "\n")
    if copied:
        _print_report(state, status="copied_to_clipboard", lines=len(lines))
    else:
        _print_report(state, status="clipboard_copy_skipped", reason="no_clipboard_tool", error=error)


class BrowserMultiPersistMixin:
    """Persist extracted data from legacy multi-action runs."""

    def _legacy_multi_save_to_file(
        self,
        state: MultiActionState,
        action_spec: dict[str, Any],
        action_index: int,
    ) -> ActionOutcome:
        """Save the extracted data to a file, and print or copy it on request."""
        try:
            filename = action_spec.get("filename", "extracted_data.txt")
            _debug(f"save_to_file: saving {len(state.extracted_data)} items to {filename}")
            if not state.extracted_data:
                state.console_wrapper.print(
                    "⚠️  No data to save (extraction produced no results)", language="text"
                )
                return "continue"

            lines = _entry_lines(state.extracted_data)
            filepath, entries = write_entries(filename, lines, state.extracted_data)
            state.console_wrapper.print(f"💾 Saved {entries} entries to {filepath.resolve()}", language="text")

            if action_spec.get("also_print") or action_spec.get("print_to_terminal"):
                try:
                    state.console_wrapper.print("\n".join(lines), language="text")
                except Exception as pe:
                    _debug(f"save_to_file: print failed: {pe}")
            if action_spec.get("also_copy") or action_spec.get("copy_to_clipboard"):
                _copy_lines(state, lines)

            _print_report(state, status="saved_to_file", filename=str(filepath.resolve()), entries=entries)
            _debug(f"save_to_file: wrote {entries} entries to {filepath.resolve()}")
        except Exception as e:
            return RunnerResult(success=False, kind="dom", error=f"Action {action_index}: Save to file failed: {e}")

    def _legacy_multi_save_to_csv(
        self,
        state: MultiActionState,
        action_spec: dict[str, Any],
        action_index: int,
    ) -> ActionOutcome:
            # Save extracted data to a CSV file
            try:
                filename = action_spec.get("filename", "companies.csv")
                _debug(f"save_to_csv: saving {len(state.extracted_data)} items to {filename}")

                if not state.extracted_data:
                    state.console_wrapper.print("⚠️  No data to save (extraction produced no results)", language="text")
                    return "continue"

                import csv
                from io import StringIO

                filepath = prepare_output_path(filename)

                # Determine fieldnames from first item
                fieldnames = list(state.extracted_data[0].keys()) if state.extracted_data else ["name", "website"]

                with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    for item in state.extracted_data:
                        writer.writerow(item)

                state.console_wrapper.print(f"💾 Saved {len(state.extracted_data)} entries to CSV: {filepath.resolve()}", language="text")
                state.console_wrapper.print(
                    yaml.safe_dump(
                        {
                            "status": "saved_to_csv",
                            "filename": str(filepath.resolve()),
                            "entries": len(state.extracted_data),
                            "columns": fieldnames,
                        },
                        sort_keys=False, allow_unicode=True,
                    ).rstrip(),
                    language="yaml",
                )
                _debug(f"save_to_csv: wrote {len(state.extracted_data)} rows to {filepath.resolve()}")

            except Exception as e:
                return RunnerResult(success=False, kind="dom", error=f"Action {action_index}: Save to CSV failed: {e}")

