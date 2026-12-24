# Changelog

## [1.0.1](https://github.com/SeeleAI/seele-mcp/releases/tag/v1.0.1) — 2026-12-24

### Added

- The Seele skill now guides agents to keep one operation ID per generation request. The Python CLI accepts `--operation-id` on `create` and `continue`, and `--resume` to resume an eligible paused request.
- When Koin runs out, the agent can show the balance, quote and shortfall when available. After a top-up, it asks which paused request to continue and waits for confirmation. See [Billing and recovery](docs/billing.md).
- Simplified Chinese, Japanese, French and Spanish READMEs with a language switcher.
- A featured game from the Seele Store, a read-only connection check and guides for [client setup and upgrades](docs/clients.md), [tools and the Python CLI](docs/tools.md).
- [Contribution guidelines](CONTRIBUTING.md) and [private security reporting instructions](SECURITY.md).

### Changed

- The skill now directs agents to check existing work after a timeout or a lost response. If the outcome is unclear, the agent should stop before submitting another paid request.
- Reorganized the English README around the game development workflow.
- Adopted the [Apache License 2.0](LICENSE) for the repository source code and updated both plugin manifests. See [NOTICE](NOTICE) for copyright and artwork attribution.

### Fixed

- Repeated job receipts no longer reopen completed jobs or add duplicate steps to local history.
- The Python CLI preserves the accepted job ID when polling fails, so users can check progress without starting another generation.

[All changes since 1.0.0](https://github.com/SeeleAI/seele-mcp/compare/9dfc8eb...v1.0.1) · [Generation and recovery #3](https://github.com/SeeleAI/seele-mcp/pull/3) · [Documentation and licensing #4](https://github.com/SeeleAI/seele-mcp/pull/4)
