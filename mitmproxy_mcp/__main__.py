"""命令行入口：``mitmproxy-zh-mcp``（stdio MCP server）。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from mitmproxy_mcp import __version__
from mitmproxy_mcp import config
from mitmproxy_mcp.protocol import run_stdio
from mitmproxy_mcp.tools import build_tools

INSTRUCTIONS = """\
本服务让 agent 直接操作本机的 mitmproxy 中文抓包工具。

典型流程：
1. mitm_start 启动抓包（默认代理 127.0.0.1:8080，Web 界面 127.0.0.1:8081）。
2. 把被测客户端/浏览器的 HTTP 与 HTTPS 代理指向 8080，并信任 ca_info 给出的 CA 证书。
3. flows_list 找到请求 → flow_get 看完整请求/响应（Authorization/Cookie 默认脱敏）。
4. 需要改包用 flow_modify + flow_replay；需要拦截用 intercept_set，
   再用 flows_pending / flow_action 放行或断开。
5. 交付证据用 flows_export 导出 HAR 或 .flow 文件。

注意：只监听回环地址；不要抓取与任务无关的敏感流量。\
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mitmproxy-zh-mcp",
        description="mitmproxy-zh 的 MCP server（stdio）",
    )
    parser.add_argument(
        "--web-url",
        default=os.environ.get("MITM_WEB_URL", config.DEFAULT_WEB_URL),
        help="mitmweb 地址（默认 %(default)s）",
    )
    parser.add_argument(
        "--web-password",
        default=os.environ.get("MITM_WEB_PASSWORD", ""),
        help="mitmweb 的 web_password；留空表示无密码",
    )
    parser.add_argument(
        "--mitmweb-exe",
        default=os.environ.get("MITM_WEB_EXE", ""),
        help="mitmweb 可执行文件；默认自动查找",
    )
    parser.add_argument(
        "--repo-root",
        default="",
        help="导出文件的相对根目录（默认当前工作目录）",
    )
    parser.add_argument("--log-level", default="INFO")
    parser.add_argument("--version", action="version", version=__version__)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        stream=sys.stderr,
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    # Windows 控制台默认 GBK；协议与工具输出都统一成 UTF-8。
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    repo_root = Path(args.repo_root).resolve() if args.repo_root else Path.cwd()
    tools = build_tools(
        web_url=args.web_url,
        web_password=args.web_password,
        mitmweb_exe=args.mitmweb_exe or None,
        repo_root=repo_root,
    )
    run_stdio(tools, "mitmproxy", __version__, INSTRUCTIONS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
