from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from typing import Any, Optional
from urllib.parse import urlparse

from nlp2cmd.adapters.base import AdapterConfig, BaseDSLAdapter, SafetyPolicy
from nlp2cmd.ir import ActionIR
from nlp2cmd.web_schema.form_data_loader import FormDataLoader
from nlp2cmd.web_schema.site_explorer import SiteExplorer

_DEBUG = os.environ.get("NLP2CMD_DEBUG", "").lower() in ("1", "true", "yes")


# A save verb and the words up to the file name, without leaving the clause or
# naming a source ("save the table from 'example.com'").
_SAVE_VERB = (
    r"\b(?:zapisz|zapisać|zapisac|wyeksportuj|eksportuj|save|write|export)\b"
    r"(?:(?!\b(?:from|on|z|ze|na)\b)[^,;'\"„“”‘’«»]){0,40}?"
)
# The same without the source limit: "save the page from x.com as NAME".
_SAVE_VERB_ANY = r"\b(?:zapisz|zapisać|zapisac|wyeksportuj|eksportuj|save|write|export)\b[^,;'\"„“”‘’«»]{0,80}?"
_FILE_NAME = r"[\w.-]+\.\w{1,5}\b(?![/@])"
_ROOTED_PATH = r"(?:~|\.{1,2})?/(?:[\w.-]+/)*" + _FILE_NAME
_ANY_PATH = r"(?:(?:~|\.{1,2})?/)?(?:[\w.-]+/)+" + _FILE_NAME
# Match paths inside the same paired quotes used to mask commands. A quoted
# argument is a filename only when it follows an output instruction.
_OUTPUT_PREFIX = re.compile(
    r"\b(?:pliku?|file)\s+$|" + _SAVE_VERB_ANY + r"\b(?:jako|as)\s+$|" + _SAVE_VERB + "$",
    re.IGNORECASE,
)
_QUOTED_FILE = re.compile(r"((?!\w+://).*[^\s/]\.\w{1,5})")
_OUTPUT_PATH_PATTERNS = (
    r"\b(?:pliku?|file)\s+(" + _ROOTED_PATH + "|" + _ANY_PATH + ")",
    _SAVE_VERB_ANY + r"\b(?:jako|as)\s+(" + _ROOTED_PATH + "|" + _ANY_PATH + ")",
    _SAVE_VERB_ANY + r"\b(?:do|to|w|in)\s+(" + _ROOTED_PATH + ")",
)
_SAVE_AS_PATTERNS = (_SAVE_VERB_ANY + r"\b(?:jako|as)\s+(" + _FILE_NAME + ")",)


# An instruction that follows the text to type. Verbs that also occur in normal
# text need their object ("send the form"), or must end the clause.
_SUBMIT_TARGET = r"(?:\s+(?:formularz|the\s+form|form|it))?\s*(?:[,.;]|$|(?:oraz|and|i|then|potem)\s)"
_CONNECTOR = r"(?:oraz|and|i|then|potem|następnie|nastepnie)\s+"
_SEPARATOR = rf"(?:\s*[,;]\s*(?:{_CONNECTOR})?|\s+{_CONNECTOR})"
_POLITE = r"(?:(?:please|proszę|prosze)\s+)?"
_NEXT_INSTRUCTION = (
    rf"{_SEPARATOR}(?:(?:then|potem|następnie|nastepnie)\s+)?{_POLITE}"
    r"(?:"
    r"(?:naciśnij|nacisnij|wciśnij|wcisnij|press|hit)\s+(?:enter|return)\b"
    rf"|(?:wyślij|wyslij|prześlij|przeslij|zatwierdź|zatwierdz|submit|send){_SUBMIT_TARGET}"
    r"|(?:zapisz|save|write|export)\s+(?:do\s+pliku|w\s+pliku|to\s+(?:a\s+)?file|jako|as|wyniki|dane|results|data)\b"
    r"|(?:skopiuj|kopiuj|copy)\s+(?:do\s+schowka|to\s+(?:the\s+)?clipboard)\b"
    r")"
)
_TYPE_SUFFIX = re.compile(
    r"\s*[.,;!?]?\s*$|\s+(?:w\s+pole|in\s+(?:the\s+)?field)\b|"
    + _NEXT_INSTRUCTION
    + rf"|(?:{_SEPARATOR}|\s+(?:but|ale)\s+){_POLITE}"
    r"(?:do\s+not|don['’]t|never|nie|bez|without|save|zapisz|write|export|fill|wypełnij|wypelnij)\b",
    re.IGNORECASE,
)

