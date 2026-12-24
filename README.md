<p align="center">
  <strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a>
</p>

[![Seele MCP](assets/banner.svg)](https://www.seeles.ai/mcp)

# Seele MCP

Seele MCP connects your AI coding agent to Seele’s game development platform. Indie developers and small studios can build gameplay systems, generate assets and fine-tune the same cloud project for release.

**Three.js · Unity · Unreal Engine** · [Apache-2.0](LICENSE)

[Website](https://www.seeles.ai/mcp) · [Get an API key](https://www.seeles.ai/seele-api) · [API](https://www.seeles.ai/docs/api) · [Updates](docs/clients.md#updates)

## Featured game

**[Ashen River Bend: Old Whispers](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)** · Seele Official

<a href="https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117"><img src="assets/ashen-river-bend/cover.png" width="35.5%" alt="Cover art with a glowing rune in the marsh"><img src="assets/ashen-river-bend/town.jpg" width="32%" alt="A rider entering the frontier town"><img src="assets/ashen-river-bend/trail.jpg" width="32%" alt="Riding across open grassland"></a>

Track clues through a frontier marsh in this narrative RPG. As whispers wear down your sanity, the people you meet must live with your choices.

[Store page and gameplay video →](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)

## Quick start

[Create a Seele API key](https://www.seeles.ai/seele-api) and save it when it appears. You’ll only see it once. Keep it out of chats and version control.

### 1. Connect your agent

Choose one client. The Claude Code and Codex plugins connect to Seele’s hosted MCP server and include the [skill](SKILL.md). Other clients can connect directly over Streamable HTTP.

<details open>
<summary>Claude Code</summary>

```text
/plugin marketplace add SeeleAI/seele-mcp
/plugin install seele@seele
/plugin configure seele@seele
```

Run these commands in Claude Code. Enter the key in the configuration prompt.

</details>

<details>
<summary>Codex</summary>

Set `SEELE_API_KEY` in the environment that starts Codex. Run these commands in your terminal, then start a new session.

```sh
codex plugin marketplace add SeeleAI/seele-mcp
codex plugin add seele@seele
```

</details>

<details>
<summary>Cursor</summary>

Merge the `seele` entry into `~/.cursor/mcp.json`. Replace `<SEELE_API_KEY>` with your key and keep this file private.

```json
{
  "mcpServers": {
    "seele": {
      "url": "https://openapi.seeles.ai/mcp",
      "headers": { "Authorization": "Bearer <SEELE_API_KEY>" }
    }
  }
}
```

</details>

[All clients and standalone skill](docs/clients.md) · [Gemini CLI](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [GitHub Copilot](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [OpenClaw](docs/clients.md#openclaw) · [Hermes](docs/clients.md#hermes)

### 2. Check the connection without spending Koin

> Show my Seele Koin balance and recent projects. Only read existing data. Don’t start or change anything.

Expect a balance and a project list, which may be empty. If you see `UNAUTHORIZED`, check that your client can access the right key, then reconnect.

## From first build to playtesting

1. **Define the core loop.** Tell your agent what players do, how they progress and which engine to use. Attach a visual reference if you have one. Starting a build costs Koin.
2. **Playtest.** Open the project link to follow the build. Once it finishes, test the controls, difficulty and visual feedback.
3. **Refine the same project.** Specify what to change and what to preserve. Ask your agent to reuse the `project_id` once the previous step ends.
4. **Prepare for release.** Review the result and available files in Seele. Check your plan’s download and commercial use terms before publishing.

## Tools and Koin

| Task | MCP | Koin |
|---|---|---|
| Create or revise a project | `create_project`, `continue_project` | Yes |
| Generate an image or video | `generate_media` | Yes |
| List or inspect projects | `list_projects`, `get_project` | No |
| Check models or media status | `list_generation_models`, `get_generation` | No |
| Read the balance | `get_koin_balance` | No |
| Prepare an upload or stop work | `create_file_upload`, `stop_project` | No |

Installation is free. Projects have no exact upfront quote. Check your account’s auto top-up settings before generating. Stopping work may leave Koin already spent.

**Low balance?** Check the balance and any quote, then [top up](https://www.seeles.ai/koin) if needed. With a client that supports resuming, explicitly confirm the original paused request. Keep the same key, operation ID and inputs.

**Lost connection?** Check the project or media status first. A request may already be running. Don’t submit a replacement if the outcome is unclear.

[Billing and recovery](docs/billing.md) · [Tool reference](docs/tools.md) · [Python CLI](docs/tools.md#python-cli)

## Community and license

[Contribute](CONTRIBUTING.md) · [Report a bug](https://github.com/SeeleAI/seele-mcp/issues) · [Report a vulnerability privately](SECURITY.md) · [Changelog](CHANGELOG.md)

This repository’s source code is available under the [Apache License 2.0](LICENSE). Seele’s hosted services and rights to generated content are governed by the service terms.

[Terms of service](https://www.seeles.ai/terms-of-service) · [Privacy](https://www.seeles.ai/privacy-policy) · [NOTICE](NOTICE)
