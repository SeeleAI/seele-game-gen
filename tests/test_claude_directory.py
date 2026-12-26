import json
import re
from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "claude"
MCP = "https://openapi.seeles.ai/mcp"
READ_TOOLS = {"list_projects", "get_project", "get_koin_balance"}


def manifest(folder):
    return json.loads((folder / ".claude-plugin/plugin.json").read_text())


class ClaudeDirectoryTests(TestCase):
    def test_existing_marketplace_keeps_api_key_auth(self):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(marketplace["plugins"][0]["source"], "./")
        legacy = manifest(ROOT)
        self.assertTrue(legacy["userConfig"]["api_key"]["required"])
        self.assertTrue(legacy["userConfig"]["api_key"]["sensitive"])
        self.assertEqual(legacy["mcpServers"]["seele"], {
            "type": "http",
            "url": MCP,
            "headers": {"Authorization": "Bearer ${user_config.api_key}"},
        })

    def test_directory_uses_only_remote_oauth(self):
        plugin = manifest(BUNDLE)
        self.assertNotIn("userConfig", plugin)
        self.assertEqual(plugin["mcpServers"], {
            "seele": {"type": "http", "url": MCP + "/claude"}
        })
        self.assertIn("read-only", plugin["description"].lower())
        for name in ["README.md", "OAUTH.md", "LICENSE", ".claude-plugin/icon.png"]:
            self.assertTrue((BUNDLE / name).is_file(), name)

    def test_read_only_skill_and_examples(self):
        skills = list((BUNDLE / "skills").rglob("SKILL.md"))
        self.assertEqual(skills, [BUNDLE / "skills/project-status/SKILL.md"])
        skill = skills[0].read_text()
        readme = (BUNDLE / "README.md").read_text()
        self.assertIn("name: project-status\n", skill)
        self.assertGreaterEqual(len(re.findall(r"^- “.+”$", readme, re.M)), 3)
        for text in (skill, readme):
            self.assertEqual(set(re.findall(r"`([a-z]+_\w+)`", text)), READ_TOOLS)
            for forbidden in ("SEELE_API_KEY", "seele_client.py", "APPROVAL_REQUIRED",
                              "create_project", "continue_project", "stop_project",
                              "generate_media", "create_file_upload", "get_generation",
                              "list_generation_models"):
                self.assertNotIn(forbidden, text)

    def test_oauth_guide_matches_the_manifest(self):
        guide = (BUNDLE / "OAUTH.md").read_text()
        self.assertIn("](OAUTH.md)", (BUNDLE / "README.md").read_text())
        self.assertIn(manifest(BUNDLE)["mcpServers"]["seele"]["url"], guide)
        for term in ("claude:read", "offline_access", "Disconnect", "401", "404"):
            self.assertIn(term, guide)
