"""Verify the public directory package without contacting a live account."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


class ChatGPTDirectory(unittest.TestCase):
    def test_package_targets_only_the_oauth_directory_endpoint(self):
        source = Path(__file__).resolve().parents[1] / "chatgpt"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(source / "plugin", root / "plugin")
            shutil.copyfile(source / "package.py", root / "package.py")
            (root / "plugin" / ".env").write_text("private")
            subprocess.run([sys.executable, "package.py"], cwd=root, check=True, capture_output=True)
            with ZipFile(root / "dist" / "seele.zip") as archive:
                self.assertCountEqual(archive.namelist(), [
                    ".codex-plugin/plugin.json", ".mcp.json", "logo.png",
                ])
                manifest = json.loads(archive.read(".codex-plugin/plugin.json"))
                self.assertEqual(manifest["mcpServers"], "./.mcp.json")
                servers = json.loads(archive.read(".mcp.json"))["mcpServers"]
                self.assertEqual(list(servers), ["seele"])
                server = servers["seele"]
                self.assertEqual(set(server), {"url", "extensions"})
                self.assertEqual(server["url"], "https://openapi.seeles.ai/mcp/chatgpt")
                auth = server["extensions"]["com.openai"]["auth"]
                self.assertEqual(auth["type"], "oauth")
                self.assertEqual(auth["client"], {"mode": "dcr"})
                self.assertEqual(auth["baseScopes"], ["chatgpt:read", "chatgpt:stop", "offline_access"])
                self.assertEqual(archive.read("logo.png")[:8], b"\x89PNG\r\n\x1a\n")
