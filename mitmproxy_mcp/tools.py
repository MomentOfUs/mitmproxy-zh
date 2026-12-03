"""MCP 工具定义：每个工具把 agent 的意图翻译成 mitmweb HTTP 调用。"""

from __future__ import annotations

import os
import re
import time
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from typing import Callable

from mitmproxy_mcp import config
from mitmproxy_mcp import format as fmt
from mitmproxy_mcp import guards
from mitmproxy_mcp import launcher
from mitmproxy_mcp.webapi import WebAPI
from mitmproxy_mcp.webapi import WebAPIError

Handler = Callable[[dict[str, Any]], tuple[str, dict[str, Any]]]


class ToolError(RuntimeError):
    """可以直接展示给 agent 的工具错误。"""


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Handler
    read_only: bool = False
    destructive: bool = False

    def spec(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
            "annotations": {
                "readOnlyHint": self.read_only,
                "destructiveHint": self.destructive,
                "idempotentHint": False,
                "openWorldHint": True,
            },
        }


def _schema(
    properties: dict[str, Any], required: tuple[str, ...] = ()
) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": properties,
        "required": list(required),
        "additionalProperties": False,
    }


def _str(desc: str, default: str | None = None) -> dict:
    schema: dict[str, Any] = {"type": "string", "description": desc}
    if default is not None:
        schema["default"] = default
    return schema


def _int(desc: str, default: int | None = None, minimum: int | None = None) -> dict:
    schema: dict[str, Any] = {"type": "integer", "description": desc}
    if default is not None:
        schema["default"] = default
    if minimum is not None:
        schema["minimum"] = minimum
    return schema


def _bool(desc: str, default: bool = False) -> dict:
    return {"type": "boolean", "description": desc, "default": default}


def ca_cert_path() -> Path:
    return Path.home() / ".mitmproxy" / "mitmproxy-ca-cert.pem"


