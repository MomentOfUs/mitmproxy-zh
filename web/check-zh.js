// 汉化覆盖率检查：比对源码里 t("...") 的键与 zh.ts / zhOptions.ts 的键
const fs = require("fs");
const path = require("path");

const SRC = path.join(__dirname, "src", "js");
const dictFiles = [
    path.join(SRC, "l10n", "zh.ts"),
    path.join(SRC, "l10n", "zhOptions.ts"),
];

function walk(dir, out = []) {
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
        const p = path.join(dir, e.name);
        if (e.isDirectory()) {
            if (e.name === "__tests__" || e.name === "l10n") continue;
            walk(p, out);
        } else if (/\.(tsx?|jsx?)$/.test(e.name)) {
            out.push(p);
        }
    }
    return out;
}

function decodeKey(raw) {
    let s = raw;
    if (s.startsWith('"') || s.startsWith("'")) s = s.slice(1, -1);
    s = s.replace(/\\"/g, '"').replace(/\\'/g, "'").replace(/\\\\/g, "\\");
    return s;
}

// 与 i18n.ts 的 normalize 保持一致：实体与空白差异不影响命中
function normalize(s) {
    return s
        .replace(/&nbsp;/g, " ")
        .replace(/&apos;/g, "'")
        .replace(/&quot;/g, '"')
        .replace(/&amp;/g, "&")
        .replace(/\u00a0/g, " ")
        .replace(/\s+/g, " ")
        .trim();
}

const keys = new Set();
for (const f of dictFiles) {
    const text = fs.readFileSync(f, "utf8");
    const re = /^\s*"((?:[^"\\]|\\.)*)"\s*:/gm;
    let m;
    while ((m = re.exec(text))) keys.add(normalize(decodeKey(m[1])));
    const re2 = /^\s*'((?:[^'\\]|\\.)*)'\s*:/gm;
    while ((m = re2.exec(text))) keys.add(normalize(decodeKey(m[1])));
}

const used = new Map(); // key -> first file
for (const f of walk(SRC)) {
    const text = fs.readFileSync(f, "utf8");
    const re = /\bt\(\s*(?:"((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)')/g;
    let m;
    while ((m = re.exec(text))) {
        const key = normalize(decodeKey(m[1] ?? m[2]));
        if (!used.has(key)) used.set(key, path.relative(SRC, f));
    }
}

const missing = [...used.keys()].filter(
    (k) =>
        !keys.has(k) &&
        !/[\u4e00-\u9fff]/.test(k) && // 已是中文的键无需查表
        k !== "" &&
        k !== "&nbsp;" &&
        !/^https?:\/\//.test(k) && // URL 与示例域名保持原样
        k !== "example.com",
);
const unused = [...keys].filter((k) => !used.has(k));
console.log(`t() 键总数: ${used.size}`);
console.log(`词表键总数: ${keys.size}`);
console.log(`缺失 ${missing.length} 条:`);
for (const k of missing.sort()) console.log(`  [${used.get(k)}] ${JSON.stringify(k)}`);
console.log(`词表里未被使用 ${unused.length} 条（可能用于动态插值或备用）:`);
for (const k of unused.slice(0, 25).sort()) console.log(`  ${JSON.stringify(k)}`);
