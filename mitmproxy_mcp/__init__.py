"""mitmproxy-zh 的 MCP server：把中文 mitmweb 的抓包能力暴露给 DeepSeek Harness。

这个包刻意不 import mitmproxy：它只通过 mitmweb 的 HTTP API 工作，
因此可以单独打成很小的 exe，也不需要 PyInstaller 的 mitmproxy hooks。
"""

__version__ = "0.1.0"
