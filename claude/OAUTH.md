# Connect Seele Projects to Claude

You need a Seele account. To check a build, use an account with an existing project. The directory plugin and its production endpoint must be available before you can connect. This guide covers the read-only OAuth connection.

## Sign in

1. In Claude, find **Seele Projects** in the directory and choose **Connect** for Seele. If your organization manages connectors, you may need an administrator to enable it.
2. If using a custom connector instead, enter the remote HTTP server URL `https://openapi.seeles.ai/mcp/claude` and choose **Connect**. Use one connection at a time. Dynamic client registration requires no client secret from you.
3. In the browser, sign in on Seele. Check the account, app name and destination. Approve only a connection you just started. A desktop client may redirect to an app on your computer.
4. Check that the page shows project, file and Koin balance access. Offline access may also appear. If you see permissions to create projects or spend Koin, cancel and check the server URL.
5. Choose **Allow** and return to Claude. Ask “How much Koin is available in Seele?” and then “List my recent Seele projects.”

Keep passwords, API keys, authorization codes and tokens out of chat. Do not share the browser callback URL.

## What you authorize

- **Read access** (`claude:read`) lets Claude list projects, read a specific project's progress and available files, and check your Koin balance. It grants no changes or purchases.
- **Offline access** (`offline_access`), when requested and approved, lets the client refresh the connection without another sign-in. Without it, reconnect when the access token expires. Refreshing does not add tools.
- Seele receives the tool request, such as a project ID or pagination options. Results sent back to Claude can include project names, summaries, links, file metadata, available download URLs and Koin information. Treat these as private. Review the [Seele privacy policy](https://www.seeles.ai/privacy-policy) before connecting.

## Disconnect or change accounts

In your Seele profile, open **API Keys → Connected apps**, locate the connection and choose **Disconnect**. Confirm the action. Remove the connection in Claude as well. Reconnect with the intended account if you want to switch. Revocation stops future access through that connection. It does not delete existing projects or remove results already shown in chat.

The original Seele API key plugin uses a different endpoint ending in `/mcp`. Existing users do not need to migrate or delete their keys. If both versions appear, disable the one you are not using for that session.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Sign-in expired or the callback failed | Start a new connection in Claude. Finish in the same browser and keep the initiating client open. |
| No connection or 401 | Reconnect if access expired or was revoked. Check the URL ends in `/mcp/claude`. |
| Server not found or 404 | Check the full address and service availability. Do not fall back to the API key endpoint. |
| Missing project or empty list | Check the signed-in account and select the intended project from the list. |
| Missing files | Older builds may lack a matching step ID. Some plans limit downloads. Check the note and open the project in Seele. |
| Duplicate tools or a request for an API key | Check which plugin is active. Use only the OAuth connection for this guide. |

For [support](https://github.com/SeeleAI/seele-mcp/issues), include your client version and a redacted error. Omit credentials, account details, private URLs and project data. Report security issues [privately](https://github.com/SeeleAI/seele-mcp/security/advisories/new).
