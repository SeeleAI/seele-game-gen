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

The repository root remains the API key plugin and marketplace. Submit only the
`claude` folder as the OAuth bundle, pinned to a reviewed release tag. Keep its
version independent. Use Claude Code 2.1.358 or later to run
`claude plugin validate --strict --profile directory ./claude` and load it with
`claude --plugin-dir ./claude` in an isolated profile. Run the Python tests above.
Do not publish before verifying the production OAuth resource, granted tools,
browser approval and billing behavior, and completing the directory policy review.
