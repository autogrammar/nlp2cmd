"""
Iteration 3: Template-Based Generation.

Generate DSL commands from templates using detected intent and entities.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional
import getpass
import json
import os
import re

from nlp2cmd.utils.data_files import find_data_files
from nlp2cmd.generation.templates import (
    SQL_TEMPLATES,
    SHELL_TEMPLATES,
    DOCKER_TEMPLATES,
    KUBERNETES_TEMPLATES,
    BROWSER_TEMPLATES,
    GIT_TEMPLATES,
    DEVOPS_TEMPLATES,
    API_TEMPLATES,
    FFMPEG_TEMPLATES,
    MEDIA_TEMPLATES,
    DATA_TEMPLATES,
    REMOTE_TEMPLATES,
    IOT_TEMPLATES,
    PACKAGE_MGMT_TEMPLATES,
    RAG_TEMPLATES,
    PRESENTATION_TEMPLATES,
)


# Placeholders that may stay empty; a command without any other value is incomplete
_OPTIONAL_PLACEHOLDERS = frozenset({
    'flags', 'type_flag', 'name_flag', 'size_flag', 'time_flag', 'exec_flag',
})
_OPTIONAL_BY_DOMAIN = {
    'sql': frozenset({'where', 'order', 'limit'}),
    'docker': frozenset({'ports', 'command'}),
    'kubernetes': frozenset({'namespace', 'selector', 'output', 'follow', 'container'}),
}
_EDITORS = frozenset({'emacs', 'nano', 'vim'})
# Words that can follow "pod" or "deployment" without being its name
_NOT_A_RESOURCE_NAME = frozenset({
    'and', 'do', 'from', 'i', 'in', 'logs', 'named', 'na', 'o', 'on', 'oraz', 'to', 'w', 'with', 'z', 'ze',
})
# Templates that use the namespace as a value, not as an option
_KUBERNETES_BARE_NAMESPACE = frozenset({'config_set_context', 'cp', 'cp_to_pod'})
# "kubectl get pods" lists every pod; the other actions need a name
_KUBERNETES_WITHOUT_NAME = frozenset({'get', 'describe'})


@dataclass
class TemplateResult:
    """Result of template generation."""
    
    command: str
    template_used: str
    entities_used: dict[str, Any]
    missing_entities: list[str]
    success: bool
    confidence: Optional[float] = None  # Backward compatibility
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class TemplateGenerator:
    """
    Generate DSL commands from templates.
    
    Uses predefined templates filled with extracted entities.
    Falls back to sensible defaults when entities are missing.
    
    Example:
        generator = TemplateGenerator()
        result = generator.generate(
            domain='sql',
            intent='select',
            entities={'table': 'users', 'columns': ['id', 'name']}
        )
        # result.command == "SELECT id, name FROM users;"
    """
    
    def __init__(
        self,
        custom_templates: Optional[dict[str, dict[str, str]]] = None,
    ):
        """
        Initialize template generator.
        
        Args:
            custom_templates: Additional templates per domain
        """
        self.templates: dict[str, dict[str, str]] = {
            'sql': SQL_TEMPLATES.copy(),
            'shell': SHELL_TEMPLATES.copy(),
            'docker': DOCKER_TEMPLATES.copy(),
            'kubernetes': KUBERNETES_TEMPLATES.copy(),
            'browser': BROWSER_TEMPLATES.copy(),
            'git': GIT_TEMPLATES.copy(),
            'devops': DEVOPS_TEMPLATES.copy(),
            'api': API_TEMPLATES.copy(),
            'ffmpeg': FFMPEG_TEMPLATES.copy(),
            'media': MEDIA_TEMPLATES.copy(),
            'data': DATA_TEMPLATES.copy(),
            'remote': REMOTE_TEMPLATES.copy(),
            'iot': IOT_TEMPLATES.copy(),
            'package_mgmt': PACKAGE_MGMT_TEMPLATES.copy(),
            'rag': RAG_TEMPLATES.copy(),
            'presentation': PRESENTATION_TEMPLATES.copy(),
        }

        self.defaults: dict[str, Any] = {}
        self._defaults_loaded = False
        self._templates_loaded = False
        self._load_defaults_from_json()
        self._load_templates_from_json()

        # Apply custom templates
        if custom_templates:
            for domain, domain_templates in custom_templates.items():
                if domain not in self.templates:
                    self.templates[domain] = {}
                self.templates[domain].update(domain_templates)

    def _load_defaults_from_json(self) -> None:
        for p in find_data_files(
            explicit_path=os.environ.get("NLP2CMD_DEFAULTS_FILE"),
            default_filename="defaults.json",
        ):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    payload = json.load(f)
                if not isinstance(payload, dict):
                    continue
                self._defaults_loaded = True
                self.defaults.update(payload)
            except Exception:
                continue

    def _load_templates_from_json(self) -> None:
        for p in find_data_files(
            explicit_path=os.environ.get("NLP2CMD_TEMPLATES_FILE"),
            default_filename="templates.json",
        ):
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    payload = json.load(f)
                if not isinstance(payload, dict):
                    continue

                self._templates_loaded = True

                # Expected format: {"shell": {"intent": "template"}, "docker": {...}, ...}
                for domain, templates in payload.items():
                    if not isinstance(templates, dict):
                        continue
                    if domain not in self.templates:
                        self.templates[domain] = {}
                    bucket = self.templates[domain]
                    for intent, template in templates.items():
                        if isinstance(intent, str) and intent and isinstance(template, str) and template:
                            bucket[intent] = template
            except Exception:
                continue

    def _get_default(self, key: str, fallback: Any) -> Any:
        if key in self.defaults:
            v = self.defaults.get(key)
            return v if v is not None and v != "" else fallback
        return fallback
    
    def generate(
        self,
        domain: str,
        intent: str,
        entities: dict[str, Any],
        context: Optional[dict[str, Any]] = None,
    ) -> TemplateResult:
        """
        Generate DSL command from template.
        
        Args:
            domain: Target domain (sql, shell, docker, etc.)
            intent: Specific intent within domain
            entities: Extracted entities to fill template
            context: Additional context for generation
            
        Returns:
            TemplateResult with generated command and metadata
        """
        # Normalize domain
        effective_domain = domain.lower()
        if effective_domain == 'bash':
            effective_domain = 'shell'

        # Get template
        domain_templates = self.templates.get(effective_domain, {})
        template = domain_templates.get(intent)
        
        # Special case: for shell domain with list intent, always check for alternatives
        if effective_domain == 'shell' and intent == 'list' and not template:
            template = self._find_alternative_template(effective_domain, intent, entities, context)
        
        if not template:
            return TemplateResult(
                command="",
                template_used="",
                entities_used={},
                missing_entities=[],
                success=False,
                confidence=0.0,
            )
        
        # Prepare entities based on domain
        prepared_entities = self._prepare_entities(effective_domain, intent, entities, context or {})

        # Allow entity preparation to override the template (e.g. file_operation routing)
        override_intent = prepared_entities.pop('_override_template', None)
        if override_intent:
            override_tpl = domain_templates.get(override_intent)
            if override_tpl:
                template = override_tpl

        # Fill template
        for name in self._find_missing(template, prepared_entities):
            if self._is_optional(effective_domain, intent, name):
                prepared_entities[name] = ''
        filled_template = self._fill_template(template, prepared_entities)
        
        # Clean command
        command = self._clean_command(filled_template)
        
        # Find missing entities
        missing = self._find_missing(template, prepared_entities)
        required = [name for name in missing if not self._is_optional(effective_domain, intent, name)]
        complete = bool(command.strip()) and not required
        
        return TemplateResult(
            command=command if complete else "",
            template_used=template,
            entities_used=prepared_entities,
            missing_entities=missing,
            success=complete,
            confidence=1.0 if complete else 0.0,
            errors=[f"Missing for {intent}: {', '.join(dict.fromkeys(required))}"] if required else [],
        )
    
    @staticmethod
    def _is_optional(domain: str, intent: str, name: str) -> bool:
        """Check if a command is complete without a value for this placeholder."""
        if domain == 'kubernetes' and name == 'name':
            return intent in _KUBERNETES_WITHOUT_NAME
        if intent in _EDITORS and name == 'file':
            return True
        if (domain, intent, name) == ('sql', 'delete', 'where'):
            return False  # without a condition it deletes every record
        return name in _OPTIONAL_PLACEHOLDERS | _OPTIONAL_BY_DOMAIN.get(domain, frozenset())
    
    def _find_alternative_template(
        self,
        domain: str,
        intent: str,
        entities: dict[str, Any],
        context: dict[str, Any],
    ) -> Optional[str]:
        """Find alternative template based on entities and context."""
        if domain == 'shell' and intent == 'list':
            # Check if we're looking for directories vs files
            text_lower = str(entities.get('text') or '').lower()
            if any(word in text_lower for word in ['folder', 'directory', 'dir', 'katalog', 'folderze']):
                return self.templates[domain].get('list_dirs')
            elif any(word in text_lower for word in ['process', 'proces']):
                return self.templates[domain].get('process_list')
        
        # Check intent aliases
        intent_aliases = self._get_intent_aliases()
        if intent_aliases:
            domain_aliases = intent_aliases.get(domain, {})
            return domain_aliases.get(intent)
        
        return None
    
    def _get_intent_aliases(self) -> Optional[dict[str, dict[str, str]]]:
        """Get intent aliases from defaults."""
        return self.defaults.get('intent_aliases')
    
    def _prepare_entities(
        self,
        domain: str,
        intent: str,
        entities: dict[str, Any],
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """Prepare entities for template filling."""
        result = entities.copy()
        
        # Apply domain-specific preparation
        if domain == 'sql':
            result = self._prepare_sql_entities(intent, result)
        elif domain == 'shell':
            result = self._prepare_shell_entities(intent, result, context)
        elif domain == 'docker':
            result = self._prepare_docker_entities(intent, result)
        elif domain == 'kubernetes':
            result = self._prepare_kubernetes_entities(intent, result)
        elif domain == 'git':
            result = self._prepare_git_entities(intent, result)
        
        return result
    
    def _prepare_sql_entities(self, intent: str, entities: dict[str, Any]) -> dict[str, Any]:
        """Prepare SQL entities."""
        result = entities.copy()
        result['columns'] = self._normalize_sql_columns(result.get('columns'))
        self._apply_sql_entity_aliases(result)
        where_clause = self._build_sql_where(result)
        order_clause = self._build_sql_order(result)
        limit_clause = self._build_sql_limit(result)

        if intent == 'select' and 'aggregation' in result:
            self._apply_sql_select_aggregation(result)

        result['where'] = where_clause
        if intent == 'delete' and not where_clause:
            del result['where']
        result['order'] = order_clause
        result['limit'] = limit_clause
        return result

    def _normalize_sql_columns(self, columns: Any) -> str:
        if isinstance(columns, list):
            return ', '.join(columns)
        if isinstance(columns, str):
            return columns
        return '*'

    def _apply_sql_entity_aliases(self, result: dict[str, Any]) -> None:
        if 'filters' in result and 'where' not in result:
            result['where'] = result.pop('filters')
        if 'ordering' in result and 'order' not in result:
            result['order'] = result.pop('ordering')

    def _build_sql_where(self, result: dict[str, Any]) -> str:
        if 'where' not in result:
            return ''
        where = result['where']
        if isinstance(where, list):
            conditions = [
                self._format_sql_filter(item)
                for item in where
                if isinstance(item, dict)
            ]
            return f" WHERE {' AND '.join(conditions)}" if conditions else ''
        if isinstance(where, dict):
            conditions = [
                self._format_sql_assignment(field, value)
                for field, value in where.items()
            ]
            return f" WHERE {' AND '.join(conditions)}" if conditions else ''
        if isinstance(where, str) and where.strip():
            return f" WHERE {where}"
        return ''

    def _format_sql_filter(self, item: dict[str, Any]) -> str:
        field = item.get('field', '')
        op = item.get('operator', '=')
        val = item.get('value', '')
        if isinstance(val, str):
            return f"{field} {op} '{val}'"
        return f"{field} {op} {val}"

    def _format_sql_assignment(self, field: Any, value: Any) -> str:
        if isinstance(value, str):
            return f"{field} = '{value}'"
        return f"{field} = {value}"

    def _build_sql_order(self, result: dict[str, Any]) -> str:
        if 'order' not in result:
            return ''
        order = result['order']
        if isinstance(order, list):
            items = [self._format_sql_order_item(item) for item in order]
            return f" ORDER BY {', '.join(items)}" if items else ''
        if isinstance(order, dict):
            column = order.get('column', 'id')
            direction = order.get('direction', 'ASC').upper()
            return f" ORDER BY {column} {direction}"
        if isinstance(order, str) and order.strip():
            return f" ORDER BY {order}"
        return ''

    def _format_sql_order_item(self, item: Any) -> str:
        if isinstance(item, dict):
            direction = item.get('direction', 'ASC').upper()
            return f"{item.get('field', 'id')} {direction}"
        return str(item)

    def _build_sql_limit(self, result: dict[str, Any]) -> str:
        if 'limit' not in result:
            return ''
        limit = result['limit']
        if isinstance(limit, (int, str)) and str(limit).isdigit():
            return f" LIMIT {limit}"
        return ''

    def _apply_sql_select_aggregation(self, result: dict[str, Any]) -> None:
        agg_map = {
            'count': 'COUNT', 'policz': 'COUNT',
            'sum': 'SUM', 'zsumuj': 'SUM',
            'avg': 'AVG', 'średnia': 'AVG',
            'min': 'MIN', 'max': 'MAX',
        }
        agg_fn = agg_map.get(str(result['aggregation']).lower(), 'COUNT')
        cols = result.get('columns', '*')
        if isinstance(cols, list):
            cols = ', '.join(cols)
        result['columns'] = f"{agg_fn}({cols})"

    def _prepare_shell_entities(self, intent: str, entities: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
        """Prepare shell entities."""
        result = entities.copy()
        
        # Apply path defaults
        self._apply_shell_path_defaults(intent, entities, result)
        
        # Apply pattern defaults
        self._apply_shell_pattern_defaults(entities, result)
        
        # Apply find flags for find commands
        if intent.startswith('find') or intent == 'file_search':
            self._apply_shell_find_flags(intent, entities, result)
        
        # Apply common defaults
        self._apply_shell_common_defaults(entities, result)
        
        # Apply text processing defaults
        self._apply_shell_text_processing_defaults(intent, entities, result)
        
        # Apply intent-specific defaults
        if intent == 'file_search':
            self._shell_intent_file_search(entities, result)
        elif intent == 'file_content':
            self._shell_intent_file_content(entities, result)
        elif intent == 'file_operation':
            self._shell_intent_file_operation(entities, result)
        
        # Apply category-specific defaults (including network)
        self._apply_shell_intent_specific_defaults(intent, entities, result)

        return result
    
    def _get_user_home_dir(self, username: str) -> str:
        if os.name != "posix":
            return f"~{username}"
        
        try:
            import pwd
            pw = pwd.getpwnam(username)
            return pw.pw_dir
        except Exception:
            return f"/home/{username}"

    _GENERIC_USER_ALIASES = frozenset({
        'usera', 'user', 'użytkownika', 'uzytkownika', 'current', 'me', 'mnie',
    })

    def _apply_shell_path_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        if 'user' in entities and entities['user'] == 'current':
            result['path'] = '~'
        elif 'username' in entities:
            username = entities['username']
            if username.lower() in self._GENERIC_USER_ALIASES:
                result['path'] = '~'
            else:
                result['path'] = self._get_user_home_dir(username)
        elif 'path' not in result:
            # Default to current directory for most operations
            if intent in ['list', 'list_dirs', 'find', 'file_search']:
                result.setdefault('path', '.')
            else:
                result.setdefault('path', '.')

    def _apply_shell_pattern_defaults(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        pattern = entities.get('pattern', entities.get('file_pattern'))
        if pattern:
            if not pattern.startswith('*'):
                result['name_flag_count'] = f"-name '*{pattern}*'"
            else:
                result['name_flag_count'] = f"-name '{pattern}'"
        else:
            result['name_flag_count'] = ''

    def _apply_shell_find_flags(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        target = self._infer_shell_find_target(intent, entities)
        result['type_flag'] = self._build_shell_find_type_flag(target)
        result['name_flag'] = self._build_shell_find_name_flag(result.get('pattern', '*'))
        result['exec_flag'] = self._build_shell_find_exec_flag(intent, entities)
        result['size_flag'] = self._build_shell_find_size_flag(entities)
        result['time_flag'] = self._build_shell_find_time_flag(entities)

    def _infer_shell_find_target(self, intent: str, entities: dict[str, Any]) -> str:
        target = entities.get('target')
        if not target and intent == 'find':
            text_lower = str(entities.get('text') or '').lower()
            if any(word in text_lower for word in ['file', 'plik', 'files']):
                return 'files'
            elif any(word in text_lower for word in ['directory', 'dir', 'folder', 'katalog']):
                return 'directories'
        return str(target or '')

    def _build_shell_find_type_flag(self, target: str) -> str:
        if target == 'files':
            return '-type f'
        if target == 'directories':
            return '-type d'
        return ''

    def _build_shell_find_name_flag(self, pattern: str) -> str:
        return f"-name '{pattern}'" if pattern and pattern != '*' else ''

    def _build_shell_find_exec_flag(self, intent: str, entities: dict[str, Any]) -> str:
        if intent != 'find':
            return ''
        text_lower = str(entities.get('text') or '').lower()
        if any(word in text_lower for word in ['list', 'show', 'display', 'pokaż']):
            return '-ls'
        return ''

    def _build_shell_find_size_flag(self, entities: dict[str, Any]) -> str:
        size = entities.get('size')
        size_parsed = entities.get('size_parsed')
        text = str(entities.get('text', ''))
        size_operator = str(entities.get('size_operator') or entities.get('operator') or '>')

        def _find_prefix(op: str) -> str:
            if op in ('>', '>=', '+'):
                return '+'
            if op in ('<', '<=', '-'):
                return '-'
            return '+'

        def _unit_letter(unit: str) -> str:
            unit_upper = (unit or 'M').upper()
            if unit_upper in {'KB', 'K'}:
                return 'k'
            if unit_upper in {'MB', 'M'}:
                return 'M'
            if unit_upper in {'GB', 'G'}:
                return 'G'
            if unit_upper in {'TB', 'T'}:
                return 'T'
            if unit_upper in {'B', 'BYTE', 'BYTES'}:
                return 'c'
            return 'M'

        def _format_value(val: Any, unit: str) -> str:
            value = float(val)
            value_int = int(value) if value.is_integer() else int(round(value))
            return f"{value_int}{_unit_letter(unit)}"

        parsed = size_parsed if isinstance(size_parsed, dict) else (
            size if isinstance(size, dict) else None
        )
        if parsed and parsed.get('value') is not None:
            prefix = _find_prefix(size_operator)
            return f"-size {prefix}{_format_value(parsed['value'], parsed.get('unit', 'M'))}"

        if size:
            if isinstance(size, str):
                m = re.match(r'([<>]=?)(\d+(?:\.\d+)?)\s*([KMGT]?B?)', size.upper())
                if m:
                    prefix = _find_prefix(m.group(1))
                    return f"-size {prefix}{_format_value(m.group(2), m.group(3) or 'M')}"
                m = re.match(r'(\d+(?:\.\d+)?)\s*([KMGT]?B?)', size.upper())
                if m:
                    prefix = _find_prefix(size_operator)
                    return f"-size {prefix}{_format_value(m.group(1), m.group(2) or 'M')}"
            if isinstance(size, (int, float)):
                prefix = _find_prefix(size_operator)
                return f"-size {prefix}{_format_value(size, 'M')}"
        elif 'large' in text.lower() or 'big' in text.lower():
            return "-size +100M"
        elif 'small' in text.lower():
            return "-size -1M"
        return ''

    def _build_shell_find_time_flag(self, entities: dict[str, Any]) -> str:
        age = entities.get('age')
        if age and isinstance(age, dict):
            val = age.get('value', 0)
            unit = age.get('unit', 'd')
            # Infer operator from text if not explicit: "last N days" / "ostatnich N dni" → recent → '-'
            if 'operator' in age:
                time_operator = age['operator']
            else:
                text_lower = str(entities.get('text', '')).lower()
                recent_words = ('ostatni', 'ostatnich', 'recent', 'last', 'nowe', 'new', 'młodsze', 'younger')
                time_operator = '-' if any(w in text_lower for w in recent_words) else '+'
            return f"-mtime {time_operator}{val}"
        return ''

    def _apply_shell_common_defaults(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('metric', 'mem')
        result.setdefault('limit', '10')
        result.setdefault('process_name', '')
        result.setdefault('pattern', '*')
        result.setdefault('flags', '')
        result.setdefault('source', '')
        result.setdefault('destination', '')
        result.setdefault('target', '')
        result.setdefault('file', '')

    def _apply_shell_text_processing_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        self._apply_shell_text_tail_defaults(intent, entities, result)
        self._apply_shell_text_cat_defaults(intent, entities, result)
        self._apply_shell_json_defaults(intent, entities, result)
        self._apply_shell_text_wc_defaults(intent, entities, result)

    def _apply_shell_file_default(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        if result.get('file'):
            return
        result['file'] = (
            entities.get('file_path')
            or entities.get('filename')
            or entities.get('target')
            or entities.get('file', '')
        )

    def _apply_shell_text_tail_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        if intent not in {'text_tail', 'text_head', 'text_tail_follow'}:
            return
        result.setdefault('lines', str(entities.get('lines', entities.get('limit', '10'))))
        
        # Extract lines from text if needed
        text = str(entities.get('text', ''))
        import re
        m = re.search(r'(\d+)\s+(?:line|linii|wierszy)', text.lower())
        if m:
            result['lines'] = m.group(1)

    def _apply_shell_text_cat_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        if intent not in {'text_cat', 'text_cat_number'}:
            return
        self._apply_shell_file_default(entities, result)

    def _apply_shell_json_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        if intent not in {'json_jq', 'json_jq_pretty', 'json_jq_keys'}:
            return
        self._apply_shell_file_default(entities, result)
        if not result.get('filter'):
            result['filter'] = '.'

    def _apply_shell_text_wc_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        if intent not in {'text_wc', 'text_wc_lines', 'text_wc_words'}:
            return
        self._apply_shell_file_default(entities, result)
        
        # Determine flags based on intent
        if intent == 'text_wc_lines':
            result['flags'] = '-l'
        elif intent == 'text_wc_words':
            result['flags'] = '-w'
        else:
            # Auto-detect from text
            text_lower = str(entities.get('text', '')).lower()
            if any(x in text_lower for x in ('lines', 'linie', 'wierszy')):
                result['flags'] = '-l'
            elif any(x in text_lower for x in ('słow', 'slow', 'words')):
                result['flags'] = '-w'

    def _shell_intent_file_search(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('extension', entities.get('file_pattern', entities.get('extension', 'py')))
        result.setdefault('path', '.')

    def _shell_intent_file_content(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('file_path', entities.get('target', ''))

    def _prepare_docker_entities(self, intent: str, entities: dict[str, Any]) -> dict[str, Any]:
        """Prepare Docker entities."""
        result = entities.copy()
        
        # Apply Docker-specific defaults
        result.setdefault('flags', '')
        result.setdefault('image', entities.get('container', ''))
        result.setdefault('container', entities.get('name', ''))
        result.setdefault('command', '')
        result.setdefault('volume', '')
        result.setdefault('mount', '')
        result.setdefault('host_port', '8080')
        result.setdefault('container_port', '80')
        result.setdefault('registry', 'docker.io')
        result.setdefault('network', '')
        result.setdefault('service', '')
        
        # Map port to ports for template compatibility
        if 'port' in result and 'ports' not in result:
            port = result['port']
            if isinstance(port, dict):
                host = port.get('host', port.get('host_port', ''))
                container = port.get('container', port.get('container_port', ''))
                result['ports'] = f"-p {host}:{container}" if host and container else ''
            else:
                result['ports'] = str(port) if port else ''
        result.setdefault('ports', '')
        
        # Map tail_lines to flags for logs command
        if intent == 'logs' and 'tail_lines' in result:
            tail_lines = result['tail_lines']
            if tail_lines and str(tail_lines).isdigit():
                result['flags'] = f"--tail {tail_lines}"
        
        return result
    
    def _prepare_kubernetes_entities(self, intent: str, entities: dict[str, Any]) -> dict[str, Any]:
        """Prepare Kubernetes entities."""
        result = entities.copy()
        
        # Apply Kubernetes-specific defaults
        result.setdefault('namespace', '')
        result.setdefault('selector', '')
        result.setdefault('output', '')
        result.setdefault('flags', '')
        result.setdefault('file', '')
        result.setdefault('context', '')
        result.setdefault('cluster', '')
        result.setdefault('user', '')
        result.setdefault('resource', 'pods')
        result.setdefault('name', '')
        result.setdefault('min', '1')
        result.setdefault('max', '3')
        result.setdefault('condition', 'available')
        result.setdefault('timeout', '300s')
        result.setdefault('local_port', '8080')
        result.setdefault('remote_port', '80')
        result.setdefault('container', '')
        result.setdefault('labels', '')
        result.setdefault('annotations', '')
        result.setdefault('port', '80')
        result.setdefault('target_port', '80')
        result.setdefault('env_vars', '')
        result.setdefault('directory', '')
        result.setdefault('patch', '')
        result.setdefault('sort_by', '.metadata.creationTimestamp')
        result.setdefault('csr', '')
        result.setdefault('taint', '')
        result.setdefault('node', '')
        result.setdefault('pod', '')
        result.setdefault('source', '')
        result.setdefault('destination', '')
        result.setdefault('verb', 'get')
        result.setdefault('command', '')
        
        # Map resource_type to resource for template compatibility (before setdefault)
        if 'resource_type' in result:
            result['resource'] = result['resource_type']

        # Map replica_count to replicas for template compatibility
        if 'replica_count' in result:
            result['replicas'] = result['replica_count']

        # "pokaż pod status" does not name a pod, so a plain list stays a list
        name = str(result.get('resource_name') or '')
        if intent != 'get' and not result['name'] and name.lower() not in _NOT_A_RESOURCE_NAME:
            result['name'] = name

        namespace = str(result['namespace'])
        if namespace and not namespace.startswith('-') and intent not in _KUBERNETES_BARE_NAMESPACE:
            result['namespace'] = f'-n {namespace}'

        # Map name to pod for logs template (override empty default)
        if intent == 'logs' and result.get('name'):
            result['pod'] = result['name']

        # Map tail_lines to tail for logs template
        if intent == 'logs':
            if 'tail_lines' in result:
                result['tail'] = str(result['tail_lines'])
            result.setdefault('tail', '100')
            result.setdefault('follow', '')

        # Handle create intent with resource_type/name/image (imperative create)
        if intent == 'create' and 'resource_type' in result and 'name' in result:
            rtype = result.get('resource', result.get('resource_type', 'deployment'))
            name = result.get('name', '')
            image = result.get('image', '')
            if image:
                result['file'] = f"deployment {name} --image={image}"
            else:
                result['file'] = f"{rtype} {name}"

        return result
    
    def _prepare_git_entities(self, intent: str, entities: dict[str, Any]) -> dict[str, Any]:
        """Prepare Git entities."""
        result = entities.copy()
        
        # Apply Git-specific defaults
        result.setdefault('files', '.')
        result.setdefault('message', '')
        result.setdefault('remote', 'origin')
        result.setdefault('branch', 'main')
        result.setdefault('commit', 'HEAD')
        result.setdefault('url', '')
        result.setdefault('directory', '')
        result.setdefault('depth', '1')
        result.setdefault('name', '')
        result.setdefault('file', '')
        result.setdefault('pattern', '')
        result.setdefault('commit1', 'HEAD')
        result.setdefault('commit2', 'HEAD~1')
        result.setdefault('key', '')
        result.setdefault('value', '')
        result.setdefault('path', '')
        result.setdefault('old', '')
        result.setdefault('new', '')
        result.setdefault('flags', '')
        result.setdefault('scope', '--local')
        result.setdefault('env_file', '.env')
        result.setdefault('pod', '')
        result.setdefault('source', '')
        result.setdefault('target', '')
        result.setdefault('condition', 'ready')
        result.setdefault('command', '')
        
        return result
    
    def _fill_template(self, template: str, entities: dict[str, Any]) -> str:
        """Fill template with entities."""
        result = template
        
        for key, value in entities.items():
            placeholder = f"{{{key}}}"
            if placeholder in result:
                result = result.replace(placeholder, str(value) if value else '')
        
        return result
    
    def _clean_command(self, command: str) -> str:
        """Clean up generated command."""
        # Remove multiple spaces
        import re
        command = re.sub(r'\s+', ' ', command)
        
        # Remove trailing/leading spaces
        command = command.strip()
        
        # Remove empty flags (only remove standalone flags, not flags with values)
        # This regex removes flags like "-flag " but keeps "-flag value"
        command = re.sub(r'\s+-[a-zA-Z]+\s+$', ' ', command)
        command = re.sub(r'\s+-[a-zA-Z]+\s+(?=-[a-zA-Z])', ' ', command)
        
        # Clean up again
        command = re.sub(r'\s+', ' ', command)
        
        return command.strip()
    
    def _find_missing(self, template: str, entities: dict[str, Any]) -> list[str]:
        """Find missing entities in template."""
        import re
        placeholders = re.findall(r'\{(\w+)\}', template)
        return [p for p in placeholders if p not in entities or not entities[p]]
    
    def add_template(self, domain: str, intent: str, template: str) -> None:
        """
        Add custom template.
        
        Args:
            domain: Domain name
            intent: Intent name
            template: Template string with {placeholders}
        """
        if domain not in self.templates:
            self.templates[domain] = {}
        self.templates[domain][intent] = template
    
    def get_template(self, domain: str, intent: str) -> Optional[str]:
        """Get template for domain/intent."""
        return self.templates.get(domain, {}).get(intent)
    
    def list_templates(self, domain: Optional[str] = None):
        """List available templates.

        Backwards compatible behavior:
        - If domain is provided: returns list[str] of intents for that domain
        - If domain is None: returns dict[str, list[str]] for all domains
        """
        if domain is None:
            return {d: list(intents.keys()) for d, intents in self.templates.items()}
        return list(self.templates.get(domain, {}).keys())

    # ── Shell intent-specific default methods ──────────────────────────

    def _shell_intent_file_search(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('extension', entities.get('file_pattern', entities.get('extension', 'py')))
        result.setdefault('path', '.')

    def _shell_intent_file_content(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('file_path', entities.get('target', ''))

    def _shell_intent_file_tail(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('lines', '10')
        result.setdefault('file_path', entities.get('target', ''))

    def _shell_intent_file_size(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('file_path', entities.get('target', ''))

    def _shell_intent_file_rename(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('old_name', entities.get('old_name', ''))
        result.setdefault('new_name', entities.get('new_name', ''))

    def _shell_intent_file_delete_all(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('extension', entities.get('file_pattern', entities.get('extension', 'tmp')))

    def _shell_intent_dir_create(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('directory', entities.get('target', ''))

    def _shell_intent_remove_all(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('extension', entities.get('file_pattern', entities.get('extension', 'tmp')))

    def _shell_intent_file_operation(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        text_lower = str(entities.get('text', '')).lower()
        handlers = (
            (self._shell_file_op_is_all, self._shell_file_op_all),
            (self._shell_file_op_is_directory, self._shell_file_op_directory),
            (self._shell_file_op_is_rename, self._shell_file_op_rename),
            (self._shell_file_op_is_size, self._shell_file_op_size),
            (self._shell_file_op_is_copy, self._shell_file_op_copy),
            (self._shell_file_op_is_move, self._shell_file_op_move),
            (self._shell_file_op_is_delete, self._shell_file_op_delete),
        )
        for predicate, handler in handlers:
            if predicate(text_lower):
                handler(entities, result)
                return
        self._shell_file_op_default(entities, result)

    def _shell_file_op_is_all(self, text_lower: str) -> bool:
        return 'wszystkie' in text_lower or 'all' in text_lower

    def _shell_file_op_is_directory(self, text_lower: str) -> bool:
        return 'katalog' in text_lower or 'directory' in text_lower or 'utwórz' in text_lower

    def _shell_file_op_is_rename(self, text_lower: str) -> bool:
        return 'zmień nazwę' in text_lower or 'rename' in text_lower

    def _shell_file_op_is_size(self, text_lower: str) -> bool:
        return 'rozmiar' in text_lower or 'size' in text_lower

    def _shell_file_op_is_copy(self, text_lower: str) -> bool:
        return 'skopiuj' in text_lower or 'copy' in text_lower

    def _shell_file_op_is_move(self, text_lower: str) -> bool:
        return 'przenieś' in text_lower or 'move' in text_lower

    def _shell_file_op_is_delete(self, text_lower: str) -> bool:
        return 'usuń' in text_lower or 'delete' in text_lower or 'remove' in text_lower

    def _shell_file_op_all(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result['_override_template'] = 'remove_all'
        result.setdefault('extension', entities.get('file_pattern', entities.get('extension', 'tmp')))

    def _shell_file_op_directory(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result['_override_template'] = 'create_dir'
        result.setdefault('directory', entities.get('target', ''))

    def _shell_file_op_rename(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result['_override_template'] = 'rename'
        result.setdefault('old_name', entities.get('old_name', ''))
        result.setdefault('new_name', entities.get('new_name', ''))

    def _shell_file_op_size(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('file_path', entities.get('target', ''))

    def _shell_file_op_copy(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('source', entities.get('source', '.'))
        result.setdefault('destination', entities.get('destination', '.'))

    def _shell_file_op_move(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('source', entities.get('source', '.'))
        result.setdefault('destination', entities.get('destination', '.'))

    def _shell_file_op_delete(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('target', entities.get('target', ''))

    def _shell_file_op_default(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('target', entities.get('target', ''))

    def _shell_intent_process_user(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('user', self._get_default('shell.user', os.environ.get('USER') or getpass.getuser()))

    def _shell_intent_network_ping(self, result: dict[str, Any]) -> None:
        result.setdefault('host', self._get_default('shell.ping_host', os.environ.get('NLP2CMD_DEFAULT_PING_HOST') or 'google.com'))

    def _shell_intent_network_lsof(self, result: dict[str, Any]) -> None:
        result.setdefault('port', self._get_default('shell.default_port', os.environ.get('NLP2CMD_DEFAULT_PORT') or '8080'))

    def _shell_intent_network_scan(self, result: dict[str, Any]) -> None:
        # Auto-detect local network CIDR based on primary network interface
        auto_cidr = self._detect_local_network_cidr()
        result.setdefault('cidr', self._get_default('shell.scan_cidr', os.environ.get('NLP2CMD_DEFAULT_SCAN_CIDR') or auto_cidr))

    def _shell_intent_camera_scan(self, result: dict[str, Any]) -> None:
        # Auto-detect local network CIDR based on primary network interface
        auto_cidr = self._detect_local_network_cidr()
        result.setdefault('cidr', self._get_default('shell.scan_cidr', os.environ.get('NLP2CMD_DEFAULT_SCAN_CIDR') or auto_cidr))

    def _detect_local_network_cidr(self) -> str:
        """Detect the local network CIDR based on the primary network interface."""
        try:
            import subprocess
            import re
            import ipaddress
            
            # Get the default route to find the primary interface
            result = subprocess.run(['ip', 'route', 'show', 'default'], 
                                  capture_output=True, text=True, check=True)
            default_route = result.stdout.strip()
            
            # Extract interface name from default route
            match = re.search(r'dev (\w+)', default_route)
            if not match:
                return '192.168.1.0/24'  # fallback
            
            interface = match.group(1)
            
            # Get IP address and subnet mask for this interface
            result = subprocess.run(['ip', 'addr', 'show', interface], 
                                  capture_output=True, text=True, check=True)
            addr_info = result.stdout
            
            # Find the primary inet address (not loopback)
            inet_match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)/(\d+)', addr_info)
            if inet_match:
                ip = inet_match.group(1)
                prefix = inet_match.group(2)
                
                # Calculate network address
                network = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
                return str(network)
            
            return '192.168.1.0/24'  # fallback
        except Exception:
            return '192.168.1.0/24'  # fallback

    def _shell_intent_network_speed(self, result: dict[str, Any]) -> None:
        result.setdefault('url', self._get_default('shell.speedtest_url', os.environ.get('NLP2CMD_DEFAULT_SPEEDTEST_URL') or 'http://speedtest.net'))

    def _shell_intent_disk_device(self, result: dict[str, Any]) -> None:
        result.setdefault('device', self._get_default('shell.disk_device', os.environ.get('NLP2CMD_DEFAULT_DISK_DEVICE') or '/dev/sda1'))

    def _shell_intent_backup_create(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('source', entities.get('target', '.'))

    def _shell_intent_backup_copy(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('source', entities.get('source', '.'))
        result.setdefault('destination', entities.get('destination', '.'))

    def _shell_intent_backup_restore(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('file', entities.get('target', ''))

    def _shell_intent_backup_integrity(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault(
            'file',
            entities.get(
                'target',
                self._get_default('shell.backup_archive', os.environ.get('NLP2CMD_DEFAULT_BACKUP_ARCHIVE') or 'backup.tar.gz'),
            ),
        )

    def _shell_intent_backup_path(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('path', entities.get('path', self._get_default('shell.backup_path', os.environ.get('NLP2CMD_DEFAULT_BACKUP_PATH') or './backup')))

    def _shell_intent_backup_size(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault(
            'file',
            entities.get(
                'target',
                self._get_default('shell.backup_archive', os.environ.get('NLP2CMD_DEFAULT_BACKUP_ARCHIVE') or 'backup.tar.gz'),
            ),
        )

    def _shell_intent_system_logs(self, result: dict[str, Any]) -> None:
        result.setdefault('file', self._get_default('shell.system_log_file', os.environ.get('NLP2CMD_DEFAULT_SYSTEM_LOG_FILE') or '/var/log/syslog'))

    def _shell_intent_dev_lint(self, result: dict[str, Any]) -> None:
        result.setdefault('path', 'src')

    def _shell_intent_dev_logs(self, result: dict[str, Any]) -> None:
        result.setdefault('file', self._get_default('shell.dev_log_file', os.environ.get('NLP2CMD_DEFAULT_DEV_LOG_FILE') or 'app.log'))

    def _shell_intent_dev_debug(self, result: dict[str, Any]) -> None:
        result.setdefault('script', self._get_default('shell.debug_script', os.environ.get('NLP2CMD_DEFAULT_DEBUG_SCRIPT') or 'script.py'))

    def _shell_intent_dev_docs(self, result: dict[str, Any]) -> None:
        result.setdefault('path', 'docs')

    def _shell_intent_security_permissions(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('file_path', entities.get('file_path', 'config.conf'))

    def _shell_intent_remove(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result['target'] = entities.get('remove_file') or entities.get('target', '')

    def _shell_intent_permissions_chmod(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result['file'] = entities.get('permissions_file') or entities.get('file', '')

    def _shell_intent_process_background(self, result: dict[str, Any]) -> None:
        result.setdefault('command', 'python script.py')

    def _shell_intent_process_script(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        result.setdefault('script', entities.get('target', 'script.sh'))

    def _shell_intent_service(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        default = self._get_default('shell.default_service', os.environ.get('NLP2CMD_DEFAULT_SERVICE'))
        if default:
            result.setdefault('service', default)

    def _shell_intent_text_search_errors(self, result: dict[str, Any]) -> None:
        result.setdefault('file', self._get_default('shell.system_log_file', os.environ.get('NLP2CMD_DEFAULT_SYSTEM_LOG_FILE') or '/var/log/syslog'))

    def _shell_intent_open_url(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        url = entities.get('url', '')
        if url and not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        result['url'] = url or self._get_default('shell.default_url', os.environ.get('NLP2CMD_DEFAULT_URL') or 'https://google.com')

    def _shell_intent_search_web(self, entities: dict[str, Any], result: dict[str, Any]) -> None:
        query = entities.get('query', '')
        if not query:
            text = entities.get('text', '')
            match = re.search(r'(?:wyszukaj|search|szukaj|google)\s+(.+?)(?:\s+w\s+|\s*$)', text, re.IGNORECASE)
            if match:
                query = match.group(1).strip()
        result['query'] = query or 'nlp2cmd'

    # ── Shell category dispatch methods ────────────────────────────────

    def _apply_shell_backup_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        backup_handlers = {
            'backup_create': self._shell_intent_backup_create,
            'backup_copy': self._shell_intent_backup_copy,
            'backup_restore': self._shell_intent_backup_restore,
            'backup_integrity': self._shell_intent_backup_integrity,
            'backup_status': self._shell_intent_backup_path,
            'backup_cleanup': self._shell_intent_backup_path,
            'backup_size': self._shell_intent_backup_size,
        }
        handler = backup_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_system_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        system_handlers = {
            'system_logs': lambda e, r: self._shell_intent_system_logs(r),
        }
        handler = system_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_dev_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        dev_handlers = {
            'dev_lint': lambda e, r: self._shell_intent_dev_lint(r),
            'dev_logs': lambda e, r: self._shell_intent_dev_logs(r),
            'dev_debug': lambda e, r: self._shell_intent_dev_debug(r),
            'dev_docs': lambda e, r: self._shell_intent_dev_docs(r),
        }
        handler = dev_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_security_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        security_handlers = {
            'security_permissions': self._shell_intent_security_permissions,
        }
        handler = security_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_text_search_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        text_handlers = {
            'text_search_errors': lambda e, r: self._shell_intent_text_search_errors(r),
        }
        handler = text_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_network_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        network_handlers = {
            'network_ping': lambda e, r: self._shell_intent_network_ping(r),
            'network_lsof': lambda e, r: self._shell_intent_network_lsof(r),
            'network_scan': lambda e, r: self._shell_intent_network_scan(r),
            'network_speed': lambda e, r: self._shell_intent_network_speed(r),
            'camera_scan': lambda e, r: self._shell_intent_camera_scan(r),
        }
        handler = network_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_disk_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        disk_handlers = {
            'disk_health': lambda e, r: self._shell_intent_disk_device(r),
            'disk_defrag': lambda e, r: self._shell_intent_disk_device(r),
        }
        handler = disk_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_process_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        process_handlers = {
            'process_user': self._shell_intent_process_user,
            'process_background': lambda e, r: self._shell_intent_process_background(r),
            'process_script': self._shell_intent_process_script,
        }
        handler = process_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_service_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        service_intents = {
            'service_start': self._shell_intent_service,
            'service_stop': self._shell_intent_service,
            'service_restart': self._shell_intent_service,
            'service_status': self._shell_intent_service,
        }
        handler = service_intents.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_browser_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> bool:
        if intent in ('open_url', 'open_browser', 'browse'):
            self._shell_intent_open_url(entities, result)
            return True
        browser_handlers = {
            'search_web': self._shell_intent_search_web,
        }
        handler = browser_handlers.get(intent)
        if handler is None:
            return False
        handler(entities, result)
        return True

    def _apply_shell_intent_specific_defaults(self, intent: str, entities: dict[str, Any], result: dict[str, Any]) -> None:
        file_handlers: dict[str, Any] = {
            'file_search': self._shell_intent_file_search,
            'file_content': self._shell_intent_file_content,
            'file_tail': self._shell_intent_file_tail,
            'file_size': self._shell_intent_file_size,
            'file_rename': self._shell_intent_file_rename,
            'file_delete_all': self._shell_intent_file_delete_all,
            'dir_create': self._shell_intent_dir_create,
            'remove_all': self._shell_intent_remove_all,
            'file_operation': self._shell_intent_file_operation,
            'permissions_chmod': self._shell_intent_permissions_chmod,
            'remove': self._shell_intent_remove,
        }
        handler = file_handlers.get(intent)
        if handler is not None:
            handler(entities, result)
            return

        category_handlers = (
            self._apply_shell_backup_defaults,
            self._apply_shell_system_defaults,
            self._apply_shell_dev_defaults,
            self._apply_shell_security_defaults,
            self._apply_shell_text_search_defaults,
            self._apply_shell_network_defaults,
            self._apply_shell_disk_defaults,
            self._apply_shell_process_defaults,
            self._apply_shell_service_defaults,
            self._apply_shell_browser_defaults,
        )
        for handler_func in category_handlers:
            if handler_func(intent, entities, result):
                return
