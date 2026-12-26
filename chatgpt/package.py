"""Build only the public directory files. Never zip the checkout."""
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parent
plugin = root / "plugin"
origin = "https://openapi.seeles.ai"
server = json.loads((plugin / ".mcp.json").read_text())["mcpServers"]["seele"]
auth = server["extensions"]["com.openai"]["auth"]
if auth["client"] != {"mode": "dcr"} or auth["baseScopes"] != [
    "chatgpt:read", "chatgpt:stop", "offline_access",
]:
    raise ValueError("Check the OAuth client and scopes")
if server["url"] != origin + "/mcp/chatgpt" or auth["type"] != "oauth":
    raise ValueError("Check the public MCP endpoint and OAuth configuration")
for key, path in [("authorizationUrl", "/authorize"), ("tokenUrl", "/oauth/token"),
                  ("registrationUrl", "/oauth/register")]:
    if auth[key] != origin + path:
        raise ValueError(key)
manifest = json.loads((plugin / ".codex-plugin/plugin.json").read_text())
cases = manifest["extensions"]["com.openai"]["review"]["test_cases"]
if len(cases["positive"]) < 5 or len(cases["negative"]) < 3:
    raise ValueError("Missing review scenarios")
dest = root / "dist" / "seele.zip"
dest.parent.mkdir(exist_ok=True)
with ZipFile(dest, "w") as archive:
    for name in (".codex-plugin/plugin.json", ".mcp.json", "logo.png"):
        archive.writestr(ZipInfo(name), (plugin / name).read_bytes(), ZIP_DEFLATED)
print(dest)
