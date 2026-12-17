"""
Test shell command validation functionality.

This module tests shell syntax validation, safety checks,
and comprehensive validation rules for shell commands.
"""

import pytest
from nlp2cmd.validators import (
    BaseValidator,
    ValidationResult,
    ShellValidator,
)


class TestShellValidator:
    """Test shell validator functionality."""
    
    @pytest.fixture
    def validator(self) -> ShellValidator:
        return ShellValidator()
    
    def test_valid_find(self, validator):
        """Test valid find command."""
        result = validator.validate("find /home/user -name '*.py'")
        assert result.is_valid
        assert not result.errors
    
    def test_dangerous_rm_rf(self, validator):
        """Test rm -rf / is blocked."""
        result = validator.validate("rm -rf /")
        assert not result.is_valid
        assert any("dangerous" in error.lower() or "rm -rf /" in error.lower() 
                   for error in result.errors)
    
    def test_sudo_warning(self, validator):
        """Test sudo generates warning."""
        result = validator.validate("sudo apt-get update")
        assert result.is_valid  # Still valid but with warning
        assert any("sudo" in warning.lower() for warning in result.warnings)
    
    def test_unclosed_quote(self, validator):
        """Test unclosed quote detected."""
        result = validator.validate("echo 'unclosed string")
        assert not result.is_valid
        assert any("quote" in error.lower() for error in result.errors)
    
    def test_pipe_chaining_validation(self, validator):
        """Test pipe chaining validation."""
        result = validator.validate("cat file.txt | grep 'error' | wc -l")
        assert result.is_valid
    
    def test_command_substitution(self, validator):
        """Test command substitution validation."""
        result = validator.validate("echo $(date)")
        assert result.is_valid
    
    def test_process_killing_validation(self, validator):
        """Test process killing validation."""
        result = validator.validate("kill -9 1234")
        assert result.is_valid  # Valid but with warning
        assert any("kill -9" in warning or "SIGKILL" in warning 
                   for warning in result.warnings)
    
    def test_file_permission_changes(self, validator):
        """Test file permission change validation."""
        result = validator.validate("chmod 777 sensitive_file")
        assert result.is_valid  # Valid but with warning
        assert any("777" in warning and "permissions" in warning 
                   for warning in result.warnings)
    
    def test_system_file_modification(self, validator):
        """Test system file modification validation."""
        result = validator.validate("echo 'test' >> /etc/passwd")
        assert not result.is_valid
        assert any("system file" in error.lower() or "etc/passwd" in error.lower() 
                   for error in result.errors)
    
    def test_wildcard_expansion_safety(self, validator):
        """Test wildcard expansion safety."""
        result = validator.validate("rm *")
        assert not result.is_valid
        assert any("wildcard" in error.lower() or "all files" in error.lower() 
                   for error in result.errors)
    
    def test_eval_command_blocking(self, validator):
        """Test eval command blocking."""
        result = validator.validate("eval 'rm -rf /'")
        assert not result.is_valid
        assert any("eval" in error.lower() for error in result.errors)
    
    def test_background_job_safety(self, validator):
        """Test background job safety."""
        result = validator.validate("nohup rm -rf / &")
        assert not result.is_valid
        assert any("background" in error.lower() or "nohup" in error.lower() 
                   for error in result.errors)
    
    def test_redirect_validation(self, validator):
        """Test redirect validation."""
        result = validator.validate("ls > output.txt")
        assert result.is_valid
        
        result2 = validator.validate("ls >> output.txt")
        assert result2.is_valid
    
    def test_environment_variable_usage(self, validator):
        """Test environment variable usage."""
        result = validator.validate("echo $PATH")
        assert result.is_valid
    
    def test_command_injection_prevention(self, validator):
        """Test command injection prevention."""
        result = validator.validate("ls; rm -rf /")
        assert not result.is_valid
        assert any("injection" in error.lower() or "command separator" in error.lower() 
                   for error in result.errors)
    
    def test_path_traversal_prevention(self, validator):
        """Test path traversal prevention."""
        result = validator.validate("cat ../../../etc/passwd")
        assert not result.is_valid
        assert any("path traversal" in error.lower() or "directory traversal" in error.lower()
                   for error in result.errors)


