/**
 * 一次性的源码汉化 codemod：把 JSX 文本节点和常见提示属性包成 t("...")。
 *
 * 用法（在 web/ 目录）：
 *   node codemod-zh.js apply     # 转换源码
 *   node codemod-zh.js keys      # 列出当前所有 t("...") 键
 *
 * 幂等：已经包过 t() 的地方不会再包（JSX 文本节点会变成表达式容器）。
 */
const fs = require("fs");
const path = require("path");
const ts = require("typescript");

const SRC = path.join(__dirname, "src", "js");
const DIRS = ["components", "modes", "flow", "filt"];
const FILES = ["app.tsx"];
const ATTRS = new Set(["title", "placeholder", "aria-label", "label", "description"]);

const tPath = path.join(SRC, "l10n", "i18n.ts");

function walk(dir, out) {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
        const full = path.join(dir, entry.name);
        if (entry.isDirectory()) {
            if (entry.name === "__tests__" || entry.name === "node_modules") continue;
            walk(full, out);
        } else if (/\.tsx?$/.test(entry.name) && !/Spec\.(tsx?)$/.test(entry.name)) {
            out.push(full);
        }
    }
    return out;
}

function targets() {
    const files = [];
    for (const dir of DIRS) walk(path.join(SRC, dir), files);
    for (const name of FILES) files.push(path.join(SRC, name));
    return files.filter((f) => fs.existsSync(f));
}

function normalize(text) {
    return text.replace(/\s+/g, " ").trim();
}

function applyFile(file) {
    const source = fs.readFileSync(file, "utf8");
    const sf = ts.createSourceFile(file, source, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
    const edits = [];
    const before = source;

    function visit(node) {
        if (ts.isJsxText(node)) {
            const text = normalize(node.getText(sf));
            if (/[A-Za-z]{2}/.test(text) && !/^[="'<>{}/\\]+$/.test(text) && !/^(n\s*)$/.test(text)) {
                edits.push({ start: node.getStart(sf), end: node.getEnd(), text: `{t(${JSON.stringify(text)})}` });
            }
        } else if (ts.isJsxAttribute(node)) {
            const name = node.name.getText(sf);
            if (ATTRS.has(name) && node.initializer && ts.isStringLiteral(node.initializer)) {
                const value = node.initializer.text;
                if (/[A-Za-z]{2}/.test(value)) {
                    edits.push({
                        start: node.initializer.getStart(sf),
                        end: node.initializer.getEnd(),
                        text: `{t(${JSON.stringify(value)})}`,
                    });
                }
            }
        }
        ts.forEachChild(node, visit);
    }
    visit(sf);

    if (!edits.length) return false;

    edits.sort((a, b) => b.start - a.start);
    let out = source;
    for (const edit of edits) {
        out = out.slice(0, edit.start) + edit.text + out.slice(edit.end);
    }

    // 补 import
    if (!/from\s+["'][^"']*l10n\/i18n["']/.test(out)) {
        const rel = path.relative(path.dirname(file), tPath).replace(/\\/g, "/").replace(/\.ts$/, "");
        const importLine = `import { t } from ${JSON.stringify(rel.startsWith(".") ? rel : "./" + rel)};\n`;
        const imports = [...out.matchAll(/^import .*?;\s*$/gm)];
        if (imports.length) {
            const last = imports[imports.length - 1];
            const at = last.index + last[0].length;
            out = out.slice(0, at) + "\n" + importLine + out.slice(at);
        } else {
            out = importLine + out;
        }
    }

    fs.writeFileSync(file, out, "utf8");
    return true;
}

function collectKeys() {
    const keys = new Set();
    for (const file of targets()) {
        const source = fs.readFileSync(file, "utf8");
        for (const m of source.matchAll(/\bt\(\s*"((?:[^"\\]|\\.)*)"/g)) {
            try {
                keys.add(JSON.parse(`"${m[1]}"`));
            } catch {
                keys.add(m[1]);
            }
        }
    }
    return [...keys].sort();
}

const mode = process.argv[2] || "apply";
if (mode === "keys") {
    for (const key of collectKeys()) console.log(key);
} else {
    let changed = 0;
    for (const file of targets()) {
        if (applyFile(file)) changed++;
    }
    console.log(`transformed ${changed} files`);
}
