"""mitmweb HTTP API 的薄客户端（只用标准库）。"""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from typing import Any

DEFAULT_TIMEOUT = 15.0


class WebAPIError(RuntimeError):
    """mitmweb 返回错误、不可达，或响应不是预期格式。"""

    def __init__(self, message: str, status: int | None = None, body: str = "") -> None:
        super().__init__(message)
        self.status = status
        self.body = body


class WebAPI:
    def __init__(self, base_url: str, token: str = "", timeout: float = DEFAULT_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.jar = CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )
        self._session_ready = False

    # ---- low level --------------------------------------------------------
    def _xsrf(self) -> str | None:
        for cookie in self.jar:
            if cookie.name == "_mitmproxy_xsrf":
                return cookie.value
        return None

    def _url(self, path: str, query: dict[str, Any] | None = None) -> str:
        params = {
            key: value
            for key, value in (query or {}).items()
            if value is not None and value != ""
        }
        if self.token:
            params.setdefault("token", self.token)
        url = f"{self.base_url}{path}"
        if params:
            url += "?" + urllib.parse.urlencode(params, doseq=True)
        return url

    def request(
        self,
        method: str,
        path: str,
        query: dict[str, Any] | None = None,
        json_body: Any = None,
        *,
        raw: bool = False,
        expect_json: bool = True,
        timeout: float | None = None,
    ) -> Any:
        data = None
        headers = {"Accept": "application/json"}
        if json_body is not None:
            data = json.dumps(json_body, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(
            self._url(path, query), data=data, method=method, headers=headers
        )
        if method.upper() not in ("GET", "HEAD", "OPTIONS"):
            xsrf = self._xsrf()
            if xsrf:
                req.add_header("X-XSRFToken", xsrf)

        try:
            with self.opener.open(req, timeout=timeout or self.timeout) as resp:
                payload = resp.read()
        except urllib.error.HTTPError as exc:
            body = exc.read()[:2000].decode("utf-8", "replace")
            hint = ""
            if exc.code == 403:
                hint = "（mitmweb 启用了密码，请用 MITM_WEB_PASSWORD 或 --web-password 提供 token）"
            raise WebAPIError(
                f"mitmweb 返回 HTTP {exc.code}{hint}: {body}", exc.code, body
            ) from exc
        except urllib.error.URLError as exc:
            raise WebAPIError(
                f"连不上 mitmweb（{self.base_url}）：{exc.reason}"
            ) from exc
        except TimeoutError as exc:
            raise WebAPIError(f"请求 mitmweb 超时（{self.base_url}）") from exc

        if raw:
            return payload
        if not payload:
            return None
        if not expect_json:
            return payload.decode("utf-8", "replace")
        try:
            return json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise WebAPIError(
                f"mitmweb 返回了非 JSON 内容: {payload[:200]!r}"
            ) from exc

    # ---- session ----------------------------------------------------------
    def ensure_session(self) -> None:
        """触发一次 GET，让 tornado 下发 XSRF cookie。"""
        if not self._session_ready:
            self._session_ready = True
            try:
                self.request("GET", "/state")
            except WebAPIError:
                self._session_ready = False
                raise

    # ---- endpoints --------------------------------------------------------
    def state(self) -> dict:
        self.ensure_session()
        return self.request("GET", "/state")

    def probe(self) -> dict | None:
        """不抛异常地探测；返回 /state 或 None。"""
        try:
            return self.request("GET", "/state", timeout=2.0)
        except WebAPIError:
            return None

    def flows(self) -> list[dict]:
        self.ensure_session()
        return self.request("GET", "/flows") or []

    def flow(self, flow_id: str) -> dict:
        self.ensure_session()
        return self.request("GET", f"/flows/{urllib.parse.quote(flow_id)}")

    def content(
        self, flow_id: str, message: str, view: str = "auto", lines: int | None = None
    ) -> dict:
        return self.request(
            "GET",
            f"/flows/{urllib.parse.quote(flow_id)}/{message}/content/"
            f"{urllib.parse.quote(view)}",
            query={"lines": lines},
        )

    def replay(self, flow_id: str) -> Any:
        self.ensure_session()
        return self.request(
            "POST", f"/flows/{urllib.parse.quote(flow_id)}/replay"
        )

    def modify(self, flow_id: str, payload: dict) -> Any:
        self.ensure_session()
        return self.request(
            "PUT", f"/flows/{urllib.parse.quote(flow_id)}", json_body=payload
        )

    def revert(self, flow_id: str) -> Any:
        self.ensure_session()
        return self.request("POST", f"/flows/{urllib.parse.quote(flow_id)}/revert")

    def resume(self, flow_id: str) -> Any:
        self.ensure_session()
        return self.request("POST", f"/flows/{urllib.parse.quote(flow_id)}/resume")

    def kill(self, flow_id: str) -> Any:
        self.ensure_session()
        return self.request("POST", f"/flows/{urllib.parse.quote(flow_id)}/kill")

    def clear(self) -> Any:
        self.ensure_session()
        return self.request("POST", "/clear")

    def options(self) -> dict:
        return self.request("GET", "/options") or {}

    def set_options(self, update: dict) -> Any:
        self.ensure_session()
        return self.request("PUT", "/options", json_body=update)

    def events(self) -> list[dict]:
        return self.request("GET", "/events") or []

    def export_har(
        self,
        method: str = "",
        host: str = "",
        url_contains: str = "",
        status: str = "",
        max_body: int = 8 * 1024 * 1024,
    ) -> bytes:
        return self.request(
            "GET",
            "/flows/export.har",
            query={
                "method": method,
                "host": host,
                "url_contains": url_contains,
                "status": status,
                "max_body": max_body,
            },
            raw=True,
            timeout=120.0,
        )

    def dump_flows(self, flow_filter: str = "") -> bytes:
        # GET = 导出 flow 文件；POST 是导入（会先清空 view），不要混用。
        return self.request(
            "GET",
            "/flows/dump",
            query={"filter": flow_filter},
            raw=True,
            timeout=120.0,
        )


__all__ = ["DEFAULT_TIMEOUT", "WebAPI", "WebAPIError"]
