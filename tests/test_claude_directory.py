import json
from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]


class ClaudeDirectoryTests(TestCase):
    def test_distribution_boundaries(self):
        marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(marketplace["plugins"][0]["source"], "./")
        legacy = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        self.assertTrue(legacy["userConfig"]["api_key"]["sensitive"])
        self.assertEqual(legacy["mcpServers"]["seele"]["headers"],
                         {"Authorization": "Bearer ${user_config.api_key}"})
        bundle = ROOT / "claude"
        plugin = json.loads((bundle / ".claude-plugin/plugin.json").read_text())
        self.assertNotIn("userConfig", plugin)
        self.assertEqual(plugin["mcpServers"], {
            "seele": {"type": "http", "url": "https://openapi.seeles.ai/mcp/claude"}
        })
        for name in ["README.md", "LICENSE", ".claude-plugin/icon.png"]:
            self.assertTrue((bundle / name).is_file())
        skill = (bundle / "skills/seele-game-gen/SKILL.md").read_text()
        self.assertIn("APPROVAL_REQUIRED", skill)
        for forbidden in ["SEELE_API_KEY", "seele_client.py", "generate_media"]:
            self.assertNotIn(forbidden, skill)