# Keep offsets into the original request. Prefer a matching curly closing
# mark over a straight quote inside the value. Accept the old mixed ending
# only when there is no matching curly mark.
_QUOTED_VALUE = re.compile(
    r'"(?:\\.|[^"\\])*"'
    r"|(?<!\w)'(?:\\.|[^'\\]|(?<=\w)'(?=\w))*'"
    r"|[„“](?:\\.|[^„“”\\]|[„“](?:\\.|[^”\\])*”)*”"
    r"|„(?:\\.|[^“\\])*“"
    r"|‘(?:\\.|[^’\\]|(?<=\w)’(?=\w))*’"
    r"|«(?:\\.|[^»\\])*»"
    r'|[„“][^”"]*"'
)
_ADDRESS = re.compile(
    r"(?<![\w.-])(?:https?://\S+|"
    r"[a-z0-9][a-z0-9-]*(?:\.[a-z0-9][a-z0-9-]*)+(?::\d+)?(?:[/?#]\S*)?)",
    re.IGNORECASE,
)
_TYPE_VERB = re.compile(r"\b(?:wpisz|type|input|napisz)\b", re.IGNORECASE)


@dataclass(frozen=True)
class _BrowserRequest:
    instructions: str
    url: str | None
    filename: str | None


def _mask_literals(text: str, fill: str) -> str:
    return _QUOTED_VALUE.sub(lambda match: fill * len(match[0]), text)


def _quoted_type_text(text: str, start: int = 0) -> str | None:
    literal = _QUOTED_VALUE.match(text, start)
    if not literal:
        return None
    # In a query like '"foo" OR "bar, submit"', the quotes are part of
    # the expression. Only a separate instruction can end the expression.
    rest = _mask_literals(text[literal.end():], "_")
    suffix = _TYPE_SUFFIX.search(rest)
    if suffix and suffix.start() == 0:
        return literal[0][1:-1]
    end = literal.end() + suffix.start() if suffix else len(text)
    return text[start:end].rstrip()


def _clean_type_text(raw: str) -> Optional[str]:
    """Text to type without enclosing quotes and the instructions after it."""
    text = raw.strip()
    quoted = _quoted_type_text(text)
    if quoted is not None:
        return quoted
    text = re.split(_NEXT_INSTRUCTION, text, maxsplit=1, flags=re.IGNORECASE)[0]
    return text.rstrip(",").strip() or None


def _debug(msg: str) -> None:
    """Print debug message to stderr when NLP2CMD_DEBUG=1."""
    if _DEBUG:
        print(f"DEBUG [BrowserAdapter] {msg}", file=sys.stderr, flush=True)


@dataclass
class BrowserSafetyPolicy(SafetyPolicy):
    enabled: bool = True


@dataclass(frozen=True)
class _BrowserIntents:
    """Intents detected in the text of one browser plan."""

    fill_form: bool
    explore_forms: bool
    explore_content: bool
    content_type: str
    type_text: bool
    press_enter: bool
    submit: bool
    extract_article: bool
    extract_companies: bool
    deep_extraction: bool
    save: bool
    csv: bool
    save_filename: Optional[str]


