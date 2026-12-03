"""最小可用的 MCP server 协议层（stdio, 换行分隔的 JSON-RPC 2.0）。

只实现 DSH 需要的子集：initialize / notifications/initialized / ping /
tools/list / tools/call。没有 resources 与 prompts。

为什么要手写：这个包不能带第三方依赖（要打成小 exe），而 MCP 的 stdio
传输就是一行一个 JSON 对象，工具子集足够小，用官方 `mcp` 客户端做兼容性
测试即可覆盖风险。
"""

from __future__ import annotations

import json
import logging
import sys
from collections.abc import Callable
from typing import Any
from typing import IO

logger = logging.getLogger(__name__)

JSONRPC_VERSION = "2.0"

#: 从新到旧。客户端请求的版本在列表里就原样返回，否则返回最新支持版本。
SUPPORTED_PROTOCOL_VERSIONS = (
    "2025-06-18",
    "2025-03-26",
    "2024-11-05",
)

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603


class RPCError(Exception):
    def __init__(self, code: int, message: str, data: Any = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


def negotiate_protocol(requested: str | None) -> str:
    if requested in SUPPORTED_PROTOCOL_VERSIONS:
        return requested
    return SUPPORTED_PROTOCOL_VERSIONS[0]


def _error(msg_id: Any, code: int, message: str, data: Any = None) -> dict:
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": JSONRPC_VERSION, "id": msg_id, "error": err}


class MCPServer:
    """把一个工具注册表包装成可读写的 JSON-RPC 循环。"""

    def __init__(
        self,
        tools: dict[str, Any],
        server_name: str,
        server_version: str,
        instructions: str = "",
    ) -> None:
        self.tools = tools
        self.server_name = server_name
        self.server_version = server_version
        self.instructions = instructions

    # ---- protocol surface -------------------------------------------------
    def tool_specs(self) -> list[dict]:
        return [tool.spec() for tool in self.tools.values()]

    def handle(self, message: Any) -> dict | None:
        if not isinstance(message, dict):
            return _error(None, INVALID_REQUEST, "JSON-RPC message must be an object")

        method = message.get("method")
        is_notification = "id" not in message
        msg_id = message.get("id")

        try:
            if method == "initialize":
                result = self._initialize(message.get("params") or {})
            elif method in ("notifications/initialized", "notifications/cancelled"):
                return None
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": self.tool_specs()}
            elif method == "tools/call":
                result = self._call_tool(message.get("params") or {})
            elif method == "resources/list":
                result = {"resources": []}
            elif method == "resources/templates/list":
                result = {"resourceTemplates": []}
            elif method == "prompts/list":
                result = {"prompts": []}
            else:
                raise RPCError(METHOD_NOT_FOUND, f"Method not found: {method}")
        except RPCError as exc:
            if is_notification:
                return None
            return _error(msg_id, exc.code, exc.message, exc.data)
        except Exception as exc:  # noqa: BLE001 - protocol boundary
            logger.exception("MCP handler failed")
            if is_notification:
                return None
            return _error(msg_id, INTERNAL_ERROR, str(exc))

        if is_notification:
            return None
        return {"jsonrpc": JSONRPC_VERSION, "id": msg_id, "result": result}

    def _initialize(self, params: dict) -> dict:
        requested = params.get("protocolVersion")
        result: dict[str, Any] = {
            "protocolVersion": negotiate_protocol(requested),
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": self.server_name, "version": self.server_version},
        }
        if self.instructions:
            result["instructions"] = self.instructions
        return result

    def _call_tool(self, params: dict) -> dict:
        name = params.get("name")
        if not isinstance(name, str) or name not in self.tools:
            raise RPCError(INVALID_PARAMS, f"Unknown tool: {name!r}")
        arguments = params.get("arguments") or {}
        if not isinstance(arguments, dict):
            raise RPCError(INVALID_PARAMS, "tool arguments must be an object")

        tool = self.tools[name]
        try:
            text, structured = tool.handler(arguments)
        except Exception as exc:  # noqa: BLE001 - tool failures are data
            logger.warning("tool %s failed: %s", name, exc, exc_info=True)
            return {
                "content": [{"type": "text", "text": f"工具执行失败：{exc}"}],
                "structuredContent": {"ok": False, "error": str(exc)},
                "isError": True,
            }
        return {
            "content": [{"type": "text", "text": text}],
            "structuredContent": structured,
            "isError": False,
        }

    # ---- io ---------------------------------------------------------------
    def serve(self, stdin: IO[str] | None = None, stdout: IO[str] | None = None) -> None:
        stdin = stdin or sys.stdin
        stdout = stdout or sys.stdout
        for line in stdin:
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError as exc:
                self._write(
                    stdout, _error(None, PARSE_ERROR, f"Invalid JSON: {exc}")
                )
                continue
            response = self.handle(message)
            if response is not None:
                self._write(stdout, response)

    @staticmethod
    def _write(stdout: IO[str], payload: dict) -> None:
        stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
        stdout.flush()


def run_stdio(
    tools: dict[str, Any],
    server_name: str,
    server_version: str,
    instructions: str = "",
) -> None:
    server = MCPServer(tools, server_name, server_version, instructions)
    server.serve()


__all__ = [
    "MCPServer",
    "RPCError",
    "SUPPORTED_PROTOCOL_VERSIONS",
    "negotiate_protocol",
    "run_stdio",
]
