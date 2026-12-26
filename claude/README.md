# Seele Projects for Claude

Check the status of games in your Seele account without leaving Claude. See which projects are running, review the latest build and find out how much Koin you have left.

This plugin is **read-only**. It cannot create, edit or stop projects, upload files, generate media or spend Koin. Viewing a project does not start a job.

## Connect

Select Seele Projects in the Claude directory once available. Choose **Connect**, sign in to Seele and review the permissions before allowing access. Use the account that owns your projects. No API key is required.

[OAuth setup, permissions and troubleshooting](OAUTH.md) explains how to connect, check your account and revoke access. If you already use the Seele API key plugin, keep the two connections in separate sessions to avoid duplicate tools.

## Try these requests

- “Show my three most recent Seele projects and their status.”
- “Check my latest Seele build and show the project link and any available files.”
- “How much Koin do I have left in Seele?”

| Tool | What it returns |
| --- | --- |
| `list_projects` | Project names, IDs, status and links |
| `get_project` | Progress or the latest result, including available files and Koin used when reported |
| `get_koin_balance` | Remaining Koin in your account |

An older project may have a summary but no files that can be matched to its latest step. Open the project in Seele to inspect it. A finished status alone does not confirm a playable build.

[Privacy](https://www.seeles.ai/privacy-policy) · [Terms](https://www.seeles.ai/terms-of-service) · [Support](https://github.com/SeeleAI/seele-mcp/issues) · [License](LICENSE)
