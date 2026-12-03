import json, urllib.request
url = "http://127.0.0.1:8091/options?token=platform"
data = json.load(urllib.request.urlopen(url, timeout=10))
print("options:", len(data))
helps = {k: v.get("help", "") for k, v in data.items()}
open(r"D:\01_Workspaces\Projects\code\mitmproxy-zh\options-help.json", "w", encoding="utf-8").write(
    json.dumps(helps, ensure_ascii=False, indent=1))
print("with help:", sum(1 for v in helps.values() if v))
