"""
Iteration 3: Rule-Based Pipeline.

Combines KeywordIntentDetector, RegexEntityExtractor, and TemplateGenerator
into a complete NL → DSL pipeline without LLM.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from typing import Any, Optional

from nlp2cmd.utils.data_files import data_file_write_path
from nlp2cmd.generation.keywords.keyword_detector import KeywordIntentDetector, DetectionResult
from nlp2cmd.generation.regex import ExtractionResult
from nlp2cmd.generation.template_generator import TemplateGenerator
from nlp2cmd.generation.pipeline_components import (
    PipelineResult,
    PipelineMetrics,
    _create_default_extractor,
)


_DELETE_REQUEST = re.compile(
    r"\s*(?:(?:please|proszę|prosze)\s+)?(?:kubectl\s+)?(?:usuń|usun|skasuj|kasuj|delete|remove)\b"
)

_BROWSER_TARGET = re.compile(
    r"otw[oó]rz\s+przegl[aą]dark|uruchom\s+przegl[aą]dark|w[łl][aą]cz\s+przegl[aą]dark"
    r"|(?:wejd[zź]|przejd[zź]|id[zź])\s+na\s+stron|otw[oó]rz\s+stron"
    r"|firefox|chrome|chromium|safari|edge"
    r"|\bhttps?://[^\s'\"]+"
    r"|\b[a-zA-Z0-9][\w\-]*\.(?:com|org|net|io|ai|dev|pl|app|co|de|uk|eu)(?:/[^\s'\"]*)?\b"
)
# "otwórz X i Y": more than one step
_CHAIN = re.compile(r"\b(?:i|potem|nast[eę]pnie|po\s+czym|then)\b")
_UNKNOWN_COMMAND = "echo 'Unknown command - could not parse intent'"


def _has_any(text: str, *words: str) -> bool:
    return any(word in text for word in words)


@dataclass(frozen=True)
class _Request:
    """What the text says about the route through the pipeline."""

    text: str
    lower: str
    api_key: bool  # store an API key in .env
    single_browser_step: bool  # the cache and the planner could misread it, e.g. openrouter.ai as "route"
    cacheable: bool

    @classmethod
    def parse(cls, text: str) -> _Request:
        lower = str(text or "").lower()
        api_key = ".env" in lower and _has_any(lower, "klucz", "key", "api", "token")
        canvas = _has_any(lower, "jspaint", "excalidraw") and _has_any(
            lower, "narys", "rysuj", "draw", "rysunek", "paint"
        )
        open_firefox = "firefox" in lower and _has_any(
            lower, "już", "juz", "otwart", "existing", "already open"
        )
        single = bool(
            _BROWSER_TARGET.search(lower) and not (api_key or canvas or _CHAIN.search(lower))
        )
        return cls(text, lower, api_key, single, cacheable=not (single or open_firefox or canvas))


class RuleBasedPipeline:
    """
    Complete rule-based NL → DSL pipeline.
    
    Combines intent detection, entity extraction, and template generation
    to transform natural language into domain-specific commands.
    """
    
    def __init__(
        self,
        *,
        persist_results: bool = False,
        metrics: Optional[PipelineMetrics] = None,
        confidence_threshold: Optional[float] = None,
        patterns: Optional[dict] = None,
    ):
        self.persist_results = persist_results
        self.metrics = metrics or PipelineMetrics()
        self.confidence_threshold = confidence_threshold if confidence_threshold is not None else 0.3
        self.patterns = patterns  # added to the built-in ones: {domain: {intent: [phrase, ...]}}
        
        # Initialize components
        self.detector = KeywordIntentDetector(
            confidence_threshold=self.confidence_threshold, custom_patterns=patterns
        )
        self.extractor = _create_default_extractor()
        self.template_generator = TemplateGenerator()
        
        # Multi-step components (lazy loaded)
        self._complex_detector = None
        self._complex_detector_loaded = False
        self._action_planner = None
        self._action_planner_loaded = False
        self._evolutionary_cache = None
        self._evolutionary_cache_loaded = False
    
    @property
    def complex_detector(self):
        """Lazy load ComplexQueryDetector."""
        if self._complex_detector_loaded:
            return self._complex_detector
        try:
            from nlp2cmd.generation.complex_detector import ComplexQueryDetector
            self._complex_detector = ComplexQueryDetector()
        except ImportError:
            pass
        self._complex_detector_loaded = True
        return self._complex_detector

    @property
    def action_planner(self):
        """Lazy load ActionPlanner."""
        if self._action_planner_loaded:
            return self._action_planner
        try:
            from nlp2cmd.automation.action_planner import ActionPlanner
            self._action_planner = ActionPlanner()
        except ImportError:
            pass
        self._action_planner_loaded = True
        return self._action_planner

    @property
    def evolutionary_cache(self):
        """Lazy load EvolutionaryCache."""
        if self._evolutionary_cache_loaded:
            return self._evolutionary_cache
        try:
            from nlp2cmd.generation.evolutionary_cache import EvolutionaryCache
            self._evolutionary_cache = EvolutionaryCache(enable_llm=False)
        except ImportError:
            pass
        self._evolutionary_cache_loaded = True
        return self._evolutionary_cache

    def process(self, text: str) -> PipelineResult:
        """
        Process natural language text through the pipeline.
        
        Args:
            text: Natural language input
            
        Returns:
            PipelineResult with generated command and metadata
        """
        start_time = time.time()
        result = PipelineResult(input_text=text)
        request = _Request.parse(text)

        try:
            if self._use_plan(result, request):
                result.latency_ms = (time.time() - start_time) * 1000
                self.metrics.record_result(result)
                return result
            if self._use_single_command(result, request):
                return result
        except Exception as e:
            result.errors.append(f"Pipeline error: {e}")

        result.latency_ms = (time.time() - start_time) * 1000
        self.metrics.record_result(result)
        if self.persist_results and result.success:
            self._persist_result(result)
        return result

    def _use_plan(self, result: PipelineResult, request: _Request) -> bool:
        """Fill the result with a cached or a new plan of several steps."""
        plan = self._cached_plan(request)
        if plan:
            intent, source = "cached_plan", "multistep_cache"
        else:
            plan = self._new_plan(request)
            if not plan:
                return False
            intent = source = plan.source
        result.domain = "multi_step"
        result.intent = intent
        result.action_plan = plan
        result.confidence = result.detection_confidence = plan.confidence
        result.success = True
        result.source = source
        return True

    def _cached_plan(self, request: _Request) -> Any:
        if not (self.evolutionary_cache and request.cacheable):
            return None
        plan = self.evolutionary_cache.lookup_multistep(request.text)
        # Older entries may contain extract_api_key, which is no longer executed.
        if plan and request.api_key and any(
            getattr(step, "action", "") == "extract_api_key" for step in getattr(plan, "steps", None) or []
        ):
            return None
        return plan

    def _new_plan(self, request: _Request) -> Any:
        if request.single_browser_step or not self.complex_detector:
            return None
        complexity = self.complex_detector.analyze(request.text)
        if not (complexity.is_complex and self.action_planner):
            return None
        plan = self.action_planner.decompose_sync(request.text, complexity.intents)
        if not (plan and plan.steps):
            return None
        if self.evolutionary_cache:
            self.evolutionary_cache.store_multistep(request.text, plan)
        return plan

    def _use_single_command(self, result: PipelineResult, request: _Request) -> bool:
        """Fill the result with one command.

        Returns True for an unknown request and for a command of the browser
        adapter. These results are not recorded in the metrics.
        """
        detection = self.detector.detect(request.text)
        if not detection.matched:
            result.command = _UNKNOWN_COMMAND
            result.success = False
            result.errors.append("No intent detected")
            return True

        result.domain = detection.domain
        result.intent = detection.intent
        if (result.domain, result.intent) == ("kubernetes", "get") and _DELETE_REQUEST.match(request.lower):
            result.intent = "delete"  # the detector only looks at the resource name
        result.detection_confidence = detection.confidence

        extraction = self._process_with_detection(request.text, detection)
        if extraction:
            result.entities = extraction.entities
            result.metadata.update(extraction.metadata or {})
        else:
            result.entities = detection.entities or {}

        if result.domain == "browser" and self._use_browser_adapter(result):
            return True
        self._use_template(result)
        return False

    def _use_browser_adapter(self, result: PipelineResult) -> bool:
        try:
            from nlp2cmd.adapters import BrowserAdapter

            result.command = BrowserAdapter().generate({
                "text": result.input_text,
                "intent": result.intent,
                "entities": result.entities,
                "confidence": result.detection_confidence,
            })
        except Exception as e:
            result.warnings.append(f"Browser adapter failed, falling back to template: {e}")
            return False
        result.success = True
        result.confidence = result.detection_confidence
        result.source = "adapter"
        return True

    def _use_template(self, result: PipelineResult) -> None:
        domain = result.domain
        if domain not in self.template_generator.templates:
            domain = "shell"
            result.warnings.append(f"Mapped unsupported domain '{result.domain}' to 'shell'")

        rendered = self.template_generator.generate(
            intent=result.intent, entities=result.entities, domain=domain
        )
        if rendered.success:
            result.command = rendered.command
            result.template_used = rendered.template_used
            result.success = True
            result.confidence = min(result.detection_confidence, rendered.confidence)
        elif "unknown" in (result.domain, result.intent):
            result.command = _UNKNOWN_COMMAND
            result.success = False
        else:
            result.errors.extend(rendered.errors)
            result.warnings.extend(rendered.warnings)

    def process_steps(self, text: str) -> list[PipelineResult]:
        """Process text step by step for multi-step commands."""
        sentences = self._split_sentences(text)
        if len(sentences) <= 1:
            return [self.process(text)]
        
        results = []
        context_entities = {}
        
        for i, sentence in enumerate(sentences):
            # Add context from previous steps
            enhanced_text = sentence
            if context_entities:
                context_str = ", ".join(f"{k}: {v}" for k, v in context_entities.items())
                enhanced_text = f"{sentence} (context: {context_str})"
            
            result = self.process(enhanced_text)
            result.metadata["step"] = i + 1
            result.metadata["total_steps"] = len(sentences)
            
            # Update context with new entities
            if result.success:
                context_entities.update(result.entities)
            
            results.append(result)
        
        return results
    
    def _process_with_detection(
        self,
        text: str,
        detection: DetectionResult,
    ) -> Optional[ExtractionResult]:
        """Process entity extraction with detection context."""
        try:
            import os as _os
            from nlp2cmd.generation.pipeline_components import _should_use_semantic_extractor
            # Re-check extractor mode at call time (env var may be set after __init__)
            if _should_use_semantic_extractor():
                from nlp2cmd.generation.semantic_entities import SemanticEntityExtractor
                extractor = SemanticEntityExtractor()
            else:
                extractor = self.extractor
            domain = detection.domain if hasattr(detection, "domain") else str(detection)
            result = extractor.extract(text, domain)
            # Attach shadow metadata from extractor attributes
            mode = _os.environ.get("NLP2CMD_ENTITY_EXTRACTOR_MODE", "").strip().lower()
            if mode in ("shadow", "semantic"):
                meta = result.metadata if hasattr(result, "metadata") and result.metadata is not None else {}
                if not meta.get("entity_extractor_mode"):
                    meta["entity_extractor_mode"] = mode
                sem_entities = getattr(extractor, "last_semantic_entities", None)
                if sem_entities is not None:
                    meta["shadow_entities"] = sem_entities
                if hasattr(result, "metadata"):
                    result.metadata = meta
            return result
        except Exception as e:
            # Log error but don't fail the pipeline
            return None
    
    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        # Simple sentence splitting - can be enhanced
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _persist_result(self, result: PipelineResult) -> None:
        """Persist successful result to file."""
        try:
            output_path = data_file_write_path("pipeline_results.jsonl")
            
            with open(output_path, "a", encoding="utf-8") as f:
                record = {
                    "timestamp": time.time(),
                    "input": result.input_text,
                    "domain": result.domain,
                    "intent": result.intent,
                    "command": result.command,
                    "confidence": result.confidence,
                    "latency_ms": result.latency_ms,
                }
                f.write(json.dumps(record) + "\n")
        except Exception:
            pass  # Don't fail pipeline for persistence issues
    
    def process_with_llm_repair(
        self,
        text: str,
        *,
        llm_client: Any,
        persist: bool = False,
        max_repairs: int = 2,
    ) -> PipelineResult:
        """Process with LLM repair for failed results."""
        result = self.process(text)
        
        if result.success or max_repairs <= 0:
            return result
        
        # Try LLM repair
        try:
            repair_prompt = self._build_repair_prompt(result)
            repair_response = llm_client.generate(repair_prompt)
            
            if repair_response:
                # Parse repair response
                repaired_command = self._parse_repair_response(repair_response)
                if repaired_command:
                    result.command = repaired_command
                    result.success = True
                    result.source = "llm_repair"
                    result.metadata["repair_attempts"] = 1
                    
                    # Try recursive repair if still needed
                    if max_repairs > 1:
                        return self.process_with_llm_repair(
                            text,
                            llm_client=llm_client,
                            persist=persist,
                            max_repairs=max_repairs - 1,
                        )
        except Exception as e:
            result.errors.append(f"LLM repair failed: {e}")
        
        return result
    
    def _build_repair_prompt(self, result: PipelineResult) -> str:
        """Build repair prompt for LLM."""
        return f"""
