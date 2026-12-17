"""KubernetesValidator - extracted from __init__.py."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
from pathlib import Path
import re
from nlp2cmd.validators.base_validator import BaseValidator
from nlp2cmd.validators.validation_result import ValidationResult

class KubernetesValidator(BaseValidator):
    """Kubernetes command and manifest validator."""

    BLOCKED_NAMESPACES = ["kube-system", "kube-public", "kube-node-lease"]
    ALLOWED_RESOURCES = {
        "pods", "pod", "deployments", "deployment", "services", "service", "svc",
        "namespaces", "namespace", "ns", "nodes", "node", "ingress", "ingresses",
        "configmap", "configmaps", "secret", "secrets", "crd", "crds", "crds.v1",
        "pv", "pvs", "pvc", "pvcs", "events", "event", "jobs", "job",
        "replicasets", "replicaset", "statefulsets", "statefulset", "daemonsets", "daemonset",
    }

    def __init__(self, allowed_namespaces: Optional[list[str]] = None):
        self.allowed_namespaces = allowed_namespaces

    @staticmethod
    def _is_manifest(content_stripped: str) -> bool:
        return (
            "\n" in content_stripped
            and re.search(r"^\s*apiVersion\s*:", content_stripped, flags=re.IGNORECASE | re.MULTILINE) is not None
            and re.search(r"^\s*kind\s*:", content_stripped, flags=re.IGNORECASE | re.MULTILINE) is not None
        )

    @staticmethod
    def _extract_namespace(tokens_lower: list[str]) -> Optional[str]:
        for i, token in enumerate(tokens_lower):
            if token in {"-n", "--namespace"} and i + 1 < len(tokens_lower):
                return tokens_lower[i + 1]
            if token.startswith("--namespace="):
                return token.split("=", 1)[1]
        return None

    def _check_delete_namespace(self, is_delete: bool, namespace: Optional[str], errors: list[str]) -> None:
        if is_delete and namespace in self.BLOCKED_NAMESPACES:
            errors.append(f"Delete in system namespace is blocked: {namespace}")

    def _check_get_resource(self, is_get: bool, tokens_lower: list[str], errors: list[str]) -> None:
        if not is_get or len(tokens_lower) < 3:
            return
        resource = tokens_lower[2]
        if resource not in self.ALLOWED_RESOURCES and "/" not in resource:
            errors.append(f"Invalid resource type: {resource}")

    @staticmethod
    def _check_scale(is_scale: bool, tokens_lower: list[str], errors: list[str]) -> None:
        if not is_scale:
            return
        replicas_val: Optional[str] = None
        for token in tokens_lower:
            if token.startswith("--replicas="):
                replicas_val = token.split("=", 1)[1]
                break
        if replicas_val is None:
            return
        try:
            if int(replicas_val) < 0:
                errors.append("Replica count cannot be negative")
        except Exception:
            errors.append("Invalid replica count")

    @staticmethod
    def _check_delete_all(is_delete: bool, tokens_lower: list[str], tokens: list[str], errors: list[str]) -> None:
        if is_delete and ("-a" in tokens_lower or "--all-namespaces" in tokens_lower or "-A" in tokens):
            errors.append("Delete across all namespaces is very dangerous")

    def _check_warnings(self, tokens: list[str], tokens_lower: list[str], namespace: Optional[str],
                        is_delete: bool, is_logs: bool, is_port_forward: bool, warnings: list[str]) -> None:
        if is_delete and not namespace and "--all-namespaces" not in tokens_lower and "-a" not in tokens_lower:
            warnings.append("Deleting in default namespace; consider specifying -n")
        if is_delete and ("--force" in tokens_lower or "--grace-period=0" in tokens_lower):
            warnings.append("Force delete / grace period override detected")
        if "clusterrolebinding" in tokens_lower or "clusterrole" in tokens_lower:
            warnings.append("Cluster-admin level operation detected")
        self._check_apply_file(tokens_lower, tokens, warnings)
        if is_port_forward:
            warnings.append("Port forward operation detected")
        if is_logs and ("--all-namespaces" in tokens_lower or "-a" in tokens_lower):
            warnings.append("Logs across all namespaces requested")
        if "--watch" in tokens_lower:
            warnings.append("Watch operation requested")

    def _check_apply_file(self, tokens_lower: list[str], tokens: list[str], warnings: list[str]) -> None:
        if len(tokens_lower) < 2 or tokens_lower[1] != "apply" or "-f" not in tokens_lower:
            return
        idx = tokens_lower.index("-f")
        if idx + 1 >= len(tokens):
            return
        path = tokens[idx + 1]
        try:
            if path.endswith((".yml", ".yaml")) and not Path(path).expanduser().exists():
                warnings.append(f"File not found: {path}")
        except Exception:
            pass

    @staticmethod
    def _check_namespace_suggestion(is_kubectl_cmd: bool, namespace: Optional[str],
                                    tokens_lower: list[str], tokens: list[str],
                                    suggestions: list[str]) -> None:
        if (is_kubectl_cmd and not namespace and "--all-namespaces" not in tokens_lower
                and "-a" not in tokens_lower and "-A" not in tokens):
            suggestions.append("Consider specifying namespace with -n")

    def validate(self, content: str) -> ValidationResult:
        """Validate kubectl command."""
        content_stripped = (content or "").strip()
        content_lower = content_stripped.lower()
        is_kubectl_cmd = content_lower.startswith("kubectl ")
        if not is_kubectl_cmd and not self._is_manifest(content_stripped):
            return ValidationResult(
                is_valid=False,
                errors=["Not a kubectl command"],
                warnings=[],
                suggestions=["Prefix the command with 'kubectl' or provide a Kubernetes YAML manifest"],
            )

        tokens = content_stripped.split()
        tokens_lower = [t.lower() for t in tokens]
        is_delete = len(tokens_lower) >= 2 and tokens_lower[1] == "delete"
        is_get = len(tokens_lower) >= 2 and tokens_lower[1] == "get"
        is_logs = len(tokens_lower) >= 2 and tokens_lower[1] == "logs"
        is_scale = len(tokens_lower) >= 2 and tokens_lower[1] == "scale"
        is_port_forward = len(tokens_lower) >= 2 and tokens_lower[1] in {"port-forward", "portforward"}
        namespace = self._extract_namespace(tokens_lower)

        errors: list[str] = []
        warnings: list[str] = []
        suggestions: list[str] = []
        self._check_delete_namespace(is_delete, namespace, errors)
        self._check_get_resource(is_get, tokens_lower, errors)
        self._check_scale(is_scale, tokens_lower, errors)
        self._check_delete_all(is_delete, tokens_lower, tokens, errors)
        self._check_warnings(tokens, tokens_lower, namespace, is_delete, is_logs, is_port_forward, warnings)
        self._check_namespace_suggestion(is_kubectl_cmd, namespace, tokens_lower, tokens, suggestions)
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )
