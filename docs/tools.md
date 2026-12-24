# Seele tools

The plugins connect your agent to the hosted [Seele MCP server](https://www.seeles.ai/mcp). Projects live in your Seele account. To work on a local project, first decide what material you want to share with the service. Installing the plugin does not connect it to a local engine editor.

## Projects

| Tool | When to use it |
|---|---|
| `create_project` | Start a **paid** project. Use `threejs`, `unity` or `unreal` for games. Unreal requires a paid plan. For standalone 3D assets, describe the asset and omit the engine. |
| `list_projects` | Find previous work in the connected account. |
| `get_project` | Follow the build, inspect its summary and check for available files. Use the returned project link to open it in Seele. |
| `continue_project` | Add a **paid** step to an existing project. Wait for the current step to end and keep the same `project_id`. |
| `stop_project` | Stop the active step after confirming with the user. Koin already used may still be charged. |

A typical build takes 2–30 minutes. Unity and Unreal builds can take longer. Respect `next_check_seconds` when polling. Inspect the summary and files before assuming a finished step produced a playable build. Downloads depend on your plan.

## References and media

| Tool | When to use it |
|---|---|
| `create_file_upload` | Prepare a reference upload of up to 25 MiB. PUT the file bytes using the returned URL and headers. Pass the resulting file ID with the project request. |
| `list_generation_models` | Check which media models, sizes and durations are available. |
| `generate_media` | Start a **paid** image or video generation. |
| `get_generation` | Check the existing media request by ID. |

## Account

Use `get_koin_balance` to check available Koin without starting a paid request. See [billing and recovery](billing.md) before retrying a failed or interrupted operation.

## Python CLI

The [Python client](../scripts/seele_client.py) uses Python 3 and the standard library. Set `SEELE_API_KEY` privately as described in [client setup](clients.md). From the repository root, inspect the installed commands without generating anything.

```sh
python3 scripts/seele_client.py --help
python3 scripts/seele_client.py create --help
python3 scripts/seele_client.py continue --help
```

- `recent` reads local history only. Use the workspace for the full account history.
- `status <job_id>` reads progress once. `wait <job_id>` polls the same job. A polling timeout can leave the job running.
- `upload <path>` returns a file ID for `--file-ids`.
- `create --prompt "<brief>" --engine threejs` and `continue <job_id> --prompt "<change>"` spend Koin. On versions with operation IDs, include `--operation-id` from the first submission as shown below.

### Operation IDs and recovery

Only use the following pattern if the installed help lists both `--operation-id` and `--resume`. Set `BRIEF` to your project description. The last command starts a **paid** build.

```sh
operation_id=$(python3 -c 'import uuid; print(uuid.uuid4())')
python3 scripts/seele_client.py create --operation-id "$operation_id" --prompt "${BRIEF:?Set BRIEF first}" --engine threejs --wait
```

Save the ID and original arguments. After an explicit low-balance pause, confirm the user wants to resume, then repeat **only the second command** with the original values and `--resume`. Generating a new UUID can start another paid request. For a new change, use a fresh operation ID.

If the installed client lacks these flags or the original values are unavailable, check the workspace before deciding what to do next. The CLI cannot check Koin, stop a project or generate a single image or video.
