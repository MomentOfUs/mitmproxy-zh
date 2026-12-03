"""管理 mitmweb-zh 子进程：启动、健康检查、接管、停止。

MCP server 自己保持极轻；真正的抓包在独立的 mitmweb 进程里。
这样 DSH 重启不会中断抓包，中文 Web UI 也能独立打开。
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
from dataclasses import asdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mitmproxy_mcp import config
from mitmproxy_mcp.webapi import WebAPI
from mitmproxy_mcp.webapi import WebAPIError


class LauncherError(RuntimeError):
    pass


@dataclass
class Instance:
    pid: int
    listen_host: str
    listen_port: int
    web_host: str
    web_port: int
    web_url: str
    proxy_url: str
    exe: str
    started_at: float
    log_path: str
    has_password: bool = False

    @classmethod
    def from_dict(cls, data: dict) -> Instance:
        return cls(**data)


def instance_file() -> Path:
    return config.state_dir() / "instance.json"


def read_instance() -> Instance | None:
    path = instance_file()
    if not path.is_file():
        return None
    try:
        return Instance.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return None


def write_instance(instance: Instance) -> None:
    config.ensure_state_dir()
    tmp = instance_file().with_suffix(".tmp")
    tmp.write_text(
        json.dumps(asdict(instance), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    os.replace(tmp, instance_file())


def clear_instance() -> None:
    instance_file().unlink(missing_ok=True)


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes

        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)  # QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            return code.value == 259  # STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except (OSError, ProcessLookupError):
        return False
    return True


def process_image(pid: int) -> str:
    """返回进程可执行文件路径；拿不到时返回空串。"""
    if os.name != "nt" or pid <= 0:
        return ""
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.windll.kernel32
    handle = kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return ""
    try:
        buf = ctypes.create_unicode_buffer(32768)
        size = wintypes.DWORD(len(buf))
        if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
            return buf.value
        return ""
    finally:
        kernel32.CloseHandle(handle)


def looks_like_mitmweb(pid: int) -> bool:
    image = process_image(pid).lower()
    return "mitmweb" in image


def is_loopback(host: str) -> bool:
    return host in ("127.0.0.1", "localhost", "::1", "")


def port_open(host: str, port: int, timeout: float = 0.2) -> bool:
    try:
        with socket.create_connection((host or "127.0.0.1", port), timeout=timeout):
            return True
    except OSError:
        return False


def resolve_mitmweb(explicit: str | None = None) -> str:
    """按优先级找到 mitmweb 可执行文件。"""
    candidates: list[str] = []
    if explicit:
        candidates.append(explicit)
    env = os.environ.get("MITM_WEB_EXE")
    if env:
        candidates.append(env)
    if getattr(sys, "frozen", False):
        candidates.append(str(Path(sys.executable).with_name("mitmweb-zh.exe")))
        candidates.append(str(Path(sys.executable).with_name("mitmweb.exe")))
    repo = Path(__file__).resolve().parent.parent
    candidates.extend(
        [
            str(repo / ".venv" / "Scripts" / "mitmweb.exe"),
            str(repo / ".venv" / "bin" / "mitmweb"),
        ]
    )
    which = shutil.which("mitmweb")
    if which:
        candidates.append(which)

    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return candidate
    raise LauncherError(
        "找不到 mitmweb 可执行文件。请用 --mitmweb-exe 指定，"
        "或设置 MITM_WEB_EXE，或把 mitmweb-zh.exe 放到本程序同目录。"
    )


def build_command(
    exe: str,
    listen_host: str,
    listen_port: int,
    web_host: str,
    web_port: int,
    mode: str = "",
    password: str = "",
    save_stream_file: str = "",
) -> list[str]:
    cmd = [
        exe,
        "--set",
        "web_open_browser=false",
        "--listen-host",
        listen_host,
        "--listen-port",
        str(listen_port),
        "--web-host",
        web_host,
        "--web-port",
        str(web_port),
    ]
    if password:
        cmd += ["--set", "web_no_auth=false", "--set", f"web_password={password}"]
    if mode and mode != "regular":
        cmd += ["--mode", mode]
    if save_stream_file:
        cmd += ["--set", f"save_stream_file={save_stream_file}"]
    return cmd


def _spawn(cmd: list[str], log_path: Path) -> subprocess.Popen:
    flags = 0
    if os.name == "nt":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "ab") as log:
        return subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=flags,
            close_fds=True,
        )


def tail_log(path: Path, limit: int = 2000) -> str:
    try:
        data = path.read_bytes()
    except OSError:
        return ""
    return data[-limit:].decode("utf-8", "replace")


def _wait_ready(web_url: str, token: str, timeout: float) -> dict | None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        state = WebAPI(web_url, token).probe()
        if state:
            return state
        time.sleep(0.4)
    return None


def start(
    listen_host: str = config.DEFAULT_LISTEN_HOST,
    listen_port: int = config.DEFAULT_LISTEN_PORT,
    web_host: str = config.DEFAULT_WEB_HOST,
    web_port: int = config.DEFAULT_WEB_PORT,
    mode: str = "",
    password: str = "",
    save_stream_file: str = "",
    mitmweb_exe: str | None = None,
    timeout: float = config.STARTUP_TIMEOUT,
) -> tuple[Instance, bool, dict | None]:
    """启动（或接管）一个 mitmweb。

    返回 (实例, 是否接管已有实例, /state)。
    """
    web_url = f"http://{web_host}:{web_port}"

    existing = read_instance()
    if existing and existing.web_port == web_port and pid_alive(existing.pid):
        state = _wait_ready(web_url, password, 1.0)
        if state:
            return existing, True, state
        if looks_like_mitmweb(existing.pid):
            # 进程在但不响应，先停掉再重启。
            stop()

    # 端口上已经有别的 mitmweb？直接接管，不重复启动。
    if port_open(web_host, web_port):
        state = WebAPI(web_url, password).probe()
        if state is not None:
            instance = Instance(
                pid=0,
                listen_host=listen_host,
                listen_port=listen_port,
                web_host=web_host,
                web_port=web_port,
                web_url=web_url,
                proxy_url=f"http://{listen_host}:{listen_port}",
                exe="",
                started_at=time.time(),
                log_path="",
                has_password=bool(password),
            )
            return instance, True, state
        raise LauncherError(f"Web 端口 {web_host}:{web_port} 已被其他程序占用。")

    if port_open(listen_host, listen_port):
        raise LauncherError(f"代理端口 {listen_host}:{listen_port} 已被其他程序占用。")

    exe = resolve_mitmweb(mitmweb_exe)
    log_path = config.ensure_state_dir() / "mitmweb.log"
    cmd = build_command(
        exe, listen_host, listen_port, web_host, web_port, mode, password, save_stream_file
    )
    proc = _spawn(cmd, log_path)

    state = _wait_ready(web_url, password, timeout)
    if state is None:
        try:
            proc.terminate()
        except OSError:
            pass
        raise LauncherError(
            "mitmweb 启动后没有响应。日志尾部：\n" + tail_log(log_path)
        )

    instance = Instance(
        pid=proc.pid,
        listen_host=listen_host,
        listen_port=listen_port,
        web_host=web_host,
        web_port=web_port,
        web_url=web_url,
        proxy_url=f"http://{listen_host}:{listen_port}",
        exe=exe,
        started_at=time.time(),
        log_path=str(log_path),
        has_password=bool(password),
    )
    write_instance(instance)
    return instance, False, state


def stop() -> bool:
    """停掉由 MCP 启动的实例；不是自己启动的不动。"""
    instance = read_instance()
    if not instance:
        return False
    if instance.pid > 0 and pid_alive(instance.pid):
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(instance.pid), "/T", "/F"],
                capture_output=True,
                check=False,
            )
        else:
            try:
                os.kill(instance.pid, 15)
            except OSError:
                pass
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and pid_alive(instance.pid):
            time.sleep(0.2)
    clear_instance()
    return True


def status() -> dict[str, Any]:
    """给 mitm_status 用的聚合状态。"""
    instance = read_instance()
    owned = bool(instance and instance.pid > 0 and pid_alive(instance.pid))
    if instance:
        api = WebAPI(instance.web_url)
        state = api.probe()
        return {
            "running": state is not None,
            "owned": owned,
            "pid": instance.pid,
            "web_url": instance.web_url,
            "proxy_url": instance.proxy_url,
            "log_path": instance.log_path,
            "state": state,
        }

    # 没有 pid 文件时，退回到默认地址探测（兼容手动启动的 mitmweb）。
    state = WebAPI(config.DEFAULT_WEB_URL).probe()
    return {
        "running": state is not None,
        "owned": False,
        "pid": 0,
        "web_url": config.DEFAULT_WEB_URL,
        "proxy_url": f"http://{config.DEFAULT_LISTEN_HOST}:{config.DEFAULT_LISTEN_PORT}",
        "log_path": "",
        "state": state,
    }


__all__ = [
    "Instance",
    "LauncherError",
    "build_command",
    "clear_instance",
    "instance_file",
    "is_loopback",
    "pid_alive",
    "port_open",
    "read_instance",
    "resolve_mitmweb",
    "start",
    "status",
    "stop",
    "tail_log",
]
