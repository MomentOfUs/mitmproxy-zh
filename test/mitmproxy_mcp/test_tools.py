from __future__ import annotations

import json
from pathlib import Path

import pytest

from mitmproxy_mcp import tools
from mitmproxy_mcp.tools import ToolError


def _flow(
    index: int,
    *,
    method: str = "GET",
    host: str = "example.com",
    path: str = "/api",
    status: int = 200,
    timestamp: float = 1000.0,
    intercepted: bool = False,
) -> dict:
    return {
        "id": f"{index:08x}" + "0" * 16,
        "intercepted": intercepted,
        "is_replay": False,
        "type": "http",
        "request": {
            "method": method,
            "scheme": "https",
            "host": host,
            "port": 443,
            "path": path,
            "http_version": "HTTP/1.1",
            "headers": [("host", host), ("authorization", "Bearer secret")],
            "contentLength": 12,
            "timestamp_start": timestamp,
            "timestamp_end": timestamp + 0.05,
        },
        "response": {
            "status_code": status,
            "reason": "OK",
            "headers": [("content-type", "application/json"), ("set-cookie", "sid=1")],
            "contentLength": 30,
            "timestamp_start": timestamp + 0.01,
            "timestamp_end": timestamp + 0.05,
        },
        "error": None,
    }


class FakeAPI:
    def __init__(self, flows: list[dict] | None = None) -> None:
        self._flows = flows or []
        self.calls: list[tuple] = []
        self.options: list[dict] = []
        self.har_kwargs: dict | None = None
        self.dump_filter: str | None = None

    def probe(self):
        return {"view": len(self._flows), "servers": {"regular": ["*:8080"]}}

    def flows(self):
        return self._flows

    def flow(self, flow_id: str):
        return next(f for f in self._flows if f["id"] == flow_id)

    def content(self, flow_id, message, view="auto", lines=None):
        return {"text": f"{message}-body", "view_name": "raw"}

    def replay(self, flow_id):
        self.calls.append(("replay", flow_id))

    def modify(self, flow_id, payload):
        self.calls.append(("modify", flow_id, payload))

    def revert(self, flow_id):
        self.calls.append(("revert", flow_id))

    def resume(self, flow_id):
        self.calls.append(("resume", flow_id))

    def kill(self, flow_id):
        self.calls.append(("kill", flow_id))

    def clear(self):
        self.calls.append(("clear",))

    def set_options(self, update):
        self.options.append(update)

    def export_har(self, **kwargs):
        self.har_kwargs = kwargs
        return json.dumps({"log": {"version": "1.2", "entries": []}}).encode()

    def dump_flows(self, flow_filter=""):
        self.dump_filter = flow_filter
        return b"flow-file"


def _impl(tmp_path: Path, flows: list[dict] | None = None) -> tuple[tools.MitmTools, FakeAPI]:
    impl = tools.MitmTools(repo_root=tmp_path)
    api = FakeAPI(flows)
    impl._api = lambda: api  # type: ignore[method-assign]
    return impl, api


def test_flows_list_filters_and_sorts(tmp_path: Path):
    impl, _ = _impl(
        tmp_path,
        [
            _flow(1, path="/old", timestamp=100),
            _flow(2, method="POST", path="/new", status=500, timestamp=300),
            _flow(3, path="/newer", timestamp=200),
        ],
    )
    text, data = impl.flows_list({"method": "GET", "limit": 2})
    assert data["total"] == 2
    assert [f["id"] for f in data["flows"]] == [
        "00000003" + "0" * 16,
        "00000001" + "0" * 16,
    ]
    assert "共 2 条匹配" in text


def test_flows_list_status_filter(tmp_path: Path):
    impl, _ = _impl(tmp_path, [_flow(1, status=200), _flow(2, status=404)])
    _, data = impl.flows_list({"status": "4xx"})
    assert data["total"] == 1
    assert data["flows"][0]["status"] == "404"


def test_flow_get_masks_secrets_by_default(tmp_path: Path):
    impl, _ = _impl(tmp_path, [_flow(1)])
    text, data = impl.flow_get({"flow_id": "00000001"})
    assert "request-body" in text and "response-body" in text
    assert ("authorization", "***") in data["request_headers"]
    assert ("set-cookie", "***") in data["response_headers"]
    assert "Bearer secret" not in text


