<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> · <a href="README.ja.md">日本語</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a>
</p>

[![Seele MCP](assets/banner.svg)](https://www.seeles.ai/mcp/zh)

# Seele MCP

Seele MCP 将你常用的 AI 编程助手接入 Seele 游戏开发平台。独立开发者和小型工作室可以在同一个云端项目中设计玩法、生成素材、打磨操作手感，为游戏发行做准备。

**Three.js · Unity · Unreal Engine** · [Apache-2.0](LICENSE)

[Seele MCP 官网](https://www.seeles.ai/mcp/zh) · [获取 API Key](https://www.seeles.ai/seele-api) · [API](https://www.seeles.ai/docs/api) · [更新指南](docs/clients.md#updates)

## 作品展示

**[Ashen River Bend: Old Whispers](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)** · Seele Official

<a href="https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117"><img src="assets/ashen-river-bend/cover.png" width="35.5%" alt="封面上的沼泽与发光符文"><img src="assets/ashen-river-bend/town.jpg" width="32%" alt="骑手进入边陲小镇"><img src="assets/ashen-river-bend/trail.jpg" width="32%" alt="骑马穿过旷野"></a>

在这款西部叙事 RPG 中，你将深入边陲沼泽寻找线索。低语逐渐侵蚀理智，你的选择也将改变镇民的命运。

[查看商店页与演示视频 →](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)

## 快速开始

[创建 Seele API Key](https://www.seeles.ai/seele-api) 后立即妥善保存。密钥只显示一次，请勿发到聊天中或提交到代码仓库。

### 1. 连接编程助手

选择一个客户端即可。Claude Code 和 Codex 插件会连接 Seele 托管的 MCP 服务，并内置 [Skill](SKILL.md)。其他客户端可以通过 Streamable HTTP 直接连接。

<details open>
<summary>Claude Code</summary>

```text
/plugin marketplace add SeeleAI/seele-mcp
/plugin install seele@seele
/plugin configure seele@seele
```

在 Claude Code 中依次运行以上命令，在配置提示框中输入密钥。

</details>

<details>
<summary>Codex</summary>

在启动 Codex 的环境中设置 `SEELE_API_KEY`。在终端运行以下命令，然后开启新会话。

```sh
codex plugin marketplace add SeeleAI/seele-mcp
codex plugin add seele@seele
```

</details>

<details>
<summary>Cursor</summary>

将 `seele` 配置合并到 `~/.cursor/mcp.json`。把 `<SEELE_API_KEY>` 替换为你的密钥，并妥善保管该文件。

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

[全部客户端与独立 Skill](docs/clients.md) · [Gemini CLI](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [GitHub Copilot](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [OpenClaw](docs/clients.md#openclaw) · [Hermes](docs/clients.md#hermes)

### 2. 验证连接，不消耗 Koin

> 查看我的 Seele Koin 余额和最近的项目。只读取已有数据，不要创建或修改任何内容。

你会看到余额和项目列表，列表可以为空。若出现 `UNAUTHORIZED`，请检查客户端能否读取正确的密钥，然后重新连接。

## 从制作到试玩

1. **确定核心玩法。** 说明玩家的主要操作、成长方式和目标引擎。如有美术参考图，可以一并上传。启动生成会消耗 Koin。
2. **试玩并记录问题。** 打开项目链接查看进度。完成后，检查操作手感、难度和视觉反馈。
3. **继续修改原项目。** 说明需要修改和保留的内容。等上一步结束后，让编程助手沿用原来的 `project_id`。
4. **准备发行。** 在 Seele 中检查结果和可用文件。发布前请核对当前套餐的下载权限与商用条款。

## 工具与 Koin 消耗

| 操作 | MCP | Koin |
|---|---|---|
| 创建或修改项目 | `create_project`, `continue_project` | 消耗 |
| 生成图片或视频 | `generate_media` | 消耗 |
| 列出项目或查看详情 | `list_projects`, `get_project` | 不消耗 |
| 查看模型或媒体任务状态 | `list_generation_models`, `get_generation` | 不消耗 |
| 查询余额 | `get_koin_balance` | 不消耗 |
| 准备上传或停止任务 | `create_file_upload`, `stop_project` | 不消耗 |

安装免费。项目生成前没有精确报价，开始前请核对账号的自动充值设置。停止任务后，已消耗的 Koin 不保证退还。

**余额不足怎么办？** 先查看余额和可用报价，按需[手动充值](https://www.seeles.ai/koin)。若客户端支持恢复，请明确指定要继续的原任务，并沿用同一密钥、操作 ID 和输入参数。

**连接中断怎么办？** 先查原项目或媒体任务的状态。请求可能已被受理，结果不明时请勿重新提交。

[计费与任务恢复](docs/billing.md) · [工具参考](docs/tools.md) · [Python CLI](docs/tools.md#python-cli)

## 社区与许可

[参与贡献](CONTRIBUTING.md) · [反馈问题](https://github.com/SeeleAI/seele-mcp/issues) · [私密报告安全漏洞](SECURITY.md) · [更新记录](CHANGELOG.md)

本仓库源代码采用 [Apache License 2.0](LICENSE)。Seele 托管服务的使用和生成内容的权利归属以服务条款为准。

[服务条款](https://www.seeles.ai/terms-of-service) · [隐私政策](https://www.seeles.ai/privacy-policy) · [NOTICE](NOTICE)
