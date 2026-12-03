// 把残留的 {t("&nbsp;")} 一律换成真正的不换行空格，避免显示成字面量
const fs = require("fs");
const path = require("path");
const SRC = path.join(__dirname, "src", "js");

function walk(dir, out) {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, e.name);
        if (e.isDirectory()) {
            if (e.name === "node_modules") continue;
            walk(full, out);
        } else if (/\.(tsx?|ts)$/.test(e.name)) {
            out.push(full);
        }
    }
    return out;
}

let total = 0;
for (const file of walk(SRC, [])) {
    let text = fs.readFileSync(file, "utf8");
    const before = text;
    text = text.split('{t("&nbsp;")}').join('{"\\u00a0"}');
    text = text.split('{t(":&nbsp;")}').join('{":\\u00a0"}');
    if (text !== before) {
        fs.writeFileSync(file, text);
        total++;
        console.log("fixed", path.relative(SRC, file));
    }
}
console.log("files changed:", total);
