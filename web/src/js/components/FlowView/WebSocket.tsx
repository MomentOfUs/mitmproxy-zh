import type { HTTPFlow, WebSocketData } from "../../flow";
import * as React from "react";
import { formatTimeStamp } from "../../utils";
import Messages from "./Messages";
import Icon from "../common/Icon";

import { t } from "../../l10n/i18n";

export default function WebSocket({
    flow,
}: {
    flow: HTTPFlow & { websocket: WebSocketData };
}) {
    return (
        <section className="websocket">
            <h4>{t("WebSocket")}</h4>
            <Messages
                flow={flow}
                messages_meta={flow.websocket.messages_meta}
            />
            <CloseSummary websocket={flow.websocket} />
        </section>
    );
}
WebSocket.displayName = "WebSocket";

function CloseSummary({ websocket }: { websocket: WebSocketData }) {
    if (!websocket.timestamp_end) return null;
    const reason = websocket.close_reason ? `(${websocket.close_reason})` : "";
    return (
        <div>
            <Icon name="close" className="text-muted" />
            {" "}
            {websocket.closed_by_client ? "客户端" : "服务器"}关闭，关闭码{" "}
            {websocket.close_code} {reason}。
            <small className="float-right">
                {formatTimeStamp(websocket.timestamp_end)}
            </small>
        </div>
    );
}
