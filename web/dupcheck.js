const fs = require("fs");
const text = fs.readFileSync("src/js/l10n/zh.ts", "utf8");
const re = /^\s*"((?:[^"\\]|\\.)*)"\s*:/gm;
const seen = new Map();
let m;
while ((m = re.exec(text))) {
    if (seen.has(m[1])) console.log("DUP", JSON.stringify(m[1]));
    seen.set(m[1], 1);
}
console.log("keys", seen.size);
