import * as React from "react";
import { ConnectionState } from "../../ducks/connection";
import { useAppSelector } from "../../ducks";
import { assertNever } from "../../utils";

import { t } from "../../l10n/i18n";

export default React.memo(
    function ConnectionIndicator(): React.ReactElement<any> {
        const connState = useAppSelector((state) => state.connection.state);
        const message = useAppSelector((state) => state.connection.message);

        switch (connState) {
            case ConnectionState.INIT:
                return (
                    <span className="connection-indicator init">
                        {t("connecting…")}</span>
                );
            case ConnectionState.FETCHING:
                return (
                    <span className="connection-indicator fetching">
                        {t("fetching data…")}</span>
                );
            case ConnectionState.ESTABLISHED:
                return (
                    <span className="connection-indicator established">
                        {t("connected")}</span>
                );
            case ConnectionState.ERROR:
                return (
                    <span
                        className="connection-indicator error"
                        title={message}
                    >
                        {t("connection lost")}</span>
                );
            /* istanbul ignore next @preserve */
            default:
                assertNever(connState);
        }
    },
);
