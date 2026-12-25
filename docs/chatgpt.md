# Seele for the ChatGPT directory

The [directory package](../chatgpt/plugin/) uses the Codex ZIP layout in
[OpenAI's submission guide](https://developers.openai.com/plugins/deploy/submission).
It has a separate remote endpoint. Existing Claude Code and Codex installations
keep their API key setup. Never paste a key into ChatGPT.

## Build the directory ZIP

From the repository root, run the following commands with Python 3 and Node.js 22.
The package only includes the two public manifests and the logo derived from
the repository's [brand asset](../assets/icon.svg). No server code or secrets
are needed.

```sh
python3 chatgpt/package.py
unzip -t chatgpt/dist/seele.zip
node chatgpt/check.mjs --test
node chatgpt/check.mjs
```

The two discovery checks require deployed endpoints. They do not log in or
call a tool. The ZIP always targets production.

## Server integration

Code4Agent owns both endpoints in the existing OpenAPI Worker. The general
`/mcp` endpoint continues to support coding agents. The directory uses
`/mcp/chatgpt` on the same host with a separate OAuth audience. It accepts
OAuth only and requires the existing Seele OAuth storage binding.

| Environment | Resource |
|---|---|
| Test | `https://test-openapi.seeles.ai/mcp/chatgpt` |
| Production | `https://openapi.seeles.ai/mcp/chatgpt` |

Before release, test DCR, S256 PKCE, refresh, denial, disconnect and reconnect
in ChatGPT. Verify a token from either resource fails on the other. Test
desktop and mobile with synthetic accounts, including an inaccessible project.
Check the [OAuth configuration](../chatgpt/plugin/.mcp.json) against the
deployed discovery documents and [authentication guide](https://developers.openai.com/apps-sdk/build/auth/).

## Tool review

| Tool | Effect and review rationale |
|---|---|
| `list_projects` | Reads a bounded page of the connected account's projects. |
| `get_project` | Reads one project and counts artifacts, without downloading them. |
| `get_generation` | Reads one media request's status by UUID. |
| `stop_project` | Destructive. Request explicit confirmation first. A stop request can discard work and does not guarantee a refund. Check status after an uncertain response. |

All four tools operate inside the connected account. None publishes content.
Verify host approval prompts for cancellation. Confirm the published privacy
policy covers recipients, retention, data controls and workspace access.

Creation, iteration, uploads and payment flows are excluded from the directory.
Before adding creation tools, review the [commerce rules](https://developers.openai.com/apps-sdk/app-submission-guidelines/),
verify billing safeguards in Code4Agent and update the listing and review cases.

## Before submitting

- Verify the organization, domain, support channel and brand rights.
- Use a dedicated reviewer account with at least four sample projects,
  including River Demo and Trail Demo on the first page. Give River Demo a
  finished step with a summary and known artifact count. Supply a media UUID
  and a disposable active build for status and confirmed cancellation checks.
- Run the five positive and three negative scenarios in the
  [manifest](../chatgpt/plugin/.codex-plugin/plugin.json). For a purchase,
  decline without checkout. For ambiguous cancellation, clarify and wait.
  For another user's private data, decline without querying their account.
- Provide an accessible walkthrough recording and reviewer login instructions
  in the dashboard. Use a dedicated account accessible without manual codes.
  Keep all credentials outside the ZIP. Resolve automated findings and confirm
  the scanned tool list matches the table before submitting for review.