class _PlanDraft:
    """Actions, params, id and explanation of a dom_dql plan under construction."""

    def __init__(self, url: str) -> None:
        self.url = url
        self.actions: list[dict[str, Any]] = [{"action": "goto", "url": url}]
        self.params: dict[str, Any] = {"url": url}
        self.action_id = "dom.goto"
        self.explanation = "browser adapter: goto"

    def start(self, action_id: str, explanation: str, *actions: dict[str, Any]) -> None:
        """Add actions that replace the plan id and explanation."""
        self.actions.extend(actions)
        self.action_id = action_id
        self.explanation = explanation

    def append(self, action: dict[str, Any], id_suffix: str, note: str) -> None:
        """Add an action that extends the plan id and explanation."""
        self.actions.append(action)
        self.action_id = f"{self.action_id}_and_{id_suffix}"
        self.explanation = f"{self.explanation} and {note}"

    def payload(self) -> dict[str, Any]:
        if len(self.actions) == 1:
            return {"dsl": "dom_dql.v1", "action": "goto", "url": self.url, "params": {}}
        return {"dsl": "dom_dql.v1", "actions": self.actions, "url": self.url}


def _is_site_root(url: str) -> bool:
    try:
        return urlparse(url).path in ("", "/")
    except Exception:
        return False


def _default_save_filename(url: str, extension: str) -> str:
    """Default output filename from the URL domain."""
    try:
        domain = urlparse(url).netloc.replace(".", "_")
        return f"{domain}_data{extension}"
    except Exception:
        return f"extracted_data{extension}"


