"""工具参数的边界检查：端口、主机、路径、正文体积。"""

from __future__ import annotations

import re
from pathlib import Path

from mitmproxy_mcp import config

MAX_BODY_LIMIT = 8 * 1024 * 1024


class GuardError(ValueError):
    pass


def clamp_int(
    value: object, default: int, minimum: int, maximum: int, name: str
) -> int:
    if value is None:
        return default
    try:
        number = int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError) as exc:
        raise GuardError(f"{name} 必须是整数") from exc
    if number < minimum or number > maximum:
        raise GuardError(f"{name} 必须在 {minimum}~{maximum} 之间")
    return number


def check_port(value: object, default: int, name: str) -> int:
    return clamp_int(value, default, 1, 65535, name)


def check_body_limit(value: object, default: int = config.DEFAULT_BODY_LIMIT) -> int:
    return clamp_int(value, default, 0, MAX_BODY_LIMIT, "body_limit")


def check_host(value: object, default: str, name: str) -> str:
    host = str(value or default).strip()
    if not host:
        return default
    if not re.fullmatch(r"[0-9A-Za-z_.:\-\[\]]{1,255}", host):
        raise GuardError(f"{name} 不是合法的主机名或 IP")
    return host


def is_loopback(host: str) -> bool:
    return host in ("127.0.0.1", "localhost", "::1", "")


def check_exposure(web_host: str, listen_host: str, password: str) -> None:
    """无密码时不允许把界面或代理暴露到回环地址之外。"""
    if password:
        return
    for host, name in ((web_host, "web_host"), (listen_host, "listen_host")):
        if not is_loopback(host):
            raise GuardError(
                f"{name}={host} 会暴露到局域网，但当前没有设置 web_password；"
                "请改用 127.0.0.1，或设置 MITM_WEB_PASSWORD / --web-password。"
            )


def check_output_path(value: object, repo_root: Path, suffix: str) -> Path:
    """把导出路径限制在仓库（或显式绝对路径的工作目录）内。"""
    raw = str(value or "").strip()
    if not raw:
        raise GuardError("output_path 不能为空")
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = repo_root / path
    path = path.resolve()
    try:
        path.relative_to(repo_root.resolve())
    except ValueError as exc:
        raise GuardError("output_path 必须位于当前仓库目录内") from exc
    if path.suffix.lower() != suffix:
        raise GuardError(f"output_path 必须以 {suffix} 结尾")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def check_regex(value: object, name: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if len(text) > 300:
        raise GuardError(f"{name} 太长了")
    try:
        re.compile(text, re.IGNORECASE)
    except re.error as exc:
        raise GuardError(f"{name} 不是合法正则：{exc}") from exc
    return text


__all__ = [
    "GuardError",
    "MAX_BODY_LIMIT",
    "check_body_limit",
    "check_exposure",
    "check_host",
    "check_output_path",
    "check_port",
    "check_regex",
    "clamp_int",
    "is_loopback",
]