class MitmTools:
    def __init__(
        self,
        web_url: str = config.DEFAULT_WEB_URL,
        web_password: str = "",
        mitmweb_exe: str | None = None,
        repo_root: Path | None = None,
    ) -> None:
        self.web_url = web_url
        self.web_password = web_password
        self.mitmweb_exe = mitmweb_exe
        self.repo_root = repo_root or Path.cwd()

    # ---- helpers ----------------------------------------------------------
    def _api(self) -> WebAPI:
        instance = launcher.read_instance()
        if instance and launcher.pid_alive(instance.pid):
            return WebAPI(instance.web_url, self.web_password)
        return WebAPI(self.web_url, self.web_password)

    def _running_api(self) -> WebAPI:
        api = self._api()
        if api.probe() is None:
            raise ToolError("mitmweb 没有在运行。先调用 mitm_start 启动抓包。")
        return api

    def _resolve_flow_id(self, api: WebAPI, flow_id: str) -> str:
        flow_id = flow_id.strip()
        if not flow_id:
            raise ToolError("flow_id 不能为空")
        if len(flow_id) >= 20:
            return flow_id
        matches = [f["id"] for f in api.flows() if f["id"].startswith(flow_id)]
        if not matches:
            raise ToolError(f"找不到 id 以 {flow_id!r} 开头的 flow")
        if len(matches) > 1:
            raise ToolError(f"{flow_id!r} 匹配到 {len(matches)} 个 flow，请给更长的 id")
        return matches[0]

    # ---- tools ------------------------------------------------------------
    def mitm_status(self, args: dict) -> tuple[str, dict]:
        status = launcher.status()
        state = status.get("state") or {}
        cert = ca_cert_path()
        lines = [
            f"抓包：{'运行中' if status['running'] else '未运行'}",
            f"代理地址：{status['proxy_url']}",
            f"Web 界面：{status['web_url']}",
        ]
        if status.get("owned"):
            lines.append(f"由 MCP 启动（pid {status['pid']}）")
        elif status["running"]:
            lines.append("不是你启动的实例（可能是手动启动的 mitmweb）")
        if state:
            servers = state.get("servers") or {}
            if servers:
                lines.append("监听：" + "，".join(servers))
            lines.append(f"已抓 {state.get('view', '')} 个 flow")
        lines.append(f"CA 证书：{cert}（{'已存在' if cert.is_file() else '尚未生成'}）")
        return "\n".join(lines), {
            "running": status["running"],
            "owned": status["owned"],
            "pid": status["pid"],
            "proxy_url": status["proxy_url"],
            "web_url": status["web_url"],
            "flow_count": state.get("view"),
            "ca_cert": str(cert),
        }

    def mitm_start(self, args: dict) -> tuple[str, dict]:
        listen_host = guards.check_host(
            args.get("listen_host"), config.DEFAULT_LISTEN_HOST, "listen_host"
        )
        listen_port = guards.check_port(
            args.get("listen_port"), config.DEFAULT_LISTEN_PORT, "listen_port"
        )
        web_host = guards.check_host(
            args.get("web_host"), config.DEFAULT_WEB_HOST, "web_host"
        )
        web_port = guards.check_port(
            args.get("web_port"), config.DEFAULT_WEB_PORT, "web_port"
        )
        password = str(args.get("password") or self.web_password or "").strip()
        guards.check_exposure(web_host, listen_host, password)

        instance, adopted, state = launcher.start(
            listen_host=listen_host,
            listen_port=listen_port,
            web_host=web_host,
            web_port=web_port,
            mode=str(args.get("mode") or ""),
            password=password,
            save_stream_file=str(args.get("save_stream_file") or ""),
            mitmweb_exe=self.mitmweb_exe,
        )
        action = "接管了已在运行的实例" if adopted else "已启动 mitmweb"
        lines = [
            f"{action}。",
            f"代理：{instance.proxy_url}（把客户端的 HTTP/HTTPS 代理指到这里）",
            f"Web 界面：{instance.web_url}",
            f"CA 证书：{ca_cert_path()}",
        ]
        if not password:
            lines.append("注意：界面未设密码，仅监听回环地址。")
        if args.get("open_ui"):
            webbrowser.open(instance.web_url)
        return "\n".join(lines), {
            "adopted": adopted,
            "pid": instance.pid,
            "proxy_url": instance.proxy_url,
            "web_url": instance.web_url,
            "ca_cert": str(ca_cert_path()),
            "flow_count": (state or {}).get("view"),
        }

    def mitm_stop(self, args: dict) -> tuple[str, dict]:
        stopped = launcher.stop()
        return (
            "已停止由 MCP 启动的 mitmweb。" if stopped else "没有由 MCP 启动的实例需要停止。",
            {"stopped": stopped},
        )

    def mitm_open_ui(self, args: dict) -> tuple[str, dict]:
        status = launcher.status()
        url = status["web_url"]
        webbrowser.open(url)
        return f"已在浏览器打开 {url}", {"url": url}

    def flows_list(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flows = api.flows()
        flows = _filter_flows(flows, args)
        flows.sort(key=lambda f: (f.get("request") or {}).get("timestamp_start") or 0, reverse=True)
        limit = guards.clamp_int(args.get("limit"), 50, 1, 500, "limit")
        selected = flows[:limit]
        table = fmt.render_table(
            ["ID", "方法", "状态", "大小", "耗时", "URL"],
            [fmt.flow_row(flow) for flow in selected],
        )
        text = f"共 {len(flows)} 条匹配，显示 {len(selected)} 条：\n{table}"
        return text, {
            "total": len(flows),
            "returned": len(selected),
            "flows": [
                {
                    "id": flow["id"],
                    "method": (flow.get("request") or {}).get("method"),
                    "status": fmt.flow_status(flow),
                    "url": fmt.flow_url(flow),
                }
                for flow in selected
            ],
        }

    def flow_get(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flow_id = self._resolve_flow_id(api, str(args.get("flow_id") or ""))
        body_limit = guards.check_body_limit(args.get("body_limit"))
        reveal = bool(args.get("reveal_secrets"))
        flow = api.flow(flow_id)

        request_body = response_body = None
        if args.get("include_body", True):
            request_body = _content(api, flow_id, "request", body_limit)
            response_body = _content(api, flow_id, "response", body_limit)

        text = fmt.format_flow_detail(flow, request_body, response_body, reveal)
        return text, {
            "id": flow_id,
            "method": (flow.get("request") or {}).get("method"),
            "url": fmt.flow_url(flow),
            "status": fmt.flow_status(flow),
            "duration_ms": fmt.flow_duration_ms(flow),
            "request_headers": fmt.mask_headers((flow.get("request") or {}).get("headers"), reveal),
            "response_headers": fmt.mask_headers((flow.get("response") or {}).get("headers"), reveal),
        }

    def flow_modify(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flow_id = self._resolve_flow_id(api, str(args.get("flow_id") or ""))
        payload: dict[str, Any] = {}
        if args.get("request"):
            request = dict(args["request"])
            if "headers" in request:
                request["headers"] = fmt.normalize_headers(request["headers"])
            payload["request"] = request
        if args.get("response"):
            response = dict(args["response"])
            if "headers" in response:
                response["headers"] = fmt.normalize_headers(response["headers"])
            payload["response"] = response
        if not payload:
            raise ToolError("request 和 response 至少给一个")
        api.modify(flow_id, payload)
        return (
            "已修改 flow，可用 flow_replay 重放，或 flow_revert 撤销。",
            {"id": flow_id, "changed": sorted(payload)},
        )

    def flow_replay(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flow_id = self._resolve_flow_id(api, str(args.get("flow_id") or ""))
        api.replay(flow_id)
        return (
            f"已重放 {flow_id[:8]}；新请求会以 is_replay 的 flow 出现。",
            {"id": flow_id, "replayed": True},
        )

    def flow_revert(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flow_id = self._resolve_flow_id(api, str(args.get("flow_id") or ""))
        api.revert(flow_id)
        return f"已撤销 {flow_id[:8]} 的修改。", {"id": flow_id, "reverted": True}

    def intercept_set(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flow_filter = str(args.get("filter") or "").strip()
        # 空字符串 = 关闭拦截；None 不是合法的 str 选项值。
        api.set_options({"intercept": flow_filter})
        resumed = 0
        if not flow_filter and args.get("resume_pending", True):
            for flow in api.flows():
                if flow.get("intercepted"):
                    api.resume(flow["id"])
                    resumed += 1
        text = (
            f"已开启拦截：{flow_filter}" if flow_filter else "已关闭拦截。"
        )
        if resumed:
            text += f"\n放行了 {resumed} 条挂起请求。"
        return text, {"filter": flow_filter, "resumed": resumed}

    def flows_pending(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        pending = [flow for flow in api.flows() if flow.get("intercepted")]
        limit = guards.clamp_int(args.get("limit"), 50, 1, 500, "limit")
        selected = pending[:limit]
        table = fmt.render_table(
            ["ID", "方法", "状态", "大小", "耗时", "URL"],
            [fmt.flow_row(flow) for flow in selected],
        )
        return (
            f"{len(pending)} 条请求被拦截挂起：\n{table}",
            {
                "total": len(pending),
                "flows": [
                    {"id": f["id"], "method": (f.get("request") or {}).get("method")}
                    for f in selected
                ],
            },
        )

    def flow_action(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        flow_id = self._resolve_flow_id(api, str(args.get("flow_id") or ""))
        action = str(args.get("action") or "").lower()
        if action == "resume":
            api.resume(flow_id)
        elif action == "kill":
            api.kill(flow_id)
        else:
            raise ToolError("action 只能是 resume 或 kill")
        return f"已 {action} {flow_id[:8]}。", {"id": flow_id, "action": action}

    def flows_clear(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        api.clear()
        return "已清空 flow 列表（CA 证书和代理不动）。", {"cleared": True}

    def flows_export(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        fmt_name = str(args.get("format") or "har").lower()
        if fmt_name == "har":
            path = guards.check_output_path(args.get("output_path"), self.repo_root, ".har")
            payload = api.export_har(
                method=str(args.get("method") or ""),
                host=str(args.get("host") or ""),
                url_contains=str(args.get("url_contains") or ""),
                status=str(args.get("status") or ""),
                max_body=guards.check_body_limit(args.get("max_body"), 8 * 1024 * 1024),
            )
        elif fmt_name == "flow":
            path = guards.check_output_path(args.get("output_path"), self.repo_root, ".flow")
            flow_filter = ""
            pattern = str(args.get("url_contains") or "")
            if pattern:
                pattern = guards.check_regex(pattern, "url_contains")
                if re.search(r"\s", pattern):
                    raise ToolError(".flow 导出用的 URL 正则不能包含空白字符")
                flow_filter = f"~u {pattern}"
            payload = api.dump_flows(flow_filter)
        else:
            raise ToolError("format 只能是 har 或 flow")
        path.write_bytes(payload)
        return (
            f"已导出 {fmt.human_size(len(payload))} 到 {path}",
            {"path": str(path), "bytes": len(payload), "format": fmt_name},
        )

    def events_recent(self, args: dict) -> tuple[str, dict]:
        api = self._running_api()
        limit = guards.clamp_int(args.get("limit"), 20, 1, 200, "limit")
        events = api.events()[-limit:]
        lines = [
            f"[{event.get('level', 'info')}] {event.get('message', '')}"
            for event in events
        ] or ["（暂无事件）"]
        return "\n".join(lines), {"count": len(events)}

    def ca_info(self, args: dict) -> tuple[str, dict]:
        path = ca_cert_path()
        exists = path.is_file()
        text = (
            f"CA 证书：{path}\n{'已生成' if exists else '尚未生成（第一次启动 mitmweb 后会出现）'}\n"
            "Windows 安装：双击 mitmproxy-ca-cert.pem → 安装证书 → 本地计算机 → "
            "受信任的根证书颁发机构。Firefox 需在设置里单独导入。"
        )
        return text, {"path": str(path), "exists": exists}


def _content(api: WebAPI, flow_id: str, message: str, limit: int) -> str:
    try:
        data = api.content(flow_id, message, "auto", lines=0)
    except WebAPIError as exc:
        return f"（读取失败：{exc}）"
    text = str(data.get("text") or "")
    if not text:
        return "（空）"
    truncated, _ = fmt.truncate_text(text, limit)
    return truncated


def _parse_status(spec: str) -> Callable[[int], bool]:
    spec = spec.strip()
    if not spec:
        return lambda _code: True
    if spec.endswith("xx") and spec[0].isdigit():
        low, high = int(spec[0]) * 100, int(spec[0]) * 100 + 99
        return lambda code: low <= code <= high
    if spec.startswith(">="):
        return lambda code: code >= int(spec[2:])
    if spec.startswith("<="):
        return lambda code: code <= int(spec[2:])
    if spec.startswith(">"):
        return lambda code: code > int(spec[1:])
    if spec.startswith("<"):
        return lambda code: code < int(spec[1:])
    return lambda code: code == int(spec)


def _filter_flows(flows: list[dict], args: dict) -> list[dict]:
    method = str(args.get("method") or "").upper()
    host = guards.check_regex(args.get("host"), "host")
    url_contains = guards.check_regex(args.get("url_contains"), "url_contains")
    status_spec = str(args.get("status") or "").strip()
    try:
        status_match = _parse_status(status_spec)
    except ValueError as exc:
        raise guards.GuardError(f"status 过滤写法不对：{status_spec!r}") from exc
    since = args.get("since_seconds")
    cutoff = time.time() - int(since) if since else None

    result = []
    for flow in flows:
        request = flow.get("request") or {}
        if method and str(request.get("method", "")).upper() != method:
            continue
        url = fmt.flow_url(flow)
        if host and not re.search(host, url, re.IGNORECASE):
            continue
        if url_contains and not re.search(url_contains, url, re.IGNORECASE):
            continue
        if status_spec:
            try:
                code = int(fmt.flow_status(flow))
            except (TypeError, ValueError):
                continue
            if not status_match(code):
                continue
        if cutoff is not None:
            created = request.get("timestamp_start") or flow.get("timestamp_created") or 0
            if created < cutoff:
                continue
        result.append(flow)
    return result


def build_tools(
    web_url: str = config.DEFAULT_WEB_URL,
    web_password: str = "",
    mitmweb_exe: str | None = None,
    repo_root: Path | None = None,
) -> dict[str, Tool]:
    impl = MitmTools(web_url, web_password, mitmweb_exe, repo_root)

    def tool(
        name: str,
        description: str,
        schema: dict,
        handler: Handler,
        *,
        read_only: bool = False,
        destructive: bool = False,
    ) -> Tool:
        return Tool(name, description, schema, handler, read_only, destructive)

    tools = [
        tool(
            "mitm_status",
            "查看本地 mitmproxy 抓包状态：是否运行、代理地址、Web 界面、已抓 flow 数、CA 证书位置。",
            _schema({}),
            impl.mitm_status,
            read_only=True,
        ),
        tool(
            "mitm_start",
            "启动（或接管）mitmweb 抓包：代理端口默认 8080，Web 界面默认 8081，默认无密码且只监听 127.0.0.1。",
            _schema(
                {
                    "listen_host": _str("代理监听地址", config.DEFAULT_LISTEN_HOST),
                    "listen_port": _int("代理端口", config.DEFAULT_LISTEN_PORT, 1),
                    "web_host": _str("Web 界面监听地址", config.DEFAULT_WEB_HOST),
                    "web_port": _int("Web 界面端口", config.DEFAULT_WEB_PORT, 1),
                    "mode": _str("代理模式，如 upstream:http://127.0.0.1:8888、transparent；默认普通 HTTP 代理"),
                    "password": _str("Web 界面密码；留空则无密码（仅回环地址可无密码）"),
                    "save_stream_file": _str("同时把流量落盘到该 flow 文件"),
                    "open_ui": _bool("启动后是否用默认浏览器打开界面"),
                }
            ),
            impl.mitm_start,
        ),
        tool(
            "mitm_stop",
            "停止由 MCP 启动的 mitmweb（不会动手动启动的实例）。",
            _schema({}),
            impl.mitm_stop,
            destructive=True,
        ),
        tool(
            "mitm_open_ui",
            "在浏览器里打开中文 Web 抓包界面。",
            _schema({}),
            impl.mitm_open_ui,
            read_only=True,
        ),
        tool(
            "flows_list",
            "列出已抓到的请求，可按方法、Host、URL 子串、状态码、最近秒数过滤，按时间倒序。",
            _schema(
                {
                    "method": _str("HTTP 方法，如 GET / POST"),
                    "host": _str("Host 正则，如 example\\.com"),
                    "url_contains": _str("URL 正则，如 /api/login"),
                    "status": _str("状态码：200、2xx、>=400、<500"),
                    "since_seconds": _int("只看最近 N 秒", minimum=1),
                    "limit": _int("最多返回多少条", 50, 1),
                }
            ),
            impl.flows_list,
            read_only=True,
        ),
        tool(
            "flow_get",
            "读取单条 flow 的完整请求/响应：头、正文（auto 解码）、时序；Authorization/Cookie 默认脱敏。",
            _schema(
                {
                    "flow_id": _str("flow id 或前 8 位前缀"),
                    "include_body": _bool("是否读取正文", True),
                    "body_limit": _int("正文最多返回多少字符", config.DEFAULT_BODY_LIMIT, 0),
                    "reveal_secrets": _bool("是否显示 Authorization/Cookie 原文"),
                },
                ("flow_id",),
            ),
            impl.flow_get,
            read_only=True,
        ),
        tool(
            "flow_modify",
            "修改一条 flow 的请求或响应（方法、URL、头、正文、状态码），改完可 flow_replay。",
            _schema(
                {
                    "flow_id": _str("flow id 或前缀"),
                    "request": {
                        "type": "object",
                        "description": "request 字段：method/scheme/host/port/path/http_version/headers/content",
                    },
                    "response": {
                        "type": "object",
                        "description": "response 字段：code/reason/http_version/headers/content",
                    },
                },
                ("flow_id",),
            ),
            impl.flow_modify,
        ),
        tool(
            "flow_replay",
            "重放一条 flow（新请求会标记 is_replay 出现在列表里）。",
            _schema({"flow_id": _str("flow id 或前缀")}, ("flow_id",)),
            impl.flow_replay,
        ),
        tool(
            "flow_revert",
            "撤销对一条 flow 的修改，恢复成原始请求/响应。",
            _schema({"flow_id": _str("flow id 或前缀")}, ("flow_id",)),
            impl.flow_revert,
        ),
        tool(
            "intercept_set",
            "设置拦截规则（mitmproxy filter 语法，如 ~u /api/login、~m POST），命中的请求会挂起等待 flow_action。filter 留空则关闭拦截并放行。",
            _schema(
                {
                    "filter": _str("mitmproxy 过滤表达式；留空关闭拦截"),
                    "resume_pending": _bool("关闭拦截时是否放行已挂起的请求", True),
                }
            ),
            impl.intercept_set,
        ),
        tool(
            "flows_pending",
            "列出被拦截挂起的请求。",
            _schema({"limit": _int("最多返回多少条", 50, 1)}),
            impl.flows_pending,
            read_only=True,
        ),
        tool(
            "flow_action",
            "对挂起的请求放行（resume）或直接断开（kill）。",
            _schema(
                {
                    "flow_id": _str("flow id 或前缀"),
                    "action": {"type": "string", "enum": ["resume", "kill"]},
                },
                ("flow_id", "action"),
            ),
            impl.flow_action,
        ),
        tool(
            "flows_clear",
            "清空 flow 列表，重新开始观察（不影响代理与证书）。",
            _schema({}),
            impl.flows_clear,
            destructive=True,
        ),
        tool(
            "flows_export",
            "导出流量：HAR（浏览器/分析工具可直接打开）或 mitmproxy .flow 文件。",
            _schema(
                {
                    "format": {"type": "string", "enum": ["har", "flow"], "default": "har"},
                    "output_path": _str("相对仓库的导出路径，如 scratch/capture.har"),
                    "method": _str("只导出某个方法"),
                    "host": _str("只导出匹配的 Host（正则）"),
                    "url_contains": _str("只导出 URL 匹配的 flow（正则）"),
                    "status": _str("状态码过滤：200、2xx、>=400"),
                    "max_body": _int("单个正文最多写入多少字节", 8 * 1024 * 1024, 1),
                },
                ("output_path",),
            ),
            impl.flows_export,
        ),
        tool(
            "events_recent",
            "查看 mitmweb 最近的事件/告警日志。",
            _schema({"limit": _int("最多返回多少条", 20, 1)}),
            impl.events_recent,
            read_only=True,
        ),
        tool(
            "ca_info",
            "返回 mitmproxy CA 证书路径与 Windows/Firefox 安装方法。",
            _schema({}),
            impl.ca_info,
            read_only=True,
        ),
    ]
    return {t.name: t for t in tools}


__all__ = ["MitmTools", "Tool", "ToolError", "build_tools", "ca_cert_path"]
