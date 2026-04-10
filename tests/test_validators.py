"""Unit tests for validators."""

import pytest
from utils.validators import validate_url, validate_locator, validate_browser


def test_valid_https_url():
    ok, err = validate_url("https://example.com")
    assert ok and err is None


def test_valid_http_url_with_path():
    ok, err = validate_url("http://api.example.com/v1/users")
    assert ok


def test_invalid_url_no_scheme():
    ok, err = validate_url("example.com")
    assert not ok
    assert "Invalid URL" in err


def test_empty_url():
    ok, err = validate_url("")
    assert not ok
    assert "empty" in err


def test_valid_css_locator():
    ok, err = validate_locator("#submit-button")
    assert ok and err is None


def test_empty_locator():
    ok, err = validate_locator("")
    assert not ok


def test_valid_browser():
    ok, err = validate_browser("chromium")
    assert ok


def test_invalid_browser():
    ok, err = validate_browser("ie")
    assert not ok
    assert "not supported" in err
