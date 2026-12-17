"""DockerValidator - extracted from __init__.py."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional
import re
from nlp2cmd.validators.base_validator import BaseValidator
from nlp2cmd.validators.validation_result import ValidationResult

class DockerValidator(BaseValidator):
    """Docker command and Dockerfile validator."""

    _IMAGE_RE = re.compile(
        r"^(?:(?:[a-z0-9]+(?:[._-][a-z0-9]+)*)/)*[a-z0-9]+(?:[._-][a-z0-9]+)*(?::[A-Za-z0-9][A-Za-z0-9._-]{0,127})?$"
    )
    DANGEROUS_MOUNTS = ["-v /:/", "-v /etc:", "-v /var/run/docker.sock"]

    @staticmethod
    def _iter_publish_ports(words: list[str]) -> list[int]:
        ports: list[int] = []
        i = 0
        while i < len(words):
            t = words[i]
            if t in {"-p", "--publish"}:
                if i + 1 < len(words):
                    spec = words[i + 1]
                    ports.extend(DockerValidator._parse_ports_from_spec(spec))
                    i += 2
                    continue
            if t.startswith("--publish="):
                spec = t.split("=", 1)[1]
                ports.extend(DockerValidator._parse_ports_from_spec(spec))
            i += 1
        return ports

    @staticmethod
    def _parse_ports_from_spec(spec: str) -> list[int]:
        if not isinstance(spec, str) or not spec:
            return []
        cleaned = spec.split("/", 1)[0]
        parts = cleaned.split(":")
        numeric: list[int] = []
        for p in parts:
            if p.isdigit():
                try:
                    numeric.append(int(p))
                except Exception:
                    continue
        return numeric

    @classmethod
    def _is_valid_image_name(cls, image: str) -> bool:
        if not isinstance(image, str) or not image:
            return False
        if "@" in image:
            return False
        return cls._IMAGE_RE.match(image) is not None

    @staticmethod
    def _find_docker_image(words: list[str], *, subcommand: str) -> Optional[str]:
        if not words:
            return None
        words_lower = [t.lower() for t in words]
        if subcommand not in words_lower:
            return None
        idx = words_lower.index(subcommand)
        if subcommand == "pull":
            for t in words[idx + 1 :]:
                if t.startswith("-"):
                    continue
                return t
            return None
        if subcommand != "run":
            return None
        opts_with_arg = {
            "-p", "--publish", "-e", "--env", "-v", "--volume", "--entrypoint",
            "--user", "-u", "--network", "--name", "--label", "--memory",
            "--cpus", "--security-opt",
        }
        inline_prefixes = ("-p", "-e", "-v", "-u")
        inline_equals_prefixes = (
            "--publish=", "--env=", "--volume=", "--entrypoint=", "--user=",
            "--network=", "--name=", "--label=", "--memory=", "--cpus=",
            "--security-opt=",
        )
        i = idx + 1
        while i < len(words):
            t = words[i]
            tl = words_lower[i]
            if tl == "--":
                i += 1
                continue
            if tl.startswith("-"):
                if tl.startswith(inline_equals_prefixes):
                    i += 1
                    continue
                if any(tl.startswith(p) and tl != p for p in inline_prefixes):
                    i += 1
                    continue
                if tl in opts_with_arg:
                    i += 2
                    continue
                i += 1
                continue
            return t
        return None

    @staticmethod
    def _has_root_user(words_lower: list[str]) -> bool:
        for i, item in enumerate(words_lower):
            if item in {"--user", "-u"} and i + 1 < len(words_lower):
                if words_lower[i + 1] == "root":
                    return True
            if item.startswith("--user=") and item.split("=", 1)[1] == "root":
                return True
        return False

    @staticmethod
    def _check_build_context(content_lower: str, words: list[str],
                             warnings: list[str], suggestions: list[str]) -> None:
        if not content_lower.startswith("docker build"):
            return
        context = None
        for item in reversed(words[2:]):
            if not item.startswith("-"):
                context = item
                break
        if context == "/":
            warnings.append("Build context is root directory")
            suggestions.append("Use a narrower build context than '/'")

    @staticmethod
    def _check_ports(words: list[str], errors: list[str]) -> None:
        for port in DockerValidator._iter_publish_ports(words):
            if port < 1 or port > 65535:
                errors.append(f"Invalid port: {port}")

    def _check_image(self, content_lower: str, words: list[str], errors: list[str]) -> None:
        if content_lower.startswith("docker run"):
            image = self._find_docker_image(words, subcommand="run")
        elif content_lower.startswith("docker pull"):
            image = self._find_docker_image(words, subcommand="pull")
        else:
            return
        if image and not self._is_valid_image_name(image):
            errors.append(f"Invalid image name: {image}")

    @staticmethod
    def _check_privileged(content: str, warnings: list[str], suggestions: list[str]) -> None:
        if "--privileged" in content:
            warnings.append("Privileged mode grants full host access")
            suggestions.append("Consider using specific capabilities instead")

    @staticmethod
    def _check_network(content: str, warnings: list[str]) -> None:
        if "--network host" in content or "--net=host" in content:
            warnings.append("Host network bypasses network isolation")

    @staticmethod
    def _check_mounts(content: str, content_lower: str, warnings: list[str]) -> None:
        for mount in DockerValidator.DANGEROUS_MOUNTS:
            if mount in content:
                if "docker.sock" in mount:
                    warnings.append("Docker socket mount detected")
                else:
                    warnings.append(f"Dangerous volume mount: {mount}")
        if "docker.sock" in content_lower:
            warnings.append("Docker socket mount detected")

    @staticmethod
    def _check_image_tag(content_lower: str, warnings: list[str], suggestions: list[str]) -> None:
        parts = content_lower.split()
        for i, part in enumerate(parts):
            if part in ["run", "pull"] and i + 1 < len(parts):
                image = parts[i + 1]
                if not image.startswith("-") and ":" not in image:
                    warnings.append(f"Image '{image}' has no tag, using :latest")
                    suggestions.append("Specify explicit image tag for reproducibility")

    def validate(self, content: str) -> ValidationResult:
        """Validate Docker command or Dockerfile."""
        content_stripped = (content or "").strip()
        content_lower = content_stripped.lower()
        is_docker_cmd = (
            content_lower.startswith("docker ")
            or content_lower.startswith("docker-compose")
            or content_lower.startswith("docker compose")
        )
        is_dockerfile = (
            "\n" in content_stripped
            and ("from " in content_lower or "cmd " in content_lower or "entrypoint " in content_lower)
            and any(line.strip().lower().startswith("from ") for line in content_stripped.splitlines() if line.strip())
        )
        if not is_docker_cmd and not is_dockerfile:
            return ValidationResult(
                is_valid=False,
                errors=["Not a docker command"],
                warnings=[],
                suggestions=["Prefix the command with 'docker' or provide a Dockerfile"],
            )
        words = content_stripped.split()
        words_lower = [t.lower() for t in words]
        errors: list[str] = []
        warnings: list[str] = []
        suggestions: list[str] = []

        if self._has_root_user(words_lower):
            warnings.append("Running container as root user")
        if content_lower.startswith("docker rm") and (" -f" in content_lower or " --force" in content_lower or "-f" in words_lower):
            warnings.append("Force removal detected (-f/--force)")
        if content_lower.startswith("docker kill"):
            warnings.append("docker kill sends SIGKILL immediately")
        self._check_build_context(content_lower, words, warnings, suggestions)
        self._check_ports(words, errors)
        self._check_image(content_lower, words, errors)
        self._check_privileged(content, warnings, suggestions)
        self._check_network(content, warnings)
        self._check_mounts(content, content_lower, warnings)
        self._check_image_tag(content_lower, warnings, suggestions)
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            suggestions=suggestions,
        )
