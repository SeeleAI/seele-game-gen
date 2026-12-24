# Seele for coding agents

Make playable games from Claude Code, Codex, Cursor, OpenClaw, Hermes and other agents. Describe the game, and Seele builds it with three.js, Unity or Unreal. Keep changing the same project in conversation.

This repository is a plugin for Claude Code and Codex. It adds the Seele MCP server and a skill that teaches the agent how to use it.

## Before you start

Create an API key at [seeles.ai/seele-api](https://www.seeles.ai/seele-api). It is shown once, so copy it right away. Work started by your agent spends Koin from this account.

## Install

### Claude Code

```
/plugin marketplace add SeeleAI/seele-mcp
/plugin install seele@seele
```

Run `/plugin configure seele@seele` and enter your API key. Claude Code keeps it in its credential store.

### Codex

Add the key to your shell profile so that Codex can read it every time it starts:

```bash
export SEELE_API_KEY="c4a_sk_..."
```

```bash
codex plugin marketplace add SeeleAI/seele-mcp
codex plugin add seele@seele
```

### Cursor

Add this to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "seele": {
      "url": "https://openapi.seeles.ai/mcp",
      "headers": { "Authorization": "Bearer c4a_sk_..." }
    }
  }
}
```

### Gemini CLI, GitHub Copilot and OpenCode

These read the key from `SEELE_API_KEY`, so export it as shown for Codex. Keep the single quotes: they store a reference instead of the key itself.

```bash
# Gemini CLI
gemini mcp add --scope user --transport http --header 'Authorization: Bearer ${SEELE_API_KEY}' seele https://openapi.seeles.ai/mcp

# GitHub Copilot CLI. Copilot in VS Code reads the same settings.
copilot mcp add --transport http --header 'Authorization: Bearer ${SEELE_API_KEY}' seele https://openapi.seeles.ai/mcp

# OpenCode
opencode mcp add seele --url https://openapi.seeles.ai/mcp --header 'Authorization=Bearer {env:SEELE_API_KEY}'
```

### OpenClaw

Save your key where OpenClaw's background service can read it, add the server, then restart:

```bash
echo 'SEELE_API_KEY=c4a_sk_...' >> ~/.openclaw/.env
openclaw mcp set seele '{"url":"https://openapi.seeles.ai/mcp","transport":"streamable-http","headers":{"Authorization":"Bearer ${SEELE_API_KEY}"}}'
openclaw gateway restart
openclaw mcp doctor seele --probe
```

If OpenClaw does not recognize the `mcp` command, update it first.

### Hermes

```bash
hermes mcp add seele --url https://openapi.seeles.ai/mcp --auth header
```

Paste your key when Hermes asks for it, then press Enter to turn on all the tools. Hermes keeps the key in `~/.hermes/.env`.

### Claude on the web and desktop

Open [connectors in Claude](https://claude.ai/customize/connectors), select **Add**, then **Add custom connector**. Paste `https://openapi.seeles.ai/mcp`, choose API key as the sign-in method, and send your key as `Authorization: Bearer`.

### Any other MCP client

Connect to `https://openapi.seeles.ai/mcp` over Streamable HTTP, with the header `Authorization: Bearer c4a_sk_...`. If your client cannot set that header, send the key as `x-api-key`.

| Client | Settings |
|---|---|
| Cline | `cline mcp add seele https://openapi.seeles.ai/mcp --transport http --header "Authorization: Bearer $SEELE_API_KEY" --yes` |
| Antigravity | `agy mcp add --type http -H "Authorization: Bearer $SEELE_API_KEY" seele https://openapi.seeles.ai/mcp` |
| Kiro | `~/.kiro/settings/mcp.json`, in the same format as Cursor |
| Zed | `context_servers` in the settings file, with the same `url` and `headers` |

Keep any file that contains your key out of version control.

ChatGPT is not supported yet, because its plugins need account sign-in instead of an API key.

### Only the skill

The plugins above already include the skill. For other agents, add it next to the MCP connection:

```bash
npx skills add SeeleAI/seele-mcp
```

## Upgrade

Keep your existing API key and connection settings.

| Installation | How to update |
|---|---|
| [Claude Code](https://code.claude.com/docs/en/plugins/install) | Run `claude plugin marketplace update seele` and `claude plugin update seele@seele`, then run `/reload-plugins` in Claude Code. |
| [Codex](https://developers.openai.com/plugins/build/plugins) | Run `codex plugin marketplace upgrade seele` and start a new session. |
| [Standalone skill](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) | Run `npx skills update seele-game-gen` in the installation scope. |
| Git checkout | Run `git pull --ff-only` on the default branch. |
| Remote MCP only | Reconnect if the client has cached the old tool definitions. |

## Try it

> Make a 2D neon dodge game I can play in the browser.

> Add a double jump and make the enemies faster.

> Show my recent Seele projects.

A project usually takes between 2 and 30 minutes. The agent gives you a link where you can watch it being built.

## Tools

| Tool | What it does | Uses Koin |
|---|---|---|
| `create_project` | Starts a game, 3D scene or other multi-step project | Yes |
| `continue_project` | Changes a finished project | Yes |
| `get_project` | Reads progress, the result or the error, and the files | |
| `list_projects` | Lists the projects in your account | |
| `stop_project` | Stops the step that is running | |
| `generate_media` | Generates one image or video | Yes |
| `get_generation` | Reads the status of an image or video | |
| `list_generation_models` | Lists models and what they accept | |
| `create_file_upload` | Uploads a reference file | |
| `get_koin_balance` | Reads your Koin balance | |

## Without MCP

`scripts/seele_client.py` covers creating, checking and changing projects from a terminal. It needs Python 3 and no other packages.

```bash
export SEELE_API_KEY="c4a_sk_..."
# Generate this ID once for a new request. Keep it for the same task.
operation_id=$(python -c 'import uuid; print(uuid.uuid4())')
python scripts/seele_client.py create --operation-id "$operation_id" --prompt "A 2D asteroid dodging game" --engine threejs --wait
```

If a request pauses for insufficient Koin, keep the original command. After topping up, run it with the same ID and inputs plus `--resume` only when you want to continue. If a submission times out, check your workspace before taking further action. To check an accepted job, use `python scripts/seele_client.py status <job_id>`.

## Links

- [Seele MCP](https://www.seeles.ai/mcp)
- [API reference](https://www.seeles.ai/api/docs)
- [Privacy policy](https://www.seeles.ai/privacy-policy)

## License

MIT. See [LICENSE](LICENSE).
