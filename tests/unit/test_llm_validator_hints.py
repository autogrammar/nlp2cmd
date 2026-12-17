"""Characterization tests for LLMValidator._build_dynamic_hints."""

from __future__ import annotations

from nlp2cmd.llm.validator import LLMValidator


def _hints(query: str = "", command: str = "", output: str = "") -> list[str]:
    raw = LLMValidator.__new__(LLMValidator)._build_dynamic_hints(
        query, command, output
    )
    return raw.splitlines()


def test_none_inputs_produce_minimal_hints() -> None:
    raw = LLMValidator.__new__(LLMValidator)._build_dynamic_hints(None, None, None)

    assert raw == "\n".join(
        [
            "- No common error indicators detected in output.",
            "- Non-empty output lines: 0",
            "- Commands in pipeline: ",
        ]
    )


def test_error_indicators_are_sorted_and_truncated_to_six() -> None:
    output = "\n".join(
        [
            "Command not found: x",
            "Permission Denied",
            "No such file",
            "connection refused",
            "timed out",
            "error: x",
            "fatal: y",
            "traceback",
            "exception",
            "segfault",
            "core dumped",
        ]
    )

    assert _hints(command="", output=output) == [
        "- Error indicators detected in output: command not found, "
        "connection refused, core dumped, error:, exception, fatal:",
        "- Non-empty output lines: 11",
        "- Commands in pipeline: ",
    ]


def test_non_empty_line_count_ignores_blank_lines() -> None:
    hints = _hints("status", "echo hi", "\n a \n\n b\t\n")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 2",
        "- Commands in pipeline: echo",
    ]


def test_pipeline_bases_strip_paths_sudo_and_empty_segments() -> None:
    hints = _hints(
        "",
        "  /usr/bin/sudo /usr/bin/foo arg | bar | sudo /bin/baz ",
        "out",
    )

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: foo, bar, baz",
    ]


def test_ip_addresses_are_counted_from_output() -> None:
    hints = _hints(
        "hello",
        "echo hosts",
        "hosts 10.0.0.1 and 192.168.1.1",
    )

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: echo",
        "- IP addresses detected in output: 2",
    ]


def test_query_domain_without_command_domain_has_no_comparison_hint() -> None:
    hints = _hints("find files in folder", "echo hi", "hi")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: echo",
        "- Query domain signals: file",
    ]


def test_query_domain_mismatch_hint() -> None:
    hints = _hints("find files", "cat /tmp/file", "nothing")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: cat",
        "- Query domain signals: file",
        "- Query domain (file) does NOT match command domain (user).",
    ]


def test_query_domain_match_with_ls_hint() -> None:
    hints = _hints("find files", "ls -la", "nothing")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: ls",
        "- Query domain signals: file",
        "- Query domain MATCHES command domain.",
        "- Command type: ls. Output usually lists files/dirs; that typically "
        "satisfies 'list files'.",
    ]


def test_ping_success_signal_when_detected() -> None:
    hints = _hints(
        "check",
        "ping -c1 10.0.0.1",
        "64 bytes from 10.0.0.1: icmp_seq=1 ttl=64",
    )

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: ping",
        "- IP addresses detected in output: 1",
        "- Command type: ping. Success signals: bytes from / icmp_seq / ttl / "
        "packets transmitted. Detected.",
    ]


def test_ping_not_detected_signal() -> None:
    hints = _hints("", "ping host", "no response")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: ping",
        "- Command type: ping. Success signals: bytes from / icmp_seq / ttl / "
        "packets transmitted. Not detected.",
    ]


def test_piped_nmap_with_camera_query_and_ip_detection() -> None:
    hints = _hints(
        "szukam kamery",
        "nmap -p554 10.0.0.1 | grep open",
        "10.0.0.2 554/tcp open rtsp",
    )

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: nmap, grep",
        "- IP addresses detected in output: 1",
        "- Query domain signals: network",
        "- Query domain MATCHES command domain.",
        "- Command type: nmap (piped — output may be filtered). Success signals: "
        "Nmap scan report / open ports / service info. Detected.",
        "- Piped nmap produced 1 IP addresses — these are discovered hosts.",
        "- Query looks like camera scan. Relevant signals: rtsp/webcam/camera "
        "vendor keywords and port 554. Detected in output.",
    ]


def test_non_piped_nmap_camera_not_detected_still_reports_ip() -> None:
    hints = _hints(
        "kamery",
        "nmap -p 80 10.0.0.9",
        "10.0.0.9 open",
    )

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: nmap",
        "- IP addresses detected in output: 1",
        "- Query domain signals: network",
        "- Query domain MATCHES command domain.",
        "- Command type: nmap. Success signals: Nmap scan report / open ports / "
        "service info. Detected.",
        "- Query looks like camera scan. Relevant signals: rtsp/webcam/camera "
        "vendor keywords and port 554. Not detected in output.",
    ]


def test_nmap_failure_signal_without_camera_query() -> None:
    hints = _hints("", "nmap 10.0.0.1", "nothing")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: nmap",
        "- Command type: nmap. Success signals: Nmap scan report / open ports / "
        "service info. Not detected.",
    ]


def test_find_hints_include_size_filter() -> None:
    hints = _hints("", "find /tmp -size +1M", "x")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: find",
        "- Command type: find. Each output line is typically a matching file "
        "path; listed paths imply a match.",
        "- find uses -size filter; paths listed should be treated as matching "
        "the size criteria.",
    ]


def test_locate_hint_without_size_filter() -> None:
    hints = _hints("", "locate report", "x")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: locate",
        "- Command type: find. Each output line is typically a matching file "
        "path; listed paths imply a match.",
    ]


def test_df_du_ps_curl_hints_keep_defined_order() -> None:
    hints = _hints("", "df -h | ps aux | curl http://example", "x")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: df, ps, curl",
        "- Command type: df/du. Output is disk usage/size table; satisfies "
        "'disk usage' queries.",
        "- Command type: ps. Output is process list; satisfies 'show processes' "
        "queries.",
        "- Command type: curl. Success is indicated by HTTP response content; "
        "failures include timeout/refused.",
    ]


def test_du_also_triggers_df_du_hint() -> None:
    hints = _hints("", "du -sh /tmp", "x")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: du",
        "- Command type: df/du. Output is disk usage/size table; satisfies "
        "'disk usage' queries.",
    ]


def test_keyword_overlap_deduplicates_and_preserves_query_order() -> None:
    hints = _hints("alpha beta alpha gamma", "echo", "gamma alpha beta")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: echo",
        "- Query terms seen in output: alpha, beta, gamma",
    ]


def test_keyword_overlap_stops_at_six_terms() -> None:
    hints = _hints(
        "one two three four five six seven",
        "echo",
        "one two three four five six seven",
    )

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: echo",
        "- Query terms seen in output: one, two, three, four, five, six",
    ]


def test_keyword_overlap_ignores_short_words_and_lowercases() -> None:
    hints = _hints("Go to ab ABC", "echo", "abc go to")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: echo",
        "- Query terms seen in output: abc",
    ]


def test_no_keyword_overlap_omits_overlap_hint() -> None:
    hints = _hints("alpha", "echo", "beta")

    assert hints == [
        "- No common error indicators detected in output.",
        "- Non-empty output lines: 1",
        "- Commands in pipeline: echo",
    ]