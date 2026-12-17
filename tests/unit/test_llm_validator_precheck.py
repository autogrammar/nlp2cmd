"""Characterization tests for LLMValidator._deterministic_pre_check."""
from __future__ import annotations

from nlp2cmd.llm.validator import LLMValidator


def _check(query: str, command: str, output: str):
    return LLMValidator.__new__(LLMValidator)._deterministic_pre_check(query, command, output)


def test_empty_output_is_uncertain():
    assert _check("anything", "echo x", "  \n\t") is None


def test_error_only_output_auto_fails():
    result = _check("check service", "systemctl status x", "error: failed\nfatal: unavailable")
    assert result is not None
    assert (result.verdict, result.reason, result.score, result.model) == (
        "fail", "Output contains only error messages", 0.05, "deterministic",
    )


def test_mixed_error_and_data_is_uncertain():
    assert _check("check", "cmd", "error: one line\nnormal data") is None


def test_domain_mismatch_falls_through():
    assert _check("find files in folder", "cat /tmp/file", "nothing") is None


def test_ping_success_signal():
    result = _check("check", "ping -c1 10.0.0.1", "64 bytes from 10.0.0.1: icmp_seq=1 ttl=64")
    assert result is not None
    assert (result.verdict, result.reason, result.score) == ("pass", "Ping reply received", 0.9)


def test_nmap_camera_verdicts_and_piped_network():
    camera_pass = _check("szukam kamery", "nmap -p554 10.0.0.1", "554/tcp open rtsp D-Link webcam")
    assert camera_pass is not None
    assert (camera_pass.verdict, camera_pass.reason, camera_pass.score) == (
        "pass", "Camera/webcam data found in nmap output", 0.85,
    )
    camera_fail = _check("szukam kamery", "nmap -p554 10.0.0.1", "80/tcp open http nginx")
    assert camera_fail is not None
    assert (camera_fail.verdict, camera_fail.reason, camera_fail.score) == (
        "fail", "Nmap scan succeeded but no camera keywords in output", 0.2,
    )
    normal = _check("skan sieci", "nmap -p80 10.0.0.1", "80/tcp open http")
    assert normal is not None
    assert (normal.verdict, normal.reason, normal.score) == (
        "pass", "Nmap found open ports/services", 0.8,
    )
    piped = _check("skan sieci", "nmap -p80 10.0.0.1 | grep open", "10.0.0.1\n10.0.0.2")
    assert piped is not None
    assert (piped.verdict, piped.reason, piped.score) == (
        "pass", "Network scan produced 2 IP address(es)", 0.75,
    )


def test_command_specific_verdicts():
    find = _check("find files", "find . -name '*.txt'", "/a/x.txt\n/b/y.txt")
    assert (find.verdict, find.reason, find.score) == ("pass", "Found 2 matching path(s)", 0.85)
    ls = _check("list files", "ls", "a.txt")
    assert (ls.verdict, ls.reason, ls.score) == ("pass", "Directory listing produced", 0.85)
    df = _check("disk space", "df -h", "Filesystem Size Used Avail Use% Mounted on /dev/sda1")
    assert (df.verdict, df.reason, df.score) == ("pass", "Disk usage data shown", 0.85)
    ps = _check("process memory", "ps aux", "PID %CPU %MEM COMMAND")
    assert (ps.verdict, ps.reason, ps.score) == ("pass", "Process listing shown", 0.85)


def test_general_pattern_verdicts():
    ip = _check("network hosts", "echo hosts", "10.0.0.1")
    assert (ip.verdict, ip.reason, ip.score) == (
        "pass", "Output contains 1 IP address(es) for network query", 0.75,
    )
    paths = _check("file path", "echo hi", "/tmp/a\n/tmp/b")
    assert (paths.verdict, paths.reason, paths.score) == (
        "pass", "Output contains 2 file path(s)", 0.75,
    )
    overlap = _check("alpha beta gamma", "echo hi", "alpha\nbeta\ngamma")
    assert overlap.passed is True and overlap.score == 0.7
    assert overlap.reason.startswith("Output contains 3 query keywords:")


def test_uncertain_output_returns_none():
    assert _check("hello", "echo x", "x") is None
