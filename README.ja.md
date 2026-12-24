<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <strong>日本語</strong> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a>
</p>

[![Seele MCP](assets/banner.svg)](https://www.seeles.ai/mcp/ja)

# Seele MCP

Seele MCP は、AI コーディングエージェントとゲーム開発プラットフォームの Seele をつなぎます。個人開発者や小規模なスタジオが、同じクラウドプロジェクトでゲームの仕組みを作り、素材を生成し、リリースに向けて操作感を磨けます。

**Three.js · Unity · Unreal Engine** · [Apache-2.0](LICENSE)

[Seele MCP 公式サイト](https://www.seeles.ai/mcp/ja) · [API キーを取得](https://www.seeles.ai/seele-api) · [API](https://www.seeles.ai/docs/api) · [更新方法](docs/clients.md#updates)

## 注目の作品

**[Ashen River Bend: Old Whispers](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)** · Seele Official

<a href="https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117"><img src="assets/ashen-river-bend/cover.png" width="35.5%" alt="沼地にルーン文字が浮かぶカバーアート"><img src="assets/ashen-river-bend/town.jpg" width="32%" alt="馬に乗って辺境の町に入る場面"><img src="assets/ashen-river-bend/trail.jpg" width="32%" alt="草原を馬で進む場面"></a>

西部の辺境に広がる沼地で手がかりを追う物語重視の RPG。ささやきが正気をむしばむ中、あなたの選択が町の人々の運命を変えます。

[ストアページとプレイ映像を見る →](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)

## クイックスタート

[Seele の API キーを作成](https://www.seeles.ai/seele-api)し、表示されたらすぐに安全な場所に保存してください。キーの表示は一度だけです。チャットやリポジトリに含めないでください。

### 1. エージェントを接続する

クライアントを 1 つ選びます。Claude Code と Codex のプラグインには [スキル](SKILL.md) が含まれ、Seele がホストする MCP サーバーに接続できます。ほかのクライアントからは Streamable HTTP で直接接続できます。

<details open>
<summary>Claude Code</summary>

```text
/plugin marketplace add SeeleAI/seele-mcp
/plugin install seele@seele
/plugin configure seele@seele
```

Claude Code で上のコマンドを順に実行し、設定画面でキーを入力します。

</details>

<details>
<summary>Codex</summary>

Codex を起動する環境で `SEELE_API_KEY` を設定します。ターミナルで次のコマンドを実行し、新しいセッションを開始します。

```sh
codex plugin marketplace add SeeleAI/seele-mcp
codex plugin add seele@seele
```

</details>

<details>
<summary>Cursor</summary>

`~/.cursor/mcp.json` に `seele` の設定を追加します。`<SEELE_API_KEY>` を実際のキーに置き換え、ファイルは非公開にしてください。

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

[全クライアントとスキル単体の設定](docs/clients.md) · [Gemini CLI](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [GitHub Copilot](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [OpenClaw](docs/clients.md#openclaw) · [Hermes](docs/clients.md#hermes)

### 2. Koin を消費せずに接続を確認する

> Seele の Koin 残高と最近のプロジェクトを表示してください。既存データの読み取りだけを行い、作成や変更はしないでください。

残高とプロジェクト一覧が表示されます。一覧が空でも問題ありません。`UNAUTHORIZED` が表示されたら、クライアントが正しいキーを読み込めるか確認し、再接続してください。

## 制作からプレイテストまで

1. **基本のゲームサイクルを決める。** プレイヤーの操作、成長の仕組み、使用するエンジンを伝えます。参考画像があれば添付できます。生成を開始すると Koin を消費します。
2. **プレイテストを行う。** プロジェクトのリンクから進捗を確認します。完了したら操作感や難易度、操作に対する視覚的な反応を確かめます。
3. **同じプロジェクトを調整する。** 変更する点と残す点を伝えます。前の処理が完了したら、同じ `project_id` を使うように依頼します。
4. **リリースに備える。** Seele で成果物と利用可能なファイルを確認します。公開前に、契約プランのダウンロード条件と商用利用条件を確認してください。

## ツールと Koin の消費

| 操作 | MCP | Koin |
|---|---|---|
| プロジェクトの作成・変更 | `create_project`, `continue_project` | あり |
| 画像・動画の生成 | `generate_media` | あり |
| プロジェクトの一覧・詳細の確認 | `list_projects`, `get_project` | なし |
| モデル・メディアの生成状況の確認 | `list_generation_models`, `get_generation` | なし |
| 残高の確認 | `get_koin_balance` | なし |
| アップロードの準備・処理の停止 | `create_file_upload`, `stop_project` | なし |

インストールは無料です。プロジェクトの生成費用は事前に確定できません。生成前にアカウントの自動チャージ設定を確認してください。処理を停止しても、消費済みの Koin が戻るとは限りません。

**残高が足りない場合** 残高と見積額があればその金額を確認し、必要に応じて[チャージ](https://www.seeles.ai/koin)してください。再開に対応したクライアントでは、元のキー、操作 ID、入力内容を維持し、どの処理を再開するか明示してください。

**接続が切れた場合** まず元のプロジェクトやメディアの処理状況を確認してください。受け付け済みの可能性があるため、結果が不明なまま再送しないでください。

[課金と処理の再開](docs/billing.md) · [ツールリファレンス](docs/tools.md) · [Python CLI](docs/tools.md#python-cli)

## コミュニティとライセンス

[貢献ガイド](CONTRIBUTING.md) · [不具合の報告](https://github.com/SeeleAI/seele-mcp/issues) · [脆弱性を非公開で報告](SECURITY.md) · [変更履歴](CHANGELOG.md)

このリポジトリのソースコードには [Apache License 2.0](LICENSE) が適用されます。Seele のホスティングサービスの利用と生成コンテンツに関する権利は利用規約に従います。

[利用規約](https://www.seeles.ai/terms-of-service) · [プライバシーポリシー](https://www.seeles.ai/privacy-policy) · [NOTICE](NOTICE)
