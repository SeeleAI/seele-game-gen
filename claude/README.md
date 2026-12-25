# Seele for Claude

Follow your Seele game projects from Claude. Check your balance, inspect a build and open the project in Seele. With game creation enabled for your connection, you can start a playable game and request changes to the same project.

## Connect

Connect Seele in Claude and sign in on the Seele website. Review the account and permissions before approving. This plugin uses OAuth at `https://openapi.seeles.ai/mcp/claude`. Never share a key or token in chat. You can remove the connection in your Seele account settings.

Use one Seele connection per session. If you already use the API key plugin from Seele's marketplace, disable it before testing this version to avoid duplicate tools. You can switch back without deleting the key.

## Try it

- “Show my recent Seele projects and check the latest build.”
- “How much Koin do I have left?”
- With generation enabled, “Build a 2D platformer where the player jumps between moving islands.”

## Costs and data

Reading status or balance does not start a paid job. Creating or changing a game spends Koin. Prices vary and your account's auto top-up may charge your payment method. Review the exact request in the browser you used to connect before authorizing a paid action. Approval expires after ten minutes. Stopping work may leave Koin already spent.

Seele receives your tool inputs, including prompts, project identifiers and any references you choose to upload. Projects are stored in your Seele account. Only upload files you have permission to share. This plugin does not offer standalone media generation.

[Privacy](https://www.seeles.ai/privacy-policy) · [Terms](https://www.seeles.ai/terms-of-service) · [Support](https://github.com/SeeleAI/seele-mcp/issues) · [License](LICENSE)
