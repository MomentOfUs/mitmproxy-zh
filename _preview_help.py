import json

d = json.load(open(r"D:\01_Workspaces\Projects\code\mitmproxy-zh\options-help.json", encoding="utf-8"))
for k, v in list(d.items())[:10]:
    print("==", k)
    print(repr(v))
