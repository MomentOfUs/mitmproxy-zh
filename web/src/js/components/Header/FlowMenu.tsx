import * as React from "react";
import Button from "../common/Button";
import {
    canReplay,
    canResumeOrKill,
    canRevert,
    MessageUtils,
} from "../../flow/utils";
import HideInStatic from "../common/HideInStatic";
import { useAppDispatch, useAppSelector } from "../../ducks";
import {
    duplicate as duplicateFlows,
    kill as killFlows,
    remove as removeFlows,
    replay as replayFlows,
    resume as resumeFlows,
    revert as revertFlows,
    mark as markFlows,
} from "../../ducks/flows";
import Dropdown, { MenuItem } from "../common/Dropdown";
import { copy } from "../../flow/export";
import type { Flow } from "../../flow";

import type { JSX } from "react";

import { t } from "../../l10n/i18n";

FlowMenu.title = t("Flow");

export default function FlowMenu(): JSX.Element {
    const dispatch = useAppDispatch();

    const selectedFlows = useAppSelector((state) => state.flows.selected);
    const flow = selectedFlows[0];

    const canResumeOrKillAny = selectedFlows.some(canResumeOrKill);

    if (selectedFlows.length === 0) return <div />;
    return (
        <div className="flow-menu">
            <HideInStatic>
                <div className="menu-group">
                    <div className="menu-content">
                        <Button
                            title={t("[r]eplay flow")}
                            icon="replay"
                            iconClassName="text-primary"
                            onClick={() => dispatch(replayFlows(selectedFlows))}
                            disabled={!selectedFlows.some(canReplay)}
                        >
                            {t("Replay")}</Button>
                        <Button
                            title={t("[D]uplicate flow")}
                            icon="duplicate"
                            iconClassName="text-info"
                            onClick={() =>
                                dispatch(duplicateFlows(selectedFlows))
                            }
                        >
                            {t("Duplicate")}</Button>
                        <Button
                            disabled={!selectedFlows.some(canRevert)}
                            title={t("revert changes to flow [V]")}
                            icon="revert"
                            iconClassName="text-warning"
                            onClick={() => dispatch(revertFlows(selectedFlows))}
                        >
                            {t("Revert")}</Button>
                        <Button
                            title={t("[d]elete flow")}
                            icon="delete"
                            iconClassName="text-danger"
                            onClick={() => {
                                dispatch(removeFlows(selectedFlows));
                            }}
                        >
                            {t("Delete")}</Button>

                        <MarkButton flows={selectedFlows} />
                    </div>
                    <div className="menu-legend">{t("Flow Modification")}</div>
                </div>
            </HideInStatic>

            <div className="menu-group">
                <div className="menu-content">
                    <DownloadButton flow={flow} />
                    <ExportButton flow={flow} />
                </div>
                <div className="menu-legend">{t("Export")}</div>
            </div>

            <HideInStatic>
                <div className="menu-group">
                    <div className="menu-content">
                        <Button
                            disabled={!canResumeOrKillAny}
                            title={t("[a]ccept intercepted flow")}
                            icon="resume"
                            iconClassName="text-success"
                            onClick={() => dispatch(resumeFlows(selectedFlows))}
                        >
                            {t("Resume")}</Button>
                        <Button
                            disabled={!canResumeOrKillAny}
                            title={t("kill intercepted flow [x]")}
                            icon="abort"
                            iconClassName="text-danger"
                            onClick={() => dispatch(killFlows(selectedFlows))}
                        >
                            {t("Abort")}</Button>
                    </div>
                    <div className="menu-legend">{t("Interception")}</div>
                </div>
            </HideInStatic>
        </div>
    );
}

// Reference: https://stackoverflow.com/a/63627688/9921431
const openInNewTab = (url: string) => {
    const newWindow = window.open(url, "_blank", "noopener,noreferrer");
    if (newWindow) newWindow.opener = null;
};

