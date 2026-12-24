# Connect and update Seele

For the ChatGPT directory integration and its deployment requirements, see the [ChatGPT guide](chatgpt.md).

Use one connection per client. The [quick start](../README.md#quick-start) covers Claude Code, Codex and Cursor. The plugins include the [skill](../SKILL.md), which guides the agent through creation and iteration. A remote MCP connection provides the tools directly.

[Create a key](https://www.seeles.ai/seele-api) and save it privately. For clients that read `SEELE_API_KEY`, supply it to the process that starts your agent. For a temporary Bash session you can use a hidden prompt.

```bash
read -rs -p 'Seele API key: ' SEELE_API_KEY
export SEELE_API_KEY
```

Start the client from that shell. Background services and desktop apps may use a separate environment. Check the connection by asking for your Koin balance without starting a generation.

## Remote clients

### Gemini CLI, GitHub Copilot and OpenCode

Run just the command for your client. In a POSIX shell, the single quotes keep the variable reference intact.

```bash
# Gemini CLI
gemini mcp add --scope user --transport http --header 'Authorization: Bearer ${SEELE_API_KEY}' seele https://openapi.seeles.ai/mcp

# GitHub Copilot CLI. Copilot in VS Code reads the same settings.
copilot mcp add --transport http --header 'Authorization: Bearer ${SEELE_API_KEY}' seele https://openapi.seeles.ai/mcp

# OpenCode
opencode mcp add seele --url https://openapi.seeles.ai/mcp --header 'Authorization=Bearer {env:SEELE_API_KEY}'
```

### OpenClaw

Set `SEELE_API_KEY` in OpenClaw’s private `~/.openclaw/.env` file. Then register, restart and check the connection.

```bash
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

Open [connectors in Claude](https://claude.ai/customize/connectors), select **Add**, then **Add custom connector**. Paste `https://openapi.seeles.ai/mcp`, choose API key as the sign-in method, and use the `Authorization` header with the value `Bearer <SEELE_API_KEY>`.

### Any other MCP client

Connect to `https://openapi.seeles.ai/mcp` over Streamable HTTP, with the header `Authorization: Bearer <SEELE_API_KEY>`. If your client cannot set that header, send the key as `x-api-key`.

| Client | Settings |
|---|---|
| Cline | `cline mcp add seele https://openapi.seeles.ai/mcp --transport http --header "Authorization: Bearer $SEELE_API_KEY" --yes` |
| Antigravity | `agy mcp add --type http -H "Authorization: Bearer $SEELE_API_KEY" seele https://openapi.seeles.ai/mcp` |
| Kiro | `~/.kiro/settings/mcp.json`, in the same format as [Cursor](../README.md#quick-start) |
| Zed | `context_servers` in the settings file, with the same `url` and `headers` |

Keep any file that contains your key out of version control.

The Cline and Antigravity commands expand the variable locally and may store the key in the client settings. Keep those settings private. This repository does not provide the account sign-in flow for ChatGPT.

### Standalone skill

For an agent that already has the MCP connection but lacks the skill, run the following command.

```sh
npx skills add SeeleAI/seele-mcp
```

## Updates

Keep the existing API key and connection settings. Unless you also installed a plugin or skill, remote MCP updates only require reconnecting if your client cached the old tools.

| Installation | How to update |
|---|---|
| [Claude Code](https://code.claude.com/docs/en/plugins/install) | Run `claude plugin marketplace update seele` and `claude plugin update seele@seele`, then run `/reload-plugins` in Claude Code. |
| [Codex](https://developers.openai.com/plugins/build/plugins) | Run `codex plugin marketplace upgrade seele` and start a new session. |
| [Standalone skill](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) | Run `npx skills update seele-game-gen` in the installation scope. |
| Git checkout | Run `git pull --ff-only` on the default branch with a clean working tree. |

If the client still shows old tools, reconnect and verify with a balance check. See [billing and recovery](billing.md) before resuming a pending request.
