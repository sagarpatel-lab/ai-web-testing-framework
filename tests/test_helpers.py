"""Unit tests for utility helpers."""

import pytest
from utils.helpers import (
    generate_id, format_duration, safe_json_parse,
    extract_json_from_llm_response, calculate_pass_rate, sanitize_filename,
)


def test_generate_id_has_prefix():
    result = generate_id("run")
    assert result.startswith("run_")
    assert len(result) > 4


def test_generate_id_no_prefix():
    result = generate_id()
    assert "_" not in result


def test_format_duration_ms():
    assert format_duration(500) == "500ms"


def test_format_duration_seconds():
    result = format_duration(5000)
    assert "s" in result


def test_format_duration_minutes():
    result = format_duration(90000)
    assert "m" in result


def test_safe_json_parse_valid():
    result = safe_json_parse('{"key": "value"}')
    assert result == {"key": "value"}


def test_safe_json_parse_invalid():
    result = safe_json_parse("not json")
    assert result is None


def test_extract_json_from_code_block():
    raw = '```json\n[{"name": "test"}]\n```'
    result = extract_json_from_llm_response(raw)
    assert result == [{"name": "test"}]


def test_calculate_pass_rate():
    assert calculate_pass_rate(9, 10) == 90.0
    assert calculate_pass_rate(0, 0) == 0.0
    assert calculate_pass_rate(10, 10) == 100.0


def test_sanitize_filename():
    result = sanitize_filename("My Test Suite/v2!")
    assert "/" not in result
    assert "!" not in result
