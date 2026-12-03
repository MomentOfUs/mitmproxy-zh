// 修掉实体泄漏并补 File 菜单文案
const fs = require("fs");
const path = require("path");
const SRC = path.join(__dirname, "src", "js");

function patch(rel, replaces) {
    const p = path.join(SRC, rel);
    let text = fs.readFileSync(p, "utf8");
    for (const [from, to] of replaces) {
        if (!text.includes(from)) {
            console.log("MISS", rel, JSON.stringify(from));
            continue;
        }
        text = text.split(from).join(to);
    }
    fs.writeFileSync(p, text);
    console.log("patched", rel);
}

patch("components/common/Button.tsx", [[`{t("&nbsp;")}`, `{"\\u00a0"}`]]);
patch("components/Header/FileMenu.tsx", [
    [`text="File"`, `text={t("File")}`],
    [`text="&nbsp;Open..."`, `text={t("Open...")}`],
    [`{t("&nbsp;Save")}`, `{t("Save")}`],
    [`{t("&nbsp;Save filtered")}`, `{t("Save filtered")}`],
    [`{t("&nbsp;Clear All")}`, `{t("Clear All")}`],
    [`{t("&nbsp;Install Certificates")}`, `{t("Install Certificates")}`],
]);
patch("components/Header/FilterDocs.tsx", [
    [`{t("&nbsp; mitmproxy docs")}`, `{t("mitmproxy docs")}`],
]);
