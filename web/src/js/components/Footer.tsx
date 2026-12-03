import * as React from "react";
import { formatSize } from "../utils";
import HideInStatic from "../components/common/HideInStatic";
import { useAppSelector } from "../ducks";
import Badge from "./common/Badge";

import { t } from "../l10n/i18n";

type FooterBadgeProps = Omit<
    React.ComponentProps<typeof Badge>,
    "className"
> & {
    variant: "neutral" | "info" | "success" | "danger";
};

function FooterBadge({ variant, ...props }: FooterBadgeProps) {
    return (
        <Badge {...props} className={`footer-badge footer-badge-${variant}`} />
    );
}

export default function Footer() {
    const version = useAppSelector((state) => state.backendState.version);
    const {
        mode,
        intercept,
        showhost,
        upstream_cert,
        rawtcp,
        http2,
        websocket,
        anticache,
        anticomp,
        stickyauth,
        stickycookie,
        stream_large_bodies,
        listen_host,
        listen_port,
        server,
        ssl_insecure,
    } = useAppSelector((state) => state.options);

    const selectedFlowsLength = useAppSelector(
        (state) => state.flows.selected.length,
    );
    const totalFlowsLength = useAppSelector((state) => state.flows.list.length);

    return (
        <footer>
            {mode && (mode.length !== 1 || mode[0] !== "regular") && (
                <FooterBadge variant="success">{mode.join(",")}</FooterBadge>
            )}
            {intercept && (
                <FooterBadge variant="success">
                    {t("Intercept:")}{intercept}
                </FooterBadge>
            )}
            {ssl_insecure && (
                <FooterBadge variant="danger">{t("ssl_insecure")}</FooterBadge>
            )}
            {showhost && <FooterBadge variant="success">{t("showhost")}</FooterBadge>}
            {!upstream_cert && (
                <FooterBadge variant="success">{t("no-upstream-cert")}</FooterBadge>
            )}
            {!rawtcp && <FooterBadge variant="success">{t("no-raw-tcp")}</FooterBadge>}
            {!http2 && <FooterBadge variant="success">{t("no-http2")}</FooterBadge>}
            {!websocket && (
                <FooterBadge variant="success">{t("no-websocket")}</FooterBadge>
            )}
            {anticache && (
                <FooterBadge variant="success">{t("anticache")}</FooterBadge>
            )}
            {anticomp && <FooterBadge variant="success">{t("anticomp")}</FooterBadge>}
            {stickyauth && (
                <FooterBadge variant="success">
                    {t("stickyauth:")}{stickyauth}
                </FooterBadge>
            )}
            {stickycookie && (
                <FooterBadge variant="success">
                    {t("stickycookie:")}{stickycookie}
                </FooterBadge>
            )}
            {stream_large_bodies && (
                <FooterBadge variant="success">
                    {t("stream:")}{formatSize(stream_large_bodies)}
                </FooterBadge>
            )}
            {totalFlowsLength > 0 && (
                <FooterBadge variant="neutral">
                    {t("已选中 {selected} / {total} 条流量", {
                        selected: selectedFlowsLength,
                        total: totalFlowsLength,
                    })}
                </FooterBadge>
            )}
            <div className="footer-meta">
                <HideInStatic>
                    {server && (
                        <FooterBadge
                            variant="info"
                            title={t("HTTP Proxy Server Address")}
                        >
                            {listen_host || "*"}:{listen_port || 8080}
                        </FooterBadge>
                    )}
                </HideInStatic>
                <FooterBadge variant="neutral" title={t("Mitmproxy Version")}>
                    mitmproxy {version}
                </FooterBadge>
            </div>
        </footer>
    );
}
