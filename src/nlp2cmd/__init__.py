"""
NLP2CMD - Natural Language to Domain-Specific Commands

A framework for transforming natural language into DSL commands
with support for SQL, Shell, Docker, Kubernetes, and more.

Architecture (LLM as Planner + Typed Actions):
- NLP Layer: Intent classification + entity extraction
- Decision Router: Routes to direct execution or LLM planner
- LLM Planner: Generates multi-step execution plans
- Plan Validator: Validates plans against action registry
- Action Engine: Executes typed actions (no eval/shell)
- Result Aggregator: Formats and summarizes results

Key principle: LLM plans. Code executes. System controls.
"""

__author__ = "NLP2CMD Team"

from importlib import import_module

_MODULE_EXPORTS = {
    'BaseDSLAdapter': 'nlp2cmd.adapters',
    'SQLAdapter': 'nlp2cmd.adapters',
    'ShellAdapter': 'nlp2cmd.adapters',
    'DockerAdapter': 'nlp2cmd.adapters',
    'DQLAdapter': 'nlp2cmd.adapters',
    'KubernetesAdapter': 'nlp2cmd.adapters',
    'BrowserAdapter': 'nlp2cmd.adapters',
    'SQLSafetyPolicy': 'nlp2cmd.adapters',
    'ShellSafetyPolicy': 'nlp2cmd.adapters',
    'DockerSafetyPolicy': 'nlp2cmd.adapters',
    'KubernetesSafetyPolicy': 'nlp2cmd.adapters',
    'SchemaRegistry': 'nlp2cmd.schemas',
    'FileFormatSchema': 'nlp2cmd.schemas',
    'FeedbackAnalyzer': 'nlp2cmd.feedback',
    'FeedbackResult': 'nlp2cmd.feedback',
    'FeedbackType': 'nlp2cmd.feedback',
    'EnvironmentAnalyzer': 'nlp2cmd.environment',
    'BaseValidator': 'nlp2cmd.validators',
    'EvolutionaryRecoveryEngine': 'nlp2cmd.evolutionary',
    'AutonomousExampleRunner': 'nlp2cmd.evolutionary',
    'RecoveryStrategy': 'nlp2cmd.evolutionary',
    'ExecutionMetrics': 'nlp2cmd.evolutionary',
    'RecoveryAttempt': 'nlp2cmd.evolutionary',
    'DecisionRouter': 'nlp2cmd.router',
    'RoutingDecision': 'nlp2cmd.router',
    'RoutingResult': 'nlp2cmd.router',
    'RouterConfig': 'nlp2cmd.router',
    'ActionRegistry': 'nlp2cmd.registry',
    'ActionSchema': 'nlp2cmd.registry',
    'ActionResult': 'nlp2cmd.registry',
    'ActionHandler': 'nlp2cmd.registry',
    'ParamSchema': 'nlp2cmd.registry',
    'ParamType': 'nlp2cmd.registry',
    'get_registry': 'nlp2cmd.registry',
    'PlanExecutor': 'nlp2cmd.executor',
    'PlanValidator': 'nlp2cmd.executor',
    'ExecutionPlan': 'nlp2cmd.executor',
    'ExecutionContext': 'nlp2cmd.executor',
    'ExecutionResult': 'nlp2cmd.executor',
    'PlanStep': 'nlp2cmd.executor',
    'StepResult': 'nlp2cmd.executor',
    'StepStatus': 'nlp2cmd.executor',
    'LLMPlanner': 'nlp2cmd.planner',
    'PlannerConfig': 'nlp2cmd.planner',
    'PlanningResult': 'nlp2cmd.planner',
    'ResultAggregator': 'nlp2cmd.aggregator',
    'AggregatedResult': 'nlp2cmd.aggregator',
    'OutputFormat': 'nlp2cmd.aggregator',
    "AppSpecAdapter": "nlp2cmd.adapters",
}
_CORE_EXPORTS = frozenset({"NLP2CMD", "TransformResult"})


def __getattr__(name: str):
    """Import a public export when it is first requested."""
    if name == "__version__":
        from nlp2cmd._version import get_version

        value = get_version()
        globals()[name] = value
        return value
    if name in _CORE_EXPORTS:
        # Keep the optional core fallback paired for both exports.
        try:
            from nlp2cmd.core.core_transform import NLP2CMD
            from nlp2cmd.core.core_models import TransformResult
        except ImportError:
            NLP2CMD = TransformResult = None
        globals().update(NLP2CMD=NLP2CMD, TransformResult=TransformResult)
        return globals()[name]
    if name not in _MODULE_EXPORTS:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(_MODULE_EXPORTS[name]), name)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()) | set(__all__) | {"__version__"})


__all__ = [
    # Core
    "NLP2CMD",
    "TransformResult",
    # Adapters
    "BaseDSLAdapter",
    "SQLAdapter",
    "ShellAdapter",
    "DockerAdapter",
    "DQLAdapter",
    "KubernetesAdapter",
    "BrowserAdapter",
    # Safety Policies
    "SQLSafetyPolicy",
    "ShellSafetyPolicy",
    "DockerSafetyPolicy",
    "KubernetesSafetyPolicy",
    # Schemas
    "SchemaRegistry",
    "FileFormatSchema",
    # Feedback
    "FeedbackAnalyzer",
    "FeedbackResult",
    "FeedbackType",
    # Environment
    "EnvironmentAnalyzer",
    # Validators
    "BaseValidator",
    # Router (new)
    "DecisionRouter",
    "RoutingDecision",
    "RoutingResult",
    "RouterConfig",
    # Registry (new)
    "ActionRegistry",
    "ActionSchema",
    "ActionResult",
    "ActionHandler",
    "ParamSchema",
    "ParamType",
    "get_registry",
    # Executor (new)
    "PlanExecutor",
    "PlanValidator",
    "ExecutionPlan",
    "ExecutionContext",
    "ExecutionResult",
    "PlanStep",
    "StepResult",
    "StepStatus",
    # Planner (new)
    "LLMPlanner",
    "PlannerConfig",
    "PlanningResult",
    # Aggregator (new)
    "ResultAggregator",
    "AggregatedResult",
    "OutputFormat",
    # Evolutionary Orchestrator (new)
    "EvolutionaryRecoveryEngine",
    "AutonomousExampleRunner",
    "RecoveryStrategy",
    "ExecutionMetrics",
    "RecoveryAttempt",
]
