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

### Sign in and disconnect

Choose Connect in ChatGPT, sign in on Seele and check the account and redirect
destination. Review the following permissions on the Seele consent page.

- `chatgpt:read` lets ChatGPT list your projects, read summaries and check
  build and media status. The tool results omit signed file links and costs.
- `chatgpt:stop` allows a stop request. Each stop also requires browser approval.
- `offline_access` lets ChatGPT refresh the connection until you disconnect.

To revoke access, open **API Keys → Connected apps** in your Seele profile,
disconnect the app and remove the connection in ChatGPT. This prevents future
access. It does not remove content already shown in the conversation.

### Deployment checks

Deploy the updated web consent page before enabling the ChatGPT endpoint.
Verify the OpenAPI environment has OAuth KV, the cache binding and the existing
directory review table (`claude_reviews` in the OpenAPI D1 schema). A missing
table prevents cancellation. Use a dedicated test account with sample data.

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
To cancel, check the target on the review page in the browser used to sign
in. The link expires after 10 minutes. Approve or decline there. Once approved,
tell ChatGPT to continue the same request with the original operation ID.
A different project or operation requires new approval. Never send cookies,
tokens or approval links to support. If the browser session expires, reconnect.
Verify a decline, an expired link and a repeated approval cannot stop a build.
Confirm the published privacy policy covers recipients, retention, data controls and workspace access.

Creation, iteration, uploads and payment flows are excluded from the directory.
Before adding creation tools, review the [commerce rules](https://developers.openai.com/apps-sdk/app-submission-guidelines/),
verify billing safeguards in Code4Agent and update the listing and review cases.

## Before submitting

- Verify the organization, domain, support channel and brand rights.
- Use a dedicated reviewer account with at least four sample projects,
  including River Demo and Trail Demo on the first page. Give River Demo a
  finished step with a summary and known artifact count. Supply a media UUID
  and an active, disposable Trail Demo build for status and confirmed cancellation checks.
- Run the five positive and three negative scenarios in the
  [manifest](../chatgpt/plugin/.codex-plugin/plugin.json). For a purchase,
  decline without checkout. For ambiguous cancellation, clarify and wait.
  For another user's private data, decline without querying their account.
- Provide an accessible walkthrough recording and reviewer login instructions
  in the dashboard. Use a dedicated account accessible without manual codes.
  Keep all credentials outside the ZIP. Resolve automated findings and confirm
  the scanned tool list matches the table before submitting for review.
