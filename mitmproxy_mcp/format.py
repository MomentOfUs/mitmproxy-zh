"""把 mitmweb 的 JSON 变成 agent 容易读的文本。"""

from __future__ import annotations

import unicodedata
from typing import Any

SENSITIVE_HEADERS = {
    "authorization",
    "cookie",
    "set-cookie",
    "proxy-authorization",
}

DEFAULT_PORTS = {"http": 80, "https": 443, "ws": 80, "wss": 443}


def _width(text: str) -> int:
    return sum(
        2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text
    )


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - _width(text))


def human_size(num: int | None) -> str:
    if not num:
        return "0B"
    value = float(num)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.0f}{unit}" if unit == "B" else f"{value:.1f}{unit}"
        value /= 1024
    return f"{value:.1f}GB"


def flow_url(flow: dict) -> str:
    request = flow.get("request") or {}
    if not request:
        return "-"
    scheme = request.get("scheme", "http")
    host = request.get("host") or request.get("pretty_host") or ""
    port = request.get("port")
    path = request.get("path", "/")
    default_port = DEFAULT_PORTS.get(scheme)
    netloc = host if port in (None, default_port) else f"{host}:{port}"
    return f"{scheme}://{netloc}{path}"


def flow_status(flow: dict) -> str:
    response = flow.get("response")
    if response:
        return str(response.get("status_code", "-"))
    if flow.get("error"):
        return "ERR"
    return "-"


def flow_duration_ms(flow: dict) -> int | None:
    request = flow.get("request") or {}
    response = flow.get("response") or {}
    start = request.get("timestamp_start")
    end = response.get("timestamp_end") or response.get("timestamp_start")
    if start is None or end is None:
        return None
    return max(0, int((end - start) * 1000))


def flow_size(flow: dict) -> int:
    response = flow.get("response") or {}
    return int(response.get("contentLength") or 0)


def flow_row(flow: dict) -> list[str]:
    return [
        flow.get("id", "")[:8],
        (flow.get("request") or {}).get("method", "-"),
        flow_status(flow),
        human_size(flow_size(flow)),
        f"{flow_duration_ms(flow) or 0}ms",
        flow_url(flow),
    ]


def render_table(headers: list[str], rows: list[list[str]]) -> str:
    if not rows:
        return "（空）"
    widths = [_width(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], _width(str(cell)))
    lines = ["  ".join(_pad(h, widths[i]) for i, h in enumerate(headers)).rstrip()]
    lines.append("  ".join("-" * widths[i] for i in range(len(headers))))
    for row in rows:
        lines.append(
            "  ".join(_pad(str(cell), widths[i]) for i, cell in enumerate(row)).rstrip()
        )
    return "\n".join(lines)


def normalize_headers(raw: Any) -> list[tuple[str, str]]:
    if not raw:
        return []
    if isinstance(raw, dict):
        return [(str(k), str(v)) for k, v in raw.items()]
    return [(str(item[0]), str(item[1])) for item in raw]


def mask_headers(raw: Any, reveal: bool) -> list[tuple[str, str]]:
    headers = normalize_headers(raw)
    if reveal:
        return headers
    return [
        (name, "***" if name.lower() in SENSITIVE_HEADERS else value)
        for name, value in headers
    ]


def truncate_text(text: str, limit: int) -> tuple[str, bool]:
    if limit <= 0 or len(text) <= limit:
        return text, False
    return text[:limit] + f"\n…（已截断，原长 {len(text)} 字符）", True


def format_headers(headers: list[tuple[str, str]]) -> str:
    return "\n".join(f"  {name}: {value}" for name, value in headers) or "  （无）"


def format_flow_detail(
    flow: dict,
    request_body: str | None,
    response_body: str | None,
    reveal: bool = False,
) -> str:
    request = flow.get("request") or {}
    response = flow.get("response") or {}
    lines = [f"{request.get('method', '-')} {flow_url(flow)}  →  {flow_status(flow)}"]
    if flow.get("error"):
        lines.append(f"错误：{flow['error']}")
    lines += [
        "",
        "请求头：",
        format_headers(mask_headers(request.get("headers"), reveal)),
        "",
        "响应头：",
        format_headers(mask_headers(response.get("headers"), reveal)),
    ]
    if request_body is not None:
        lines += ["", "请求体：", request_body]
    if response_body is not None:
        lines += ["", "响应体：", response_body]
    return "\n".join(lines)


__all__ = [
    "format_flow_detail",
    "flow_duration_ms",
    "flow_row",
    "flow_size",
    "flow_status",
    "flow_url",
    "human_size",
    "mask_headers",
    "normalize_headers",
    "render_table",
    "truncate_text",
]