function DownloadButton({ flow }: { flow: Flow }) {
    const hasSingleFlowSelected = useAppSelector(
        (state) => state.flows.selected.length === 1,
    );

    if (flow.type !== "http")
        return (
            <Button icon="download" onClick={() => 0} disabled>
                {t("Download")}</Button>
        );

    if (flow.request.contentLength && !flow.response?.contentLength) {
        return (
            <Button
                icon="download"
                onClick={() =>
                    openInNewTab(MessageUtils.getContentURL(flow, flow.request))
                }
                disabled={!hasSingleFlowSelected}
            >
                {t("Download")}</Button>
        );
    }
    if (flow.response) {
        const response = flow.response;
        if (!flow.request.contentLength && flow.response.contentLength) {
            return (
                <Button
                    icon="download"
                    onClick={() =>
                        openInNewTab(MessageUtils.getContentURL(flow, response))
                    }
                    disabled={!hasSingleFlowSelected}
                >
                    {t("Download")}</Button>
            );
        }
        if (flow.request.contentLength && flow.response.contentLength) {
            return (
                <Dropdown
                    text={
                        <Button
                            icon="download"
                            onClick={() => 1}
                            disabled={!hasSingleFlowSelected}
                        >
                            {t("Download▾")}</Button>
                    }
                    options={{ placement: "bottom-start" }}
                >
                    <MenuItem
                        onClick={() =>
                            openInNewTab(
                                MessageUtils.getContentURL(flow, flow.request),
                            )
                        }
                    >
                        {t("Download request")}</MenuItem>
                    <MenuItem
                        onClick={() =>
                            openInNewTab(
                                MessageUtils.getContentURL(flow, response),
                            )
                        }
                    >
                        {t("Download response")}</MenuItem>
                </Dropdown>
            );
        }
    }

    return null;
}

function ExportButton({ flow }: { flow: Flow }) {
    const hasSingleFlowSelected = useAppSelector(
        (state) => state.flows.selected.length === 1,
    );
    return (
        <Dropdown
            className=""
            text={
                <Button
                    title={t("Export flow.")}
                    icon="export"
                    onClick={() => 1}
                    disabled={flow.type !== "http" || !hasSingleFlowSelected}
                >
                    {t("Export▾")}</Button>
            }
            options={{ placement: "bottom-start" }}
        >
            <MenuItem onClick={() => copy(flow, "raw_request")}>
                {t("Copy raw request")}</MenuItem>
            <MenuItem onClick={() => copy(flow, "raw_response")}>
                {t("Copy raw response")}</MenuItem>
            <MenuItem onClick={() => copy(flow, "raw")}>
                {t("Copy raw request and response")}</MenuItem>
            <MenuItem onClick={() => copy(flow, "curl")}>{t("Copy as cURL")}</MenuItem>
            <MenuItem onClick={() => copy(flow, "httpie")}>
                {t("Copy as HTTPie")}</MenuItem>
        </Dropdown>
    );
}

const markers = {
    ":red_circle:": "🔴",
    ":orange_circle:": "🟠",
    ":yellow_circle:": "🟡",
    ":green_circle:": "🟢",
    ":large_blue_circle:": "🔵",
    ":purple_circle:": "🟣",
    ":brown_circle:": "🟤",
};

function MarkButton({ flows }: { flows: Flow[] }) {
    const dispatch = useAppDispatch();
    return (
        <Dropdown
            className=""
            text={
                <Button
                    title={t("mark flow")}
                    icon="mark"
                    iconClassName="text-success"
                    onClick={() => 1}
                >
                    {t("Mark▾")}</Button>
            }
            options={{ placement: "bottom-start" }}
        >
            <MenuItem onClick={() => dispatch(markFlows(flows, ""))}>
                {t("⚪ (no marker)")}</MenuItem>
            {Object.entries(markers).map(([name, sym]) => (
                <MenuItem
                    key={name}
                    onClick={() => dispatch(markFlows(flows, name))}
                >
                    {sym} {name.replace(/[:_]/g, " ")}
                </MenuItem>
            ))}
        </Dropdown>
    );
}
