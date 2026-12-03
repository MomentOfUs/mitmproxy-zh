// 把菜单 title 与表头 headerName 的静态字符串包成 t("...")，并补齐 import
const fs = require("fs");
const path = require("path");

const SRC = path.join(__dirname, "src", "js");
const headerFiles = [
    "components/Header/CaptureMenu.tsx",
    "components/Header/FlowListMenu.tsx",
    "components/Header/FlowMenu.tsx",
    "components/Header/OptionMenu.tsx",
];
const columnsFile = "components/FlowTable/FlowColumns.tsx";

const tImport = 'import { t } from "../../l10n/i18n";';

for (const rel of headerFiles) {
    const p = path.join(SRC, rel);
    let text = fs.readFileSync(p, "utf8");
    text = text.replace(/\.title = "([^"]+)";/, (m, s) => `.title = t("${s}");`);
    if (!/from "\.\.\/\.\.\/l10n\/i18n"/.test(text)) {
        // 插到最后一个 import 语句之后
        const idx = text.lastIndexOf("import ");
        const lineEnd = text.indexOf("\n", idx);
        text = text.slice(0, lineEnd + 1) + tImport + "\n" + text.slice(lineEnd + 1);
    }
    fs.writeFileSync(p, text);
    console.log("patched", rel);
}

const cp = path.join(SRC, columnsFile);
let ctext = fs.readFileSync(cp, "utf8");
ctext = ctext.replace(/headerName = "([^"]*)";/g, (m, s) =>
    s ? `headerName = t("${s}");` : m,
);
fs.writeFileSync(cp, ctext);
console.log("patched", columnsFile);
