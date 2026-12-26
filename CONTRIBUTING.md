# Contributing to Seele MCP

We welcome fixes to client setup, translations, skill instructions, tests and the Python client. Start with a [public issue](https://github.com/SeeleAI/seele-mcp/issues) for a feature or reproducible bug. Use the [private reporting process](SECURITY.md) for security concerns.

## Prepare a pull request

1. Create a branch from the latest `master`. Keep one change per pull request.
2. Explain the user problem, the affected clients and how you verified the change. Remove API keys, private project links and account details.
3. For README changes, keep [English](README.md), [简体中文](README.zh-CN.md), [日本語](README.ja.md), [Français](README.fr.md) and [Español](README.es.md) in sync. Check the language switcher, commands, tool names, costs and image descriptions in each language.
4. Keep client-specific setup in the [client guide](docs/clients.md). Credit any media and confirm permission to redistribute it.

## Local checks

Run these from the repository root. They require no key or paid generation.

```sh
git diff --check
python3 -m json.tool .claude-plugin/plugin.json >/dev/null
python3 -m json.tool .codex-plugin/plugin.json >/dev/null
python3 -B scripts/seele_client.py --help
```

When the checkout includes `tests/`, run `python3 -B -m unittest discover -s tests`. Mock network calls and use temporary files for job history. For docs, preview the rendered Markdown, follow relative links and check narrow screens.

Contributions are covered by the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution.

## Claude directory release

Submit only [claude/](claude/) as the read-only OAuth bundle. The repository
root is the existing API key plugin. Keep its marketplace, skill and endpoint
independent. The [OAuth guide](claude/OAUTH.md) ships inside the bundle.
The directory homepage points to that guide on master, so verify the link
after merge and before publication.

Run the Python tests above and the same validator version as CI.

```sh
npx --yes @anthropic-ai/claude-code@2.1.358 plugin validate --strict --profile directory ./claude
npx --yes @anthropic-ai/claude-code@2.1.358 plugin validate .
```

The directory must expose only `seele:project-status` at `/mcp/claude`.
The root marketplace must still expose only `seele:seele-game-gen` at `/mcp`.
CI checks both without user credentials or live tool calls.

Before publishing, verify production OAuth, the three read tools, refresh and
revocation in an isolated account. Check the legacy plugin separately. Validate
the reviewed release tag in the directory portal and complete its policy review.
