from __future__ import annotations

import os
from pathlib import Path

from mitmproxy_mcp import __version__

APP_NAME = "mitmproxy-zh-mcp"
DEFAULT_LISTEN_HOST = "127.0.0.1"
DEFAULT_WEB_HOST = "127.0.0.1"
DEFAULT_LISTEN_PORT = 8080
DEFAULT_WEB_PORT = 8081
DEFAULT_WEB_URL = f"http://{DEFAULT_WEB_HOST}:{DEFAULT_WEB_PORT}"

#: mitmweb 至少需要这么多秒才能把代理和 Web 服务都拉起来。
STARTUP_TIMEOUT = 20.0

#: 单次 flow_get 默认返回的正文长度（字符）。
DEFAULT_BODY_LIMIT = 20_000


def state_dir() -> Path:
    """保存 pid/日志的目录（不创建）。"""
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "mitmproxy-zh"
    return Path.home() / ".mitmproxy-zh"


def ensure_state_dir() -> Path:
    p = state_dir()
    p.mkdir(parents=True, exist_ok=True)
    return p


__all__ = [
    "APP_NAME",
    "DEFAULT_BODY_LIMIT",
    "DEFAULT_LISTEN_HOST",
    "DEFAULT_LISTEN_PORT",
    "DEFAULT_WEB_HOST",
    "DEFAULT_WEB_PORT",
    "DEFAULT_WEB_URL",
    "STARTUP_TIMEOUT",
    "__version__",
    "ensure_state_dir",
    "state_dir",
]
