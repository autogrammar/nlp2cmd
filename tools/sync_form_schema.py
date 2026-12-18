"""Check or refresh the wheel resource from the canonical data/form_schema.json.

Run with --write after editing the canonical file. Both resources are read
through FormDataLoader, which removes legacy search-only verbs from fill intent.
Compare --fingerprint output in the checkout and from an empty directory with
an isolated interpreter and the wheel installed. This only generates plans.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path


def prompts():
    """Generate the same bilingual requests in the checkout and the clean environment."""
    yield from [
        'pobierz firmy z katalog.pl i zapisz jako "firmy.json"',
        'pobierz firmy z katalog.pl i zapisz jako "wyniki/firmy.json"',
        "wyświetl artykuł z example.org i zapisz do pliku ~/wynik.json",
        "go to example.org and get companies",
        "go to example.org and show article",
        "wejdź na example.org/a, znajdź formularz",
        "go to example.org/contact, fill the form",
    ]
    starts = ("wejdź na", "otwórz", "go to", "open")
    sites = (
        "example.org",
        "example.com/news",
        "example.net/submit",
        "https://example.net/contact",
        "katalog.pl",
        "https://example.com/archive/page",
        "https://resend.example.org",
        "https://example.org/contact?send=y",
        "example.org/jobs",
        "example.net/reports",
        "example.com/blog",
        "example.com/firmy",
        "https://example.net/a",
        "https://example.org/docs",
        "forms.example.com",
        "https://example.net/site#submit",
    )
    actions = (
        "znajdź formularz",
        "znajdz formularz kontaktowy",
        "find form",
        "find a contact form",
        "wypełnij formularz",
        "fill form",
        "fill the form",
        "znajdź formularz i wypełnij",
        "wyświetl artykuł",
        "pokaż artykuł o Pythonie",
        "show article",
        "read article",
        "pobierz firmy",
        "lista firm",
        "wyszukaj firmy",
        "zbierz adresy",
        "get companies",
        "extract companies",
        "company directory",
        "wyświetl artykuły",
        "list articles",
        "wpisz w pole: abc, naciśnij enter",
        "type: test",
        "znajdź kontakt",
    )
    endings = (
        "",
        ", zapisz wyniki",
        ", save results",
        ' i zapisz jako "wyniki/firmy.json"',
        " and save as result.csv",
        ", zapisz do pliku ~/data.txt",
        ", save to file log.JSON",
        " i zapisz jako artykuł.txt",
        ", zapisz dane",
        ' and save as "out/report 2.json"',
        ", save data",
        ", zapisz do pliku",
        ", write to file",
        ", zapisz w pliku wynik.csv",
        " and save as outputs/a.txt",
    )
    for start, site, action, end in product(starts, sites, actions, endings):
        yield f"{start} {site}, {action}{end}"


def digest(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def fingerprint() -> dict[str, int | str]:
    from nlp2cmd.adapters.browser import BrowserAdapter

    adapter = BrowserAdapter()
    queries = list(prompts())
    results = {}
    for query in queries:
        plan = json.loads(adapter.generate({"text": query}))
        ir = adapter.last_action_ir
        actions = [step["action"] for step in plan.get("actions", [plan])]
        outcome = digest([plan, ir.action_id, ir.params, ir.explanation, ir.confidence])
        results[digest(query)] = [outcome, actions]
    if len(queries) != len(results):
        raise ValueError("Duplicate verification prompts")
    return {"size": len(queries), "inputs": digest(queries), "outcomes": digest(results)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--fingerprint", action="store_true", help="Print hashes of generated browser plans"
    )
    mode.add_argument("--write", action="store_true", help="Update the packaged copy")
    args = parser.parse_args()
    if args.fingerprint:
        print(json.dumps(fingerprint(), sort_keys=True))
        return 0
    root = Path(__file__).resolve().parents[1]
    source = root / "data/form_schema.json"
    target = root / "src/nlp2cmd/data/form_schema.json"
    if source.resolve() != source or target.resolve() != target:
        parser.error("Expected regular paths inside the checkout")
    payload = source.read_bytes()
    schema = json.loads(payload)
    if not isinstance(schema, dict) or not isinstance(schema.get("nlp_keywords"), dict):
        parser.error("Missing nlp_keywords in data/form_schema.json")
    if target.is_file() and target.read_bytes() == payload:
        return 0
    if not args.write:
        parser.error("Packaged form schema is stale. Run with --write and review the diff.")
    target.write_bytes(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
