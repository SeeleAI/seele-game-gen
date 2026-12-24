"""Build only the public directory files. Never zip the checkout."""
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parent
plugin = root / "plugin"
origin = json.loads((root / "wrangler.jsonc").read_text())["vars"]
server = json.loads((plugin / ".mcp.json").read_text())["mcpServers"]["seele"]
auth = server["extensions"]["com.openai"]["auth"]
if origin["PREPAID_ONLY"] != "false":
    raise ValueError("Review the listing and test cases before enabling builds")
if server["url"] != origin["ORIGIN"] + "/mcp" or auth["type"] != "oauth":
    raise ValueError("Check the public MCP endpoint and OAuth configuration")
for key, path in [("authorizationUrl", "/authorize"), ("tokenUrl", "/oauth/token"),
                  ("registrationUrl", "/oauth/register")]:
    if auth[key] != origin["ORIGIN"] + path:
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
