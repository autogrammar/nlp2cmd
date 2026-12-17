"""ShellValidator - extracted from __init__.py."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
import re
from nlp2cmd.validators.base_validator import BaseValidator
from nlp2cmd.validators.syntax_validator import SyntaxValidator
from nlp2cmd.validators.validation_result import ValidationResult

class ShellValidator(BaseValidator):
    """Shell command validator."""

    DANGEROUS_COMMANDS = [
        "rm -rf /",
        "rm -rf /*",
        "mkfs",
        ":(){:|:&};:",
        "dd if=/dev/zero",
        "chmod -R 777 /",
        "> /dev/sda",
    ]

    def __init__(self, allow_sudo: bool = False):
        self.allow_sudo = allow_sudo

    def validate(self, content: str) -> ValidationResult:
        """Validate shell command."""
        errors: list[str] = []
        warnings: list[str] = []
        suggestions: list[str] = []

        content_lower = content.lower()
        self._check_dangerous_commands(content_lower, errors)
        self._check_sudo(content, warnings, suggestions)
        self._check_rm_wildcard(content, errors)
        self._check_pipe_to_shell(content, warnings)
        self._check_eval(content_lower, errors)
        self._check_injection_patterns(content, errors, warnings)
        self._check_permission_changes(content_lower, content, warnings, suggestions)
        self._check_kill(content_lower, content, warnings, suggestions)
        self._check_system_paths(content, errors)
        self._check_background_job(content_lower, content, errors)
        self._check_path_traversal(content, errors)

        syntax_result = SyntaxValidator().validate(content)
        errors.extend(syntax_result.errors)
        warnings.extend(syntax_result.warnings)

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )

    def _check_dangerous_commands(self, content_lower: str, errors: list[str]) -> None:
        for dangerous in self.DANGEROUS_COMMANDS:
            if dangerous.lower() in content_lower:
                errors.append(f"Dangerous command detected: {dangerous}")

    def _check_sudo(
        self, content: str, warnings: list[str], suggestions: list[str]
    ) -> None:
        if content.strip().startswith("sudo") and not self.allow_sudo:
            warnings.append("sudo usage detected - requires elevated privileges")
            suggestions.append("Consider if root privileges are necessary")

    def _check_rm_wildcard(self, content: str, errors: list[str]) -> None:
        if "rm " in content and "*" in content:
            errors.append("rm with wildcard - verify target carefully")

    def _check_pipe_to_shell(self, content: str, warnings: list[str]) -> None:
        if "| sh" in content or "| bash" in content:
            warnings.append("Piping to shell is potentially dangerous")

    def _check_eval(self, content_lower: str, errors: list[str]) -> None:
        if "eval " in content_lower:
            errors.append("eval command detected - potential code injection risk")

    def _check_injection_patterns(
        self, content: str, errors: list[str], warnings: list[str]
    ) -> None:
        if ";" in content:
            errors.append("Command separator detected - potential injection risk")
        if "$(" in content:
            warnings.append("Command substitution detected - review for safety")
        if "`" in content:
            warnings.append("Backtick command substitution detected - review for safety")

    def _check_permission_changes(
        self,
        content_lower: str,
        content: str,
        warnings: list[str],
        suggestions: list[str],
    ) -> None:
        if "chmod" in content_lower and ("777" in content or "a+rwx" in content):
            warnings.append("777 permissions change detected - security risk")
            suggestions.append("Consider more restrictive permissions")

    def _check_kill(
        self,
        content_lower: str,
        content: str,
        warnings: list[str],
        suggestions: list[str],
    ) -> None:
        if "kill" in content_lower and ("-9" in content or "SIGKILL" in content):
            warnings.append("kill -9 or SIGKILL detected - consider graceful termination")
            suggestions.append("Try SIGTERM (kill -15) first")

    def _check_system_paths(self, content: str, errors: list[str]) -> None:
        system_paths = [
            "/etc/", "/boot/", "/sys/", "/proc/", "/dev/", "/root/", "/usr/bin/"
        ]
        for path in system_paths:
            if path in content and (">>" in content or ">" in content):
                errors.append(f"System file modification detected: {path}")

    def _check_background_job(
        self, content_lower: str, content: str, errors: list[str]
    ) -> None:
        if "nohup" in content_lower or (
            content.endswith("&") and not content.endswith(" &")
        ):
            errors.append("Background job detected - verify job management")

    def _check_path_traversal(self, content: str, errors: list[str]) -> None:
        if "../" in content or "..\\" in content:
            errors.append("Path traversal pattern detected")
