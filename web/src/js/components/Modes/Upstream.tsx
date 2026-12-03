import * as React from "react";
import { useAppDispatch, useAppSelector } from "../../ducks";
import type { UpstreamState } from "../../modes/upstream";
import { getSpec } from "../../modes/upstream";
import type { ServerInfo } from "../../ducks/backendState";
import {
    setDestination,
    setActive,
    setListenHost,
    setListenPort,
} from "../../ducks/modes/upstream";
import ValueEditor from "../editors/ValueEditor";
import { ServerStatus } from "./CaptureSetup";
import { ModeToggle } from "./ModeToggle";
import { Popover } from "./Popover";

import { t } from "../../l10n/i18n";

export default function Upstream() {
    const serverState = useAppSelector((state) => state.modes.upstream);
    const backendState = useAppSelector((state) => state.backendState.servers);

    const servers = serverState.map((server) => {
        return (
            <UpstreamRow
                key={server.ui_id}
                server={server}
                backendState={backendState[getSpec(server)]}
            />
        );
    });

    return (
        <div>
            <h4 className="mode-title">
                {t("Explicit HTTP(S) Proxy (With Upstream Proxy)")}</h4>
            <p className="mode-description">
                {t("All requests are forwarded to a second HTTP(S) proxy server.")}</p>
            {servers}
        </div>
    );
}

function UpstreamRow({
    server,
    backendState,
}: {
    server: UpstreamState;
    backendState?: ServerInfo;
}) {
    const dispatch = useAppDispatch();

    const error = server.error || backendState?.last_exception || undefined;

    return (
        <div>
            <ModeToggle
                value={server.active}
                label={t("Run HTTP/S Proxy and forward requests to")}
                onChange={() => {
                    dispatch(setActive({ server, value: !server.active }));
                }}
            >
                <ValueEditor
                    className="mode-upstream-input"
                    content={server.destination?.toString() || ""}
                    onEditDone={(value) =>
                        dispatch(setDestination({ server, value }))
                    }
                    placeholder={t("http://example.com:8080")}
                />
                <Popover icon="settings">
                    <h4>{t("Advanced Configuration")}</h4>
                    <p>{t("Listen Host")}</p>
                    <ValueEditor
                        className="mode-input"
                        content={server.listen_host || ""}
                        onEditDone={(host) =>
                            dispatch(setListenHost({ server, value: host }))
                        }
                    />

                    <p>{t("Listen Port")}</p>
                    <ValueEditor
                        className="mode-input"
                        content={
                            server.listen_port
                                ? server.listen_port.toString()
                                : ""
                        }
                        placeholder="8080"
                        onEditDone={(port) =>
                            dispatch(
                                setListenPort({
                                    server,
                                    value: parseInt(port),
                                }),
                            )
                        }
                    />
                </Popover>
            </ModeToggle>
            <ServerStatus error={error} backendState={backendState} />
        </div>
    );
}
