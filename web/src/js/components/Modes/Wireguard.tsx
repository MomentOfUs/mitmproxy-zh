import * as React from "react";
import { ModeToggle } from "./ModeToggle";
import { useAppDispatch, useAppSelector } from "../../ducks";
import type { WireguardState } from "../../modes/wireguard";
import { getSpec } from "../../modes/wireguard";
import {
    setActive,
    setFilePath,
    setListenHost,
    setListenPort,
} from "../../ducks/modes/wireguard";
import { Popover } from "./Popover";
import ValueEditor from "../editors/ValueEditor";
import type { ServerInfo } from "../../ducks/backendState";
import { ServerStatus } from "./CaptureSetup";

import { t } from "../../l10n/i18n";

export default function Wireguard() {
    const serverState = useAppSelector((state) => state.modes.wireguard);
    const backendState = useAppSelector((state) => state.backendState.servers);

    const servers = serverState.map((server) => {
        return (
            <WireGuardRow
                key={server.ui_id}
                server={server}
                backendState={backendState[getSpec(server)]}
            />
        );
    });

    return (
        <div>
            <h4 className="mode-title">{t("WireGuard Server")}</h4>
            <p className="mode-description">
                {t("Start a WireGuard™ server and connect an external device for transparent proxying.")}</p>
            {servers}
        </div>
    );
}

function WireGuardRow({
    server,
    backendState,
}: {
    server: WireguardState;
    backendState?: ServerInfo;
}) {
    const dispatch = useAppDispatch();

    const error = server.error || backendState?.last_exception || undefined;

    return (
        <div>
            <ModeToggle
                value={server.active}
                label={t("Run WireGuard Server")}
                onChange={() =>
                    dispatch(setActive({ server, value: !server.active }))
                }
            >
                <Popover icon="settings">
                    <h4>{t("Advanced Configuration")}</h4>
                    <p>{t("Listen Host")}</p>
                    <ValueEditor
                        className="mode-input"
                        content={server.listen_host || ""}
                        placeholder={t("(all interfaces)")}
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
                        placeholder="51820"
                        onEditDone={(port) =>
                            dispatch(
                                setListenPort({
                                    server,
                                    value: parseInt(port),
                                }),
                            )
                        }
                    />
                    <p>{t("Configuration File")}</p>
                    <ValueEditor
                        className="mode-input"
                        content={server.file_path || ""}
                        placeholder={t("~/.mitmproxy/wireguard.conf")}
                        onEditDone={(path) =>
                            dispatch(setFilePath({ server, value: path }))
                        }
                    />
                </Popover>
            </ModeToggle>
            <ServerStatus error={error} backendState={backendState} />
        </div>
    );
}
