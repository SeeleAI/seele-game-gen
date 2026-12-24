<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <strong>Français</strong> · <a href="README.es.md">Español</a>
</p>

[![Seele MCP](assets/banner.svg)](https://www.seeles.ai/mcp/fr)

# Seele MCP

Seele MCP relie votre agent de programmation IA à la plateforme de création de jeux Seele. Les développeurs indépendants et les petits studios peuvent concevoir les mécaniques de jeu, générer des ressources et peaufiner le même projet dans le cloud jusqu’à sa sortie.

**Three.js · Unity · Unreal Engine** · [Apache-2.0](LICENSE)

[Site de Seele MCP](https://www.seeles.ai/mcp/fr) · [Obtenir une clé API](https://www.seeles.ai/seele-api) · [API](https://www.seeles.ai/docs/api) · [Guide de mise à jour](docs/clients.md#updates)

## Jeu à découvrir

**[Ashen River Bend: Old Whispers](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)** · Seele Official

<a href="https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117"><img src="assets/ashen-river-bend/cover.png" width="35.5%" alt="Illustration de couverture avec une rune lumineuse dans le marais"><img src="assets/ashen-river-bend/town.jpg" width="32%" alt="Un cavalier entre en ville"><img src="assets/ashen-river-bend/trail.jpg" width="32%" alt="Traversée des prairies à cheval"></a>

Dans ce RPG narratif, suivez des indices à travers les marais du Far West. Des murmures ébranlent votre raison et vos choix changent le destin des habitants.

[Fiche du jeu et vidéo de gameplay →](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)

## Démarrage rapide

[Créez une clé API Seele](https://www.seeles.ai/seele-api) et conservez-la en lieu sûr dès qu’elle apparaît. Elle ne s’affiche qu’une fois. Gardez-la hors des conversations et des dépôts de code.

### 1. Connecter votre agent

Choisissez un seul client. Les extensions Claude Code et Codex se connectent au serveur MCP hébergé par Seele et incluent la [compétence](SKILL.md). Les autres clients peuvent se connecter directement via Streamable HTTP.

<details open>
<summary>Claude Code</summary>

```text
/plugin marketplace add SeeleAI/seele-mcp
/plugin install seele@seele
/plugin configure seele@seele
```

Exécutez ces commandes dans Claude Code. Saisissez la clé dans la fenêtre de configuration.

</details>

<details>
<summary>Codex</summary>

Définissez `SEELE_API_KEY` dans l’environnement qui lance Codex. Exécutez ces commandes dans le terminal, puis ouvrez une nouvelle session.

```sh
codex plugin marketplace add SeeleAI/seele-mcp
codex plugin add seele@seele
```

</details>

<details>
<summary>Cursor</summary>

Ajoutez l’entrée `seele` dans `~/.cursor/mcp.json`. Remplacez `<SEELE_API_KEY>` par votre clé et gardez ce fichier privé.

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

[Tous les clients et installation de la compétence seule](docs/clients.md) · [Gemini CLI](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [GitHub Copilot](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [OpenClaw](docs/clients.md#openclaw) · [Hermes](docs/clients.md#hermes)

### 2. Vérifier la connexion sans dépenser de Koin

> Affiche mon solde de Koin et mes projets récents sur Seele. Consulte uniquement les données existantes. Ne crée et ne modifie rien.

Vous devriez voir un solde et une liste de projets, qui peut être vide. Si le message `UNAUTHORIZED` apparaît, vérifiez que le client a accès à la bonne clé, puis reconnectez-le.

## De la première version aux tests de jeu

1. **Définissez la boucle de jeu.** Décrivez les actions du joueur, sa progression et le moteur à utiliser. Vous pouvez joindre une image de référence. Le lancement de la génération consomme des Koin.
2. **Testez le jeu.** Suivez l’avancement depuis le lien du projet. Une fois la génération terminée, évaluez les commandes, la difficulté et les réactions visuelles du jeu.
3. **Affinez le même projet.** Précisez ce qui doit changer et ce qu’il faut conserver. Une fois l’étape précédente terminée, demandez à l’agent de réutiliser le même `project_id`.
4. **Préparez la sortie.** Vérifiez le résultat et les fichiers disponibles dans Seele. Avant la publication, consultez les conditions de téléchargement et d’utilisation commerciale de votre offre.

## Outils et consommation de Koin

| Opération | MCP | Koin |
|---|---|---|
| Créer ou modifier un projet | `create_project`, `continue_project` | Oui |
| Générer une image ou une vidéo | `generate_media` | Oui |
| Lister ou consulter les projets | `list_projects`, `get_project` | Non |
| Consulter les modèles ou l’état d’un média | `list_generation_models`, `get_generation` | Non |
| Consulter le solde | `get_koin_balance` | Non |
| Préparer un envoi ou arrêter une tâche | `create_file_upload`, `stop_project` | Non |

L’installation est gratuite. Le coût exact d’un projet n’est pas connu à l’avance. Vérifiez les paramètres de recharge automatique de votre compte avant de lancer la génération. L’arrêt d’une tâche ne garantit pas le remboursement des Koin déjà dépensés.

**Solde insuffisant ?** Vérifiez le solde et le devis éventuel, puis [rechargez votre compte](https://www.seeles.ai/koin) si nécessaire. Si votre client permet la reprise, confirmez explicitement la tâche à reprendre. Conservez la même clé, le même identifiant d’opération et les mêmes paramètres.

**Connexion interrompue ?** Vérifiez d’abord l’état du projet ou du média. La demande a peut-être déjà été acceptée. En cas de doute, ne la renvoyez pas.

[Facturation et reprise](docs/billing.md) · [Guide des outils](docs/tools.md) · [Python CLI](docs/tools.md#python-cli)

## Communauté et licence

[Contribuer](CONTRIBUTING.md) · [Signaler un bug](https://github.com/SeeleAI/seele-mcp/issues) · [Signaler une faille en privé](SECURITY.md) · [Historique](CHANGELOG.md)

Le code source de ce dépôt est sous [licence Apache 2.0](LICENSE). Les conditions d’utilisation de Seele régissent les services hébergés et les droits sur les contenus générés.

[Conditions d’utilisation](https://www.seeles.ai/terms-of-service) · [Confidentialité](https://www.seeles.ai/privacy-policy) · [NOTICE](NOTICE)
