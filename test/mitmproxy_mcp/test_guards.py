from __future__ import annotations

from pathlib import Path

import pytest

from mitmproxy_mcp import guards


def test_clamp_int():
    assert guards.clamp_int(None, 5, 0, 10, "x") == 5
    assert guards.clamp_int("7", 5, 0, 10, "x") == 7
    with pytest.raises(guards.GuardError):
        guards.clamp_int("abc", 5, 0, 10, "x")
    with pytest.raises(guards.GuardError):
        guards.clamp_int(11, 5, 0, 10, "x")


def test_check_port():
    assert guards.check_port(None, 8080, "port") == 8080
    assert guards.check_port(9000, 8080, "port") == 9000
    with pytest.raises(guards.GuardError):
        guards.check_port(0, 8080, "port")
    with pytest.raises(guards.GuardError):
        guards.check_port(70000, 8080, "port")


def test_check_host():
    assert guards.check_host(None, "127.0.0.1", "host") == "127.0.0.1"
    assert guards.check_host("localhost", "x", "host") == "localhost"
    with pytest.raises(guards.GuardError):
        guards.check_host("bad host!", "x", "host")


def test_check_exposure():
    guards.check_exposure("127.0.0.1", "127.0.0.1", "")
    guards.check_exposure("127.0.0.1", "127.0.0.1", "pw")
    guards.check_exposure("0.0.0.0", "127.0.0.1", "pw")
    with pytest.raises(guards.GuardError, match="web_password"):
        guards.check_exposure("0.0.0.0", "127.0.0.1", "")
    with pytest.raises(guards.GuardError, match="listen_host"):
        guards.check_exposure("127.0.0.1", "192.168.1.2", "")


def test_check_output_path(tmp_path: Path):
    path = guards.check_output_path("nested/capture.har", tmp_path, ".har")
    assert path == (tmp_path / "nested" / "capture.har").resolve()
    assert path.parent.is_dir()
    with pytest.raises(guards.GuardError):
        guards.check_output_path("capture.flow", tmp_path, ".har")
    with pytest.raises(guards.GuardError):
        guards.check_output_path("", tmp_path, ".har")


def test_check_output_path_rejects_escape(tmp_path: Path):
    with pytest.raises(guards.GuardError):
        guards.check_output_path("../escape.har", tmp_path, ".har")


def test_check_regex():
    assert guards.check_regex(None, "x") == ""
    assert guards.check_regex("api/v1", "x") == "api/v1"
    with pytest.raises(guards.GuardError):
        guards.check_regex("(", "x")
    with pytest.raises(guards.GuardError):
        guards.check_regex("a" * 301, "x")