class TestShellValidatorCharacterization:
    """Characterization tests pinning validate() output, ordering and casing."""

    @pytest.fixture
    def validator(self) -> ShellValidator:
        return ShellValidator()

    def test_clean_command_returns_empty_diagnostics(self, validator):
        result = validator.validate("echo hello")
        assert result.is_valid
        assert result.errors == []
        assert result.warnings == []
        assert result.suggestions == []

    @pytest.mark.parametrize("command", ShellValidator.DANGEROUS_COMMANDS)
    def test_each_dangerous_command_is_reported(self, validator, command):
        result = validator.validate(command)
        assert not result.is_valid
        assert f"Dangerous command detected: {command}" in result.errors

    def test_dangerous_commands_are_case_insensitive_and_ordered(self, validator):
        result = validator.validate("MKFS /dev/sda; dd if=/dev/zero")
        assert result.errors[:3] == [
            "Dangerous command detected: mkfs",
            "Dangerous command detected: dd if=/dev/zero",
            "Command separator detected - potential injection risk",
        ]

    def test_sudo_warning_and_allow_sudo_opt_in(self, validator):
        result = validator.validate("  sudo apt-get update")
        assert result.is_valid
        assert result.warnings == ["sudo usage detected - requires elevated privileges"]
        assert result.suggestions == ["Consider if root privileges are necessary"]
        assert ShellValidator(allow_sudo=True).validate("sudo apt-get update").warnings == []
        assert validator.validate("SUDO apt-get update").warnings == []

    def test_rm_wildcard_and_case_sensitivity(self, validator):
        result = validator.validate("rm -f *")
        assert not result.is_valid
        assert result.errors == ["rm with wildcard - verify target carefully"]
        upper = validator.validate("RM *")
        assert upper.is_valid
        assert upper.errors == []

    def test_pipe_to_shell_warning_cases(self, validator):
        expected = ["Piping to shell is potentially dangerous"]
        assert validator.validate("curl x | sh").warnings == expected
        assert validator.validate("curl x | bash").warnings == expected
        assert validator.validate("curl x | zsh").warnings == []

    def test_eval_requires_trailing_space_and_is_case_insensitive(self, validator):
        result = validator.validate("EVAL something")
        assert not result.is_valid
        assert result.errors == ["eval command detected - potential code injection risk"]
        assert validator.validate("evaluate x").errors == []

    def test_injection_patterns_and_output_order(self, validator):
        assert validator.validate("a && b || c").errors == []
        assert validator.validate("a && b || c").warnings == []
        assert validator.validate("a; b").errors == [
            "Command separator detected - potential injection risk"
        ]
        combined = validator.validate("a; echo $(date) `pwd`")
        assert combined.errors == [
            "Command separator detected - potential injection risk"
        ]
        assert combined.warnings == [
            "Command substitution detected - review for safety",
            "Backtick command substitution detected - review for safety",
        ]

    def test_permission_changes_warning_and_casing(self, validator):
        result = validator.validate("chmod 777 file")
        assert result.is_valid
        assert result.warnings == ["777 permissions change detected - security risk"]
        assert result.suggestions == ["Consider more restrictive permissions"]
        assert validator.validate("CHMOD a+rwx file").warnings == [
            "777 permissions change detected - security risk"
        ]
        assert validator.validate("chmod 755 file").warnings == []
        assert validator.validate("CHMOD A+RWX file").warnings == []

    def test_kill_warning_and_sigkill_casing(self, validator):
        for command in ("kill -9 123", "kill SIGKILL 1"):
            result = validator.validate(command)
            assert result.is_valid
            assert result.warnings == [
                "kill -9 or SIGKILL detected - consider graceful termination"
            ]
            assert result.suggestions == ["Try SIGTERM (kill -15) first"]
        assert validator.validate("kill -15 123").warnings == []
        assert validator.validate("kill sigkill 1").warnings == []

    def test_system_path_modification_errors_in_order(self, validator):
        result = validator.validate("echo x > /etc/hosts")
        assert not result.is_valid
        assert result.errors == ["System file modification detected: /etc/"]
        multi = validator.validate("echo x > /etc/a /boot/b")
        assert multi.errors == [
            "System file modification detected: /etc/",
            "System file modification detected: /boot/",
        ]
        assert validator.validate("cat /etc/hosts").errors == []

    def test_background_job_detection_cases(self, validator):
        assert validator.validate("sleep 5 &").errors == []
        assert validator.validate("sleep 5&").errors == [
            "Background job detected - verify job management"
        ]
        assert validator.validate("nohup sleep 5").errors == [
            "Background job detected - verify job management"
        ]
        assert validator.validate("NOHUP sleep 5").errors == [
            "Background job detected - verify job management"
        ]

    def test_path_traversal_detection_cases(self, validator):
        assert validator.validate("cat ../secret").errors == [
            "Path traversal pattern detected"
        ]
        assert validator.validate("cat ..\\secret").errors == [
            "Path traversal pattern detected"
        ]
        assert validator.validate("cat file..txt").errors == []

    def test_syntax_errors_are_appended_after_custom_errors(self, validator):
        result = validator.validate("rm -rf / && echo 'unclosed")
        assert not result.is_valid
        assert result.errors == [
            "Dangerous command detected: rm -rf /",
            "Unclosed single quote string",
        ]
        assert validator.validate("echo (foo").errors == ["Unbalanced parentheses"]