class BrowserAdapter(BaseDSLAdapter):
    """Minimal adapter that turns NL into dom_dql.v1 navigation (Playwright)."""

    DSL_NAME = "browser"
    DSL_VERSION = "1.0"
    
    # Class-level singleton for FormDataLoader to avoid repeated file I/O
    _form_data_loader = None

    INTENTS = {
        "browse": {
            "patterns": [
                "otwórz przeglądark",
                "otworz przegladark",
                "open browser",
                "wejdź na",
                "wejdz na",
                "go to",
                "navigate to",
                "open",
            ],
            "required_entities": [],
            "optional_entities": ["url"],
        }
    }

    @classmethod
    def get_form_data_loader(cls):
        """Get or create the FormDataLoader singleton."""
        if cls._form_data_loader is None:
            cls._form_data_loader = FormDataLoader()
        return cls._form_data_loader
    
    def __init__(
        self,
        config: Optional[AdapterConfig] = None,
        safety_policy: Optional[SafetyPolicy] = None,
    ):
        super().__init__(config, safety_policy or BrowserSafetyPolicy())
        self.last_action_ir: Optional[ActionIR] = None
        self._site_explorer = None
        self._form_data_loader = None
        
    @property
    def site_explorer(self):
        """Lazy load SiteExplorer to avoid browser startup during tests."""
        if self._site_explorer is None:
            self._site_explorer = SiteExplorer(max_depth=2, max_pages=8, headless=True)
        return self._site_explorer
        
    @site_explorer.setter
    def site_explorer(self, value):
        """Allow setting site_explorer for testing."""
        self._site_explorer = value
        
    @property
    def form_data_loader(self):
        """Lazy load FormDataLoader to avoid file I/O during tests."""
        if self._form_data_loader is None:
            self._form_data_loader = FormDataLoader()
        return self._form_data_loader
        
    @form_data_loader.setter
    def form_data_loader(self, value):
        """Allow setting form_data_loader for testing."""
        self._form_data_loader = value

    @classmethod
    def _parse_request(cls, text: str) -> _BrowserRequest:
        """Separate the destination and file argument from action keywords."""
        output = cls._find_save_filename(text)
        filename = output.group(1).strip() if output else None
        instructions = _mask_literals(text, " ")
        if output:
            start, end = output.span(1)
            instructions = instructions[:start] + " " * (end - start) + instructions[end:]

        # An explicit scheme takes precedence over a bare domain. A quoted
        # destination must be a whole address, outside typing and file arguments.
        addresses = [m[0].rstrip(".,);") for m in _ADDRESS.finditer(instructions)]
        if not addresses:
            for literal in _QUOTED_VALUE.finditer(text):
                value = literal[0][1:-1]
                if output and literal.start() <= output.start(1) < literal.end():
                    continue
                if _TYPE_VERB.search(instructions[:literal.start()]):
                    continue
                if _ADDRESS.fullmatch(value):
                    addresses.append(value)
                    break
        url = next((v for v in addresses if "://" in v), None)
        if not url and addresses:
            url = "https://" + addresses[0]
        # An address may separate two instructions without an explicit comma.
        commands = _ADDRESS.sub(lambda m: ",".ljust(len(m[0])), instructions)
        return _BrowserRequest(commands, url, filename)

    @classmethod
    def _extract_url(cls, text: str) -> Optional[str]:
        return cls._parse_request(text or "").url

    def _extract_type_text(self, text: str) -> Optional[str]:
        """Extract text to type from patterns like 'wpisz w pole: nlp2cmd' or 'type: hello'."""
        # A quoted value can include "and press enter" or other separators.
        verb = re.match(r"(?:wpisz|type|input|napisz)\b\s*(?:w\s+pole|tekst|text)?\s*:?\s*", text, re.I)
        if verb:
            quoted = _quoted_type_text(text, verb.end())
            if quoted is not None:
                return quoted

        patterns = self.form_data_loader.get_type_text_patterns()
        # The patterns expect a space after the verb; accept "type: hello" too.
        text = re.sub(r"\b(wpisz|type|input|napisz)\s*:\s*", r"\1 ", text, flags=re.IGNORECASE)

        for pattern in patterns:
            m = re.search(pattern, text, flags=re.IGNORECASE)
            if m:
                return _clean_type_text(m.group(1))
        
        return None
    
    @staticmethod
    def _should_explore_for_content(text: str) -> tuple[bool, str]:
        """Check if we should explore the site for content and what type."""
        content_patterns = {
            "article": [
                "znajdź artykuł", "znajdz artykul", "find article", "szukaj artykułu",
                "przeszukaj artykuły", "znajdź post", "znajdz post", "blog", "news"
            ],
            "product": [
                "znajdź produkt", "znajdz produkt", "find product", "szukaj produktu",
                "przeszukaj ofertę", "katalog", "sklep", "cena", "buy"
            ],
            "docs": [
                "znajdź dokumentację", "znajdz dokumentacje", "find documentation",
                "szukaj pomocy", "przeszukaj manual", "faq", "guide", "tutorial",
                "readme", "wiki", "api docs", "documentation"
            ]
        }
        
        text_lower = text.lower()
        for content_type, patterns in content_patterns.items():
            if any(pattern in text_lower for pattern in patterns):
                return True, content_type
        return False, "unknown"
    
    @staticmethod
    def _should_explore_for_forms(text: str) -> bool:
        """Check if we should explore the site for forms instead of just checking current page."""
        explore_keywords = [
            "znajdź formularz", "znajdz formularz",
            "szukaj formularza", "szukaj kontaktu", "search contact",
            "przeszukaj stronę", "przeszukaj strone", "explore site",
            "odnajdź formularz", "odnajdz formularz",
            "znajdź stronę kontaktu", "znajdz strone kontaktu", "szukaj kontaktu",
            "znajdź kontakt", "znajdz kontakt"
        ]
        words = " ".join(text.lower().split())
        if re.search(r"\b(?:find|locate) (?:(?:a|the) )?(?:contact )?forms?\b", words):
            return True
        return any(kw in words for kw in explore_keywords)
    
    @classmethod
    def _has_form_action(cls, text: str) -> bool:
        """Check if text contains form filling action."""
        form_keywords = cls.get_form_data_loader().get_nlp_keywords("form")
        tl = text.lower()
        return any(kw in tl for kw in form_keywords)
    
    @classmethod
    def _has_extract_article_action(cls, text: str) -> bool:
        """Check if text contains article extraction intent."""
        extract_keywords = cls.get_form_data_loader().get_nlp_keywords("extract_article")
        plural_keywords = cls.get_form_data_loader().get_nlp_keywords("extract_articles_plural")
        tl = text.lower()
        return any(kw in tl for kw in extract_keywords) or any(kw in tl for kw in plural_keywords)
    
    @classmethod
    def _is_plural_article_request(cls, text: str) -> bool:
        """Check if request is for multiple articles (plural form)."""
        plural_keywords = cls.get_form_data_loader().get_nlp_keywords("extract_articles_plural")
        tl = text.lower()
        return any(kw in tl for kw in plural_keywords)
    
    @classmethod
    def _extract_article_topic(cls, text: str) -> Optional[str]:
        """Extract topic/subject from article request (e.g., 'artykuł o polityce' -> 'polityce')."""
        # A quoted subject may contain command words or conjunctions. Match
        # on the masked text and take its value from the original offsets.
        masked = _mask_literals(text, "_")
        for pattern in cls.get_form_data_loader().get_article_topic_patterns():
            match = re.search(pattern, masked, flags=re.IGNORECASE)
            if match:
                start, end = match.span(1)
                following = re.search(_NEXT_INSTRUCTION, masked[start:], re.IGNORECASE)
                if following:
                    end = start + following.start()
                topic = text[start:end].strip().rstrip(",;.!?").strip()
                if _QUOTED_VALUE.fullmatch(topic):
                    topic = topic[1:-1]
                return topic or None
        return None

    @classmethod
    def _has_extract_companies_action(cls, text: str) -> bool:
        """Check if text contains company extraction intent."""
        keywords = cls.get_form_data_loader().get_nlp_keywords("extract_companies")
        tl = text.lower()
        matched = [kw for kw in keywords if kw in tl]
        if matched:
            _debug(f"_has_extract_companies_action: matched keywords {matched}")
        return bool(matched)

    @classmethod
    def _has_save_to_file_action(cls, text: str) -> bool:
        """Check if text contains save-to-file intent."""
        keywords = cls.get_form_data_loader().get_nlp_keywords("save_to_file")
        tl = text.lower()
        matched = [kw for kw in keywords if kw in tl]
        if matched:
            _debug(f"_has_save_to_file_action: matched keywords {matched}")
        return bool(matched)

    @classmethod
    def _extract_save_filename(cls, text: str) -> Optional[str]:
        """Extract the output file from NL ('zapisz do pliku ~/firmy.txt' -> '~/firmy.txt')."""
        m = cls._find_save_filename(text)
        return m.group(1).strip() or None if m else None

    @classmethod
    def _find_save_filename(cls, text: str) -> Optional[re.Match[str]]:
        """Match whose first group is the output file named in the text.

        A quoted or dotted name alone is not enough: it can be text to type.
        """
        schema_patterns = cls.get_form_data_loader().get_save_filename_patterns()
        literals = [m.span() for m in _QUOTED_VALUE.finditer(text)]
        data = literals + [m.span() for m in _ADDRESS.finditer(text)]

        def is_instruction(match: re.Match[str]) -> bool:
            pos = match.start()
            if pos and text[pos - 1] in "/?&=#":
                return False
            return not any(start <= pos < end for start, end in data)

        for start, end in literals:
            name = _QUOTED_FILE.fullmatch(text, start + 1, end - 1)
            if name:
                prefix = _OUTPUT_PREFIX.search(text, 0, start)
                if prefix and is_instruction(prefix):
                    return name
        for pattern in (*_OUTPUT_PATH_PATTERNS, *schema_patterns, *_SAVE_AS_PATTERNS):
            for m in re.finditer(pattern, text, flags=re.IGNORECASE):
                if not is_instruction(m):
                    continue
                _debug(f"_find_save_filename: found '{m.group(1)}'")
                return m
        return None

    @staticmethod
    def _has_deep_website_extraction(text: str) -> bool:
        """Check if text requests deep extraction of company websites."""
        deep_keywords = [
            "strona www", "strony www", "strona firmy", "strony firm",
            "witryna", "witryny", "website firmy", "websites firm",
            "adres www", "adresy www", "adres strony", "adresy stron",
            "www firmy", "www firm", "strona internetowa", "strony internetowe",
            "company website", "company websites", "firm website", "business website",
            "wejdź na profil", "wejdz na profil", "wejdź w profil", "wejdz w profil",
            "otwórz profil", "otworz profil",
            "pobierz strony www", "pobierz www", "extract websites", "pobierz adresy"
        ]
        tl = text.lower()
        matched = [kw for kw in deep_keywords if kw in tl]
        if matched:
            _debug(f"_has_deep_website_extraction: matched {matched}")
        return bool(matched)

    @staticmethod
    def _has_csv_format(text: str) -> bool:
        """Check if text requests CSV format."""
        csv_indicators = [".csv", "csv", "format csv", "do csv", "w csv"]
        tl = text.lower()
        return any(ind in tl for ind in csv_indicators)

    @staticmethod
    def _wants_clipboard(text: str) -> bool:
        tl = (text or "").lower()
        return any(
            k in tl
            for k in [
                "schowek",
                "clipboard",
                "skopiuj",
                "kopiuj",
                "do schowka",
                "to clipboard",
                "copy to clipboard",
            ]
        )

    @staticmethod
    def _wants_print_terminal(text: str) -> bool:
        tl = (text or "").lower()
        return any(
            k in tl
            for k in [
                "wypisz",
                "wydrukuj",
                "print",
                "pokaż",
                "pokaz",
                "w terminalu",
                "na terminal",
                "to terminal",
                "print to terminal",
                "stdout",
            ]
        )

    def generate(self, plan: dict[str, Any]) -> str:
        text = str(plan.get("text") or plan.get("query") or "")
        _debug(f"generate() text='{text[:120]}...'")

        request = self._parse_request(text)
        url = self._plan_url(plan, request.url)
        if not url:
            _debug("generate(): no URL found, aborting")
            self.last_action_ir = None
            return "# Could not generate command"
        _debug(f"generate(): URL={url}")

        intents = self._detect_intents(request)
        _debug(f"generate(): intents: {intents}")

        draft = _PlanDraft(url)
        self._add_exploration(draft, intents)
        self._add_company_extraction(draft, intents)
        verb = _TYPE_VERB.search(request.instructions)
        typed = self._extract_type_text(text[verb.start():]) if verb and intents.type_text else None
        self._add_interaction(draft, intents, typed)
        if intents.extract_article:
            self._add_article_extraction(draft, text, request.instructions)
        if intents.save:
            self._add_save(draft, intents, request.instructions)
        _debug(f"generate(): final actions={[a.get('action') for a in draft.actions]}, action_id={draft.action_id}")

        self.last_action_ir = ActionIR(
            action_id=draft.action_id,
            dsl=json.dumps(draft.payload(), ensure_ascii=False),
            dsl_kind="dom",  # type: ignore[arg-type]
            params=draft.params,
            output_format="raw",  # type: ignore[arg-type]
            confidence=float(plan.get("confidence") or 0.8),
            explanation=draft.explanation,
            metadata=draft.params,
        )

        return self.last_action_ir.dsl

    @staticmethod
    def _plan_url(plan: dict[str, Any], extracted: str | None) -> str | None:
        """URL from the plan entities, or else from the text."""
        entities = plan.get("entities")
        if isinstance(entities, dict):
            candidate = entities.get("url") or entities.get("target")
            if isinstance(candidate, str) and candidate.strip():
                return candidate.strip()
        return extracted

    @classmethod
    def _interaction_groups(cls, text: str) -> set[str]:
        loader = cls.get_form_data_loader()
        groups = ("fill_form_phrases", "typing", "press_enter", "submit")
        # Require a positive command at a clause boundary.
        words = " ".join(text.lower().split())
        words = re.sub(r"\b(?:not|don['’]t|never|without|nie|bez)\b[^,;.!?]*", " ", words)
        prefix = rf"(?:^|[,;]\s*|\b{_CONNECTOR}){_POLITE}"
        commands = set()
        for group in groups:
            keywords = loader.get_nlp_keywords(group)
            if group == "fill_form_phrases":
                # In "znajdź formularz i wypełnij" only the final verb permits filling.
                keywords = [k.rsplit(" i ", 1)[-1] for k in keywords]
                keywords = [k for k in keywords if not cls._should_explore_for_forms(k)]
            choices = "|".join(re.escape(verb.lower()) for verb in keywords if verb.strip())
            suffix = r"\b" + _SUBMIT_TARGET if group == "submit" else r"\b"
            if choices and re.search(rf"{prefix}(?:{choices}){suffix}", words):
                commands.add(group)
        return commands

    def _detect_intents(self, request: _BrowserRequest) -> _BrowserIntents:
        text = request.instructions
        save_filename = request.filename
        csv = save_filename.lower().endswith(".csv") if save_filename else self._has_csv_format(text)
        explore_content, content_type = self._should_explore_for_content(text)
        has_save_keyword = self._has_save_to_file_action(text)
        commands = self._interaction_groups(text)
        return _BrowserIntents(
            fill_form="fill_form_phrases" in commands,
            explore_forms=self._should_explore_for_forms(text),
            explore_content=explore_content,
            content_type=content_type,
            type_text="typing" in commands,
            press_enter="press_enter" in commands,
            submit="submit" in commands,
            extract_article=self._has_extract_article_action(text),
            extract_companies=self._has_extract_companies_action(text),
            deep_extraction=self._has_deep_website_extraction(text),
            # Trigger save if keyword found OR filename explicitly mentioned
            save=has_save_keyword or bool(save_filename),
            csv=csv,
            save_filename=save_filename,
        )

    @staticmethod
    def _add_exploration(draft: _PlanDraft, intents: _BrowserIntents) -> None:
        """Add form filling and form/content exploration."""
        url = draft.url
        explore_form = {"action": "explore_for_form", "intent": "contact"}
        if intents.fill_form and (intents.explore_forms or _is_site_root(url)):
            draft.start("dom.explore_and_fill_form", f"browser adapter: explore {url} for contact form and fill",
                        explore_form, {"action": "fill_form"})
        elif intents.fill_form:
            draft.start("dom.goto_and_fill_form", f"browser adapter: goto {url} and fill form", {"action": "fill_form"})
        elif intents.explore_forms:
            draft.start("dom.explore_for_form", f"browser adapter: explore {url} for contact form", explore_form)

        # Check for content exploration (but don't duplicate with form exploration)
        if intents.explore_content and not intents.fill_form and not intents.extract_companies:
            kind = intents.content_type
            draft.start(f"dom.explore_for_{kind}", f"browser adapter: explore {url} for {kind}",
                        {"action": "explore_for_content", "content_type": kind})

    @staticmethod
    def _add_company_extraction(draft: _PlanDraft, intents: _BrowserIntents) -> None:
        """Add company extraction, deep (via profiles) or shallow."""
        if intents.deep_extraction:
            draft.params["deep_extraction"] = True
            draft.append({"action": "extract_company_websites_deep", "max_companies": 20},
                         "extract_company_websites_deep", "extract company websites from profiles")
        elif intents.extract_companies:
            draft.params["extract_companies"] = True
            draft.append({"action": "extract_companies"}, "extract_companies", "extract companies")

    @staticmethod
    def _add_interaction(draft: _PlanDraft, intents: _BrowserIntents, type_text: Optional[str]) -> None:
        """Add typing, pressing Enter and submitting."""
        if type_text and intents.type_text:
            draft.params["type_text"] = type_text
            if draft.action_id == "dom.goto":
                draft.explanation = f"browser adapter: goto {draft.url}"
            draft.append({"action": "type", "selector": "__auto__", "text": type_text}, "type", f"type '{type_text}'")
        if intents.press_enter:
            draft.params["press_key"] = "Enter"
            draft.append({"action": "press", "key": "Enter"}, "press_enter", "press Enter")
        if intents.submit:
            draft.params["submit"] = True
            draft.append({"action": "submit"}, "submit", "submit")

    def _add_article_extraction(self, draft: _PlanDraft, text: str, instructions: str) -> None:
        is_plural = self._is_plural_article_request(instructions)
        topic = self._extract_article_topic(text)

        action: dict[str, Any] = {"action": "extract_article"}
        if is_plural:
            action["mode"] = "list"
            draft.params["extract_mode"] = "list"
        if topic:
            action["topic"] = topic
            draft.params["article_topic"] = topic
        draft.params["extract_article"] = True

        if is_plural:
            draft.append(action, "list_articles", "list articles")
        else:
            draft.append(action, "extract_article", "extract article")
        if topic:
            draft.explanation = f"{draft.explanation} about '{topic}'"

    def _add_save(self, draft: _PlanDraft, intents: _BrowserIntents, text: str) -> None:
        """Add saving to a CSV or text file."""
        default_ext = ".csv" if intents.csv else ".txt"
        filename = intents.save_filename or _default_save_filename(draft.url, default_ext)
        action: dict[str, Any] = {
            "action": "save_to_csv" if intents.csv else "save_to_file",
            "filename": filename,
        }
        draft.params["save_filename"] = filename
        if self._wants_clipboard(text):
            action["also_copy"] = True
        if self._wants_print_terminal(text):
            action["also_print"] = True
        draft.append(action, "save", f"save to '{filename}'")

    # Supported parameterless actions (no selector/key/text needed)
    _PARAMETERLESS_ACTIONS = {
        "goto", "navigate",
        "fill_form", "submit", "extract_article",
        "explore_for_form", "explore_for_content",
        "extract_companies", "save_to_file",
        "extract_company_websites_deep", "save_to_csv",
    }

    def validate_syntax(self, command: str) -> dict[str, Any]:
        try:
            payload = json.loads(command)
        except Exception as e:
            return {"valid": False, "errors": [f"Invalid JSON: {e}"]}

        if not isinstance(payload, dict) or payload.get("dsl") != "dom_dql.v1":
            return {"valid": False, "errors": ["Not dom_dql.v1"]}

        if not isinstance(payload.get("url"), str) or not payload.get("url"):
            return {"valid": False, "errors": ["Missing url"]}

        actions = payload.get("actions")
        if isinstance(actions, list):
            errors: list[str] = []
            if not actions:
                errors.append("Empty actions")
            for i, a in enumerate(actions):
                if not isinstance(a, dict):
                    errors.append(f"Action {i}: not an object")
                    continue
                act = str(a.get("action") or "")
                if act in self._PARAMETERLESS_ACTIONS:
                    continue
                if act in {"type", "click", "press", "select"}:
                    if act in {"type", "click", "select"} and not str(a.get("selector") or ""):
                        errors.append(f"Action {i}: missing selector")
                    if act == "type" and not str(a.get("text") or ""):
                        errors.append(f"Action {i}: missing text")
                    if act == "press" and not str(a.get("key") or ""):
                        errors.append(f"Action {i}: missing key")
                    continue
                errors.append(f"Action {i}: unsupported action: {act}")

            if errors:
                return {"valid": False, "errors": errors}

            return {"valid": True, "errors": []}

        if str(payload.get("action") or "") not in {"goto", "navigate"}:
            return {"valid": False, "errors": ["Unsupported action"]}

        return {"valid": True, "errors": []}
