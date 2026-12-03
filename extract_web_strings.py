# -*- coding: utf-8 -*-
"""从 web/src 抽取需要汉化的 UI 字符串（排除测试/纯逻辑）。"""
import json
import os
import re

ROOT = r"D:\01_Workspaces\Projects\code\mitmproxy-zh\web\src\js"
INCLUDE_DIRS = ("components", "flow", "modes", "filt")
INCLUDE_FILES = ("app.tsx", "utils.ts", "urlState.ts")

jsx_text = re.compile(r">\s*([A-Za-z][A-Za-z0-9 ,.'\"()\-:/&;!?%$#@*+=<>\[\]{}~|_\\]{1,160}?)\s*<")
literal = re.compile(r"""(["'])([A-Za-z][A-Za-z0-9 ,.'"()\-:/&;!?%$#@*+=<>\[\]{}~|_\\]{1,160}?)\1""")
visible = re.compile(r"[A-Za-z]{2,}")
skip_words = re.compile(
    r"^(className|position|absolute|relative|flex|none|auto|block|inline|center|left|right|top|bottom|"
    r"m|px|button|checkbox|text|number|hidden|visible|Key[A-Z]|on[A-Z]|data-|aria-|http|https|GET|POST|PUT|"
    r"DELETE|PATCH|HEAD|OPTIONS|CONNECT|TRACE|content-type|accept|authorization|cookie|application/json|"
    r"utf-8|keydown|keyup|keypress|click|change|submit|focus|blur|input|mount|unmount|resize|scroll)"
)

candidates = {}
for base, dirs, names in os.walk(ROOT):
    rel = os.path.relpath(base, ROOT)
    top = rel.split(os.sep)[0]
    if "__tests__" in rel or "ducks" in rel or "backends" in rel:
        continue
    if top not in INCLUDE_DIRS and os.path.relpath(base, ROOT) != ".":
        continue
    for name in names:
        if not name.endswith((".tsx", ".ts")) or "Spec" in name:
            continue
        if os.path.relpath(base, ROOT) == "." and name not in INCLUDE_FILES:
            continue
        path = os.path.join(base, name)
        source = open(path, encoding="utf-8").read()
        for pattern, group in ((jsx_text, 1), (literal, 2)):
            for m in pattern.finditer(source):
                text = " ".join(m.group(group).split())
                if len(text) < 2 or not visible.search(text):
                    continue
                if skip_words.search(text):
                    continue
                if text.startswith(("http", "//", "/*", "#")):
                    continue
                candidates.setdefault(text, set()).add(os.path.relpath(path, ROOT))

print("unique strings:", len(candidates))
out = sorted(candidates)
with open(os.path.join(ROOT, "..", "..", "web-strings.json"), "w", encoding="utf-8") as handle:
    json.dump(out, handle, ensure_ascii=False, indent=1)
for text in out[:60]:
    print(" ", text)
