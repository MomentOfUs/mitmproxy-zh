# -*- coding: utf-8 -*-
"""统计 mitmproxy 12.3.1 里需要汉化的文案规模。"""
import os
import re
import collections

ROOT = r"D:\01_Workspaces\Projects\code\mitmproxy-zh"
WEB = os.path.join(ROOT, "web", "src")
PY = os.path.join(ROOT, "mitmproxy")

jsx_text = re.compile(r">\s*([A-Za-z][A-Za-z0-9 ,.'" + '"' + r"()\-:/&;!?%$#@*+=<>\[\]{}~|_\\]{2,120}?)\s*<")
literal = re.compile(r"""(["'])([A-Za-z][A-Za-z0-9 ,.'"()\-:/&;!?%$#@*+=<>\[\]{}~|_\\]{2,120}?)\1""")

counts = collections.Counter()
texts = []
files = []
for base, _, names in os.walk(WEB):
    for name in names:
        if not name.endswith((".tsx", ".ts")):
            continue
        path = os.path.join(base, name)
        files.append(os.path.relpath(path, ROOT))
        source = open(path, encoding="utf-8").read()
        for m in jsx_text.finditer(source):
            text = " ".join(m.group(1).split())
            if not re.search(r"[A-Za-z]{2}", text):
                continue
            if text.startswith(("http", "//", "/*")):
                continue
            texts.append(("jsx", os.path.relpath(path, ROOT), text))
        for m in literal.finditer(source):
            text = m.group(2)
            if len(text) < 2:
                continue
            texts.append(("lit", os.path.relpath(path, ROOT), text))

uniq = {}
for kind, path, text in texts:
    uniq.setdefault(text, set()).add(path)
print("web/src files:", len(files))
print("candidate strings:", len(texts), "unique:", len(uniq))
print("samples:")
for text in list(uniq)[:25]:
    print("  -", text, "<-", list(uniq[text])[0])

# options help
help_re = re.compile(r"help=(\"[^\"]*\"|'[^']*')")
opt_names = 0
help_count = 0
helps = []
for base, _, names in os.walk(PY):
    for name in names:
        if not name.endswith(".py"):
            continue
        path = os.path.join(base, name)
        source = open(path, encoding="utf-8", errors="replace").read()
        for m in re.finditer(r"types\.\w+\(([^)]*)\)", source, re.S):
            opt_names += 1
        for m in help_re.finditer(source):
            help_count += 1
            helps.append(m.group(1)[1:-1])
print("\noption types.X(...) occurrences:", opt_names)
print("help= strings:", help_count, "unique:", len(set(helps)))
print("help samples:")
for h in list(set(helps))[:5]:
    print("  -", h[:100])
open(os.path.join(ROOT, "strings-report.txt"), "w", encoding="utf-8").write(
    "\n".join(sorted(uniq))
)
print("\nunique web strings written to strings-report.txt")