Please fix this failed command generation:

Input: {result.input_text}
Detected intent: {result.intent}
Detected domain: {result.domain}
Entities: {result.entities}
Failed command: {result.command}
Errors: {result.errors}

Please provide a corrected command that accomplishes the user's intent.
Respond with only the corrected command, no explanation.
"""
    
    def _parse_repair_response(self, response: str) -> Optional[str]:
        """Parse LLM repair response."""
        response = response.strip()
        
        # Remove common prefixes
        prefixes = ["Command:", "Corrected command:", "Fixed command:"]
        for prefix in prefixes:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        
        # Remove quotes if present
        if response.startswith('"') and response.endswith('"'):
            response = response[1:-1]
        elif response.startswith("'") and response.endswith("'"):
            response = response[1:-1]
        
        return response if response else None
    
    def process_batch(self, texts: list[str]) -> list[PipelineResult]:
        """Process multiple texts."""
        results = []
        for text in texts:
            result = self.process(text)
            results.append(result)
        return results
    
    def get_supported_domains(self) -> list[str]:
        """Get list of supported domains."""
        return self.detector.get_supported_domains()
    
    def get_supported_intents(self, domain: Optional[str] = None) -> list[str]:
        """Get list of supported intents."""
        if domain:
            return self.detector.get_supported_intents(domain)
        return self.detector.get_supported_intents()
    
    def get_metrics(self) -> dict[str, Any]:
        """Get pipeline metrics."""
        return self.metrics.get_summary()
    
    def reset_metrics(self) -> None:
        """Reset pipeline metrics."""
        self.metrics = PipelineMetrics()


def create_pipeline(
    confidence_threshold: float = 0.3,  # Lower threshold for better test compatibility
    custom_patterns: Optional[dict] = None,
    **kwargs
) -> RuleBasedPipeline:
    """Create a RuleBasedPipeline, optionally with additional phrases.

    The custom patterns have the form {domain: {intent: [phrase, ...]}}.
    """
    return RuleBasedPipeline(
        confidence_threshold=confidence_threshold,
        patterns=custom_patterns,
        **kwargs
    )