def test_flow_get_reveal_secrets(tmp_path: Path):
    impl, _ = _impl(tmp_path, [_flow(1)])
    _, data = impl.flow_get({"flow_id": "00000001", "reveal_secrets": True})
    assert ("authorization", "Bearer secret") in data["request_headers"]


def test_resolve_flow_id_ambiguous(tmp_path: Path):
    impl, _ = _impl(tmp_path, [_flow(1), _flow(2)])
    with pytest.raises(ToolError, match="匹配到"):
        impl.flow_get({"flow_id": "0000000"})


def test_resolve_flow_id_missing(tmp_path: Path):
    impl, _ = _impl(tmp_path, [_flow(1)])
    with pytest.raises(ToolError, match="找不到"):
        impl.flow_get({"flow_id": "deadbeef"})


def test_flow_modify_normalizes_headers_and_requires_payload(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1)])
    _, data = impl.flow_modify(
        {"flow_id": "00000001", "request": {"headers": {"X-Test": "1"}, "content": "abc"}}
    )
    payload = api.calls[-1][2]
    assert payload["request"]["headers"] == [["X-Test", "1"]] or payload["request"][
        "headers"
    ] == [("X-Test", "1")]
    assert data["changed"] == ["request"]
    with pytest.raises(ToolError, match="至少给一个"):
        impl.flow_modify({"flow_id": "00000001"})


def test_flow_replay_and_revert(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1)])
    impl.flow_replay({"flow_id": "00000001"})
    impl.flow_revert({"flow_id": "00000001"})
    assert [call[0] for call in api.calls] == ["replay", "revert"]


def test_intercept_set_toggles_and_resumes(tmp_path: Path):
    impl, api = _impl(
        tmp_path, [_flow(1, intercepted=True), _flow(2, intercepted=False)]
    )
    text, data = impl.intercept_set({"filter": "~u example"})
    assert api.options == [{"intercept": "~u example"}]
    assert data["resumed"] == 0

    text, data = impl.intercept_set({"filter": ""})
    assert api.options[-1] == {"intercept": ""}
    assert data["resumed"] == 1
    assert ("resume", "00000001" + "0" * 16) in api.calls
    assert "已关闭拦截" in text


def test_flows_pending_and_action(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1, intercepted=True), _flow(2)])
    _, data = impl.flows_pending({})
    assert data["total"] == 1
    impl.flow_action({"flow_id": "00000001", "action": "kill"})
    assert ("kill", "00000001" + "0" * 16) in api.calls
    with pytest.raises(ToolError, match="resume 或 kill"):
        impl.flow_action({"flow_id": "00000001", "action": "drop"})


def test_flows_clear(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1)])
    impl.flows_clear({})
    assert ("clear",) in api.calls


def test_flows_export_har(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1)])
    text, data = impl.flows_export(
        {"format": "har", "output_path": "out/capture.har", "host": "example"}
    )
    path = tmp_path / "out" / "capture.har"
    assert path.is_file()
    assert path.read_bytes().startswith(b'{"log"')
    assert api.har_kwargs["host"] == "example"
    assert data["path"].endswith("capture.har")


def test_flows_export_flow_file(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1)])
    impl.flows_export(
        {"format": "flow", "output_path": "out/capture.flow", "url_contains": "example"}
    )
    assert api.dump_filter == "~u example"
    assert (tmp_path / "out" / "capture.flow").read_bytes() == b"flow-file"


def test_flows_export_rejects_unknown_format(tmp_path: Path):
    impl, _ = _impl(tmp_path, [_flow(1)])
    with pytest.raises(ToolError, match="format"):
        impl.flows_export({"format": "curl", "output_path": "x.har"})


def test_events_recent(tmp_path: Path):
    impl, api = _impl(tmp_path, [_flow(1)])
    api.events = lambda: [{"level": "info", "message": "hello"}]  # type: ignore[attr-defined]
    text, data = impl.events_recent({"limit": 5})
    assert data == {"count": 1}
    assert "hello" in text


def test_build_tools_exposes_sixteen_tools(tmp_path: Path):
    built = tools.build_tools(repo_root=tmp_path)
    assert len(built) == 16
    assert "mitm_start" in built
    assert built["flows_list"].read_only is True
