# Seele for the ChatGPT directory

The [directory package](../chatgpt/plugin/) uses the Codex ZIP layout in
[OpenAI's submission guide](https://developers.openai.com/plugins/deploy/submission).
It has a separate remote endpoint. Existing Claude Code and Codex installations
keep their API key setup. Never paste a key into ChatGPT.

## Run locally

From the repository root with Node.js 22, npm and Python 3, run

```sh
cd chatgpt
npm ci
npm test
npm run package
unzip -t dist/seele.zip
npx wrangler@4 deploy --dry-run --outdir dist/worker
```

The SDK tests use an in-process Seele service and synthetic accounts. They
exercise Streamable HTTP without real sign-in, generation or cancellation.
Only the two manifests and the logo derived from the repository's
[brand asset](../assets/icon.svg) enter the ZIP. Uploading the ZIP does not
deploy the Worker.

## Connect the service

1. Reserve a dedicated HTTPS hostname. The proposed host is
   `chatgpt-mcp.seeles.ai`. Keep the Worker origin, plugin URL, OAuth URLs
   and issuer consistent. Bind the public hostname only to the gateway.
2. Bind `SEELE` privately to a dedicated deployment of the Seele OpenAPI
   Worker. The service name in [Wrangler](../chatgpt/wrangler.jsonc) is a
   proposed name. Configure its OAuth issuer allowlist in
   `apps/openapi/src/oauth/server.ts` to map the new origin to the matching
   Seele sign-in site. Configure OAuth storage and the associated consent
   service to read the same authorization requests. Verify revocation.
   Keep test accounts and storage separate from production.
3. The private service implements the **same** canonical resource at
   `https://chatgpt-mcp.seeles.ai/mcp`. It must validate token audience,
   expiry, revocation, user access and the `seele` scope before serving data.
   Never substitute another public MCP endpoint or a shared API key.
   The gateway uses Seele's colon-delimited OAuth token format to exclude
   legacy API keys. This format check alone cannot authenticate a user.
   The tool catalog contains no account data. A fresh SDK client authenticates
   each tool call with the private service.
4. Check the discovery URLs with `node check.mjs` after routing the host.
   Test DCR, authorization code with S256 PKCE, resource binding, refresh,
   denial, expiry, disconnect and reconnect from ChatGPT. Confirm another
   user's project ID is inaccessible. Test desktop and mobile.
   See [OpenAI authentication](https://developers.openai.com/apps-sdk/build/auth/).
5. Verify rate limits, request-size limits and redaction at both services.
   Never log OAuth headers, approval codes, prompts or tool responses.
   Review summary text as untrusted project content. The gateway returns
   project names, IDs, workspace URLs, status, optional timestamps, summaries,
   artifact counts and polling hints. It omits raw file URLs, payment
   instructions and upstream error payloads. Confirm published privacy
   disclosures cover processing, recipients, retention, deletion and controls.

## Tool review

| Tool | Effect and review rationale |
|---|---|
| `list_projects` | Reads a bounded page of the connected account's projects. |
| `get_project` | Reads one project and counts artifacts, without downloading them. |
| `get_generation` | Reads one media request's status by UUID. |
| `stop_project` | Destructive. Request explicit confirmation first. A stop request can discard work and does not guarantee a refund. Check status after an uncertain response. |

All four tools operate inside the connected account. None publishes content.
Only reads are marked idempotent. Confirmation fields are model inputs.
Verify host approval prompts for writes and enforce permissions in the service.

The default directory package excludes `create_project` and `continue_project`.
The optional handlers require confirmation and a stable UUID per operation.
**Keep PREPAID_ONLY false** until the service enforces existing entitlements,
disables automatic top-ups and payment flows for these calls, and deduplicates
replayed IDs. The flag controls discovery and execution, not billing.
Before enabling, review the [commerce rules](https://developers.openai.com/apps-sdk/app-submission-guidelines/),
update the listing and tests, and revise the packaging guard. Never retry
an uncertain build automatically.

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
