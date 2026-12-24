<p align="center">
  <a href="README.md">English</a> · <a href="README.zh-CN.md">简体中文</a> · <a href="README.ja.md">日本語</a> · <a href="README.fr.md">Français</a> · <strong>Español</strong>
</p>

[![Seele MCP](assets/banner.svg)](https://www.seeles.ai/mcp/es)

# Seele MCP

Seele MCP conecta tu agente de programación de IA con la plataforma de desarrollo de juegos de Seele. Los desarrolladores independientes y los estudios pequeños pueden crear mecánicas, generar recursos y pulir el mismo proyecto en la nube antes del lanzamiento.

**Three.js · Unity · Unreal Engine** · [Apache-2.0](LICENSE)

[Sitio de Seele MCP](https://www.seeles.ai/mcp/es) · [Obtener una clave API](https://www.seeles.ai/seele-api) · [API](https://www.seeles.ai/docs/api) · [Guía de actualización](docs/clients.md#updates)

## Juego destacado

**[Ashen River Bend: Old Whispers](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)** · Seele Official

<a href="https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117"><img src="assets/ashen-river-bend/cover.png" width="35.5%" alt="Portada con una runa luminosa en el pantano"><img src="assets/ashen-river-bend/town.jpg" width="32%" alt="Un jinete entra en el pueblo"><img src="assets/ashen-river-bend/trail.jpg" width="32%" alt="Travesía a caballo por la pradera"></a>

Sigue las pistas por los pantanos del Lejano Oeste en este RPG narrativo. Los susurros minan tu cordura y tus decisiones cambian el destino de los habitantes del pueblo.

[Ver la ficha del juego y el vídeo de la partida →](https://www.seeles.ai/store/game/fb216f76-31bd-4266-8dc4-9dec31dbd117)

## Inicio rápido

[Crea una clave API de Seele](https://www.seeles.ai/seele-api) y guárdala en un lugar seguro en cuanto aparezca. Solo se muestra una vez. Mantenla fuera de los chats y de los repositorios de código.

### 1. Conecta tu agente

Elige un cliente. Los complementos de Claude Code y Codex se conectan al servidor MCP alojado por Seele e incluyen la [habilidad](SKILL.md). Los demás clientes pueden conectarse directamente mediante Streamable HTTP.

<details open>
<summary>Claude Code</summary>

```text
/plugin marketplace add SeeleAI/seele-mcp
/plugin install seele@seele
/plugin configure seele@seele
```

Ejecuta estos comandos en Claude Code. Introduce la clave cuando se abra el cuadro de configuración.

</details>

<details>
<summary>Codex</summary>

Define `SEELE_API_KEY` en el entorno desde el que inicias Codex. Ejecuta estos comandos en la terminal y abre una sesión nueva.

```sh
codex plugin marketplace add SeeleAI/seele-mcp
codex plugin add seele@seele
```

</details>

<details>
<summary>Cursor</summary>

Añade la entrada `seele` a `~/.cursor/mcp.json`. Sustituye `<SEELE_API_KEY>` por tu clave y mantén el archivo en privado.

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

[Todos los clientes e instalación de la habilidad por separado](docs/clients.md) · [Gemini CLI](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [GitHub Copilot](docs/clients.md#gemini-cli-github-copilot-and-opencode) · [OpenClaw](docs/clients.md#openclaw) · [Hermes](docs/clients.md#hermes)

### 2. Comprueba la conexión sin gastar Koin

> Muéstrame mi saldo de Koin y mis proyectos recientes en Seele. Solo consulta los datos existentes. No crees ni modifiques nada.

Verás tu saldo y una lista de proyectos que puede estar vacía. Si aparece `UNAUTHORIZED`, comprueba que el cliente tenga acceso a la clave correcta y vuelve a conectarlo.

## De la primera versión a las pruebas de juego

1. **Define la mecánica principal.** Explica qué hace el jugador, cómo progresa y qué motor quieres usar. Puedes adjuntar una imagen de referencia. Iniciar la generación consume Koin.
2. **Prueba el juego.** Abre el enlace del proyecto para seguir el progreso. Una vez que termine la generación, evalúa los controles, la dificultad y la respuesta visual.
3. **Mejora el mismo proyecto.** Indica qué quieres cambiar y qué debe conservarse. Cuando termine el paso anterior, pide al agente que reutilice el mismo `project_id`.
4. **Prepara el lanzamiento.** Revisa el resultado y los archivos disponibles en Seele. Antes de publicar, consulta las condiciones de descarga y uso comercial de tu plan.

## Herramientas y consumo de Koin

| Operación | MCP | Koin |
|---|---|---|
| Crear o modificar un proyecto | `create_project`, `continue_project` | Sí |
| Generar una imagen o un vídeo | `generate_media` | Sí |
| Consultar la lista o los detalles de proyectos | `list_projects`, `get_project` | No |
| Consultar los modelos o el estado de una generación multimedia | `list_generation_models`, `get_generation` | No |
| Consultar el saldo | `get_koin_balance` | No |
| Preparar una subida o detener una tarea | `create_file_upload`, `stop_project` | No |

La instalación es gratuita. Los proyectos no tienen un presupuesto exacto por adelantado. Revisa los ajustes de recarga automática de tu cuenta antes de generar contenido. Detener una tarea no garantiza la devolución de los Koin ya gastados.

**¿Saldo insuficiente?** Consulta tu saldo y el presupuesto si está disponible. [Recarga tu cuenta](https://www.seeles.ai/koin) si es necesario. Si el cliente permite reanudar tareas, confirma expresamente qué solicitud quieres reanudar. Conserva la misma clave, el mismo identificador de operación y los mismos parámetros.

**¿Se interrumpió la conexión?** Comprueba primero el estado del proyecto o de la generación multimedia. Es posible que la solicitud ya se haya aceptado. Si no puedes confirmarlo, no la vuelvas a enviar.

[Facturación y reanudación](docs/billing.md) · [Guía de herramientas](docs/tools.md) · [Python CLI](docs/tools.md#python-cli)

## Comunidad y licencia

[Contribuir](CONTRIBUTING.md) · [Informar de un error](https://github.com/SeeleAI/seele-mcp/issues) · [Comunicar una vulnerabilidad en privado](SECURITY.md) · [Historial de cambios](CHANGELOG.md)

El código fuente de este repositorio está disponible bajo la [licencia Apache 2.0](LICENSE). Los servicios alojados por Seele y los derechos sobre el contenido generado se rigen por las condiciones del servicio.

[Condiciones del servicio](https://www.seeles.ai/terms-of-service) · [Privacidad](https://www.seeles.ai/privacy-policy) · [NOTICE](NOTICE)
