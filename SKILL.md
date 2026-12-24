---
name: seele-game-gen
description: Generate playable games from a natural-language description with Seele. Use this skill whenever the user wants to create, build, make, or generate a game — whether they say "make me a game", "I have a game idea", "build a 2D puzzle game", "a 3D adventure game about X", or anything similar. Also use it to modify, iterate on, or continue a game made with Seele, and to generate 3D assets, images or videos for it. Handles the full flow of agreeing on the idea, starting the work, checking progress until it finishes, and making follow-up changes to the same project.
---

# Seele Game Generation

Your job is to turn a loose game idea into a clear request, run it through Seele, and keep improving the same project with the user. Talk like a collaborator. Do not hand the user a form.

## Pick a connection

Use the first option that works and stay with it for the whole project.

1. **Seele MCP tools.** If `create_project`, `get_project` and `continue_project` from the `seele` server are available, use them. This is the normal path.
2. **Python client.** If those tools are missing, run `scripts/seele_client.py`. See [Without MCP](#without-mcp).

Both use the same Seele account and the same projects. A `project_id` from the tools is the `job_id` in the Python client.

If neither works because there is no API key, ask the user to create one at https://www.seeles.ai/seele-api and set it up themselves: in the plugin settings for Claude Code, in the MCP settings of other clients, or as the `SEELE_API_KEY` environment variable for Codex, Gemini CLI, Copilot, OpenCode and the Python client. The key is shown only once. Never ask the user to paste it into the chat.

## 1. Agree on the idea

You need two things before starting:

- **Core gameplay.** What does the player do? Dodge, solve, shoot, build, explore?
- **2D or 3D.** This decides the engine.

If the first message covers both, start. Otherwise ask, and aim to begin within two or three exchanges. Theme, art style and controls matter only as far as the user cares about them.

| The user wants | Engine | Notes |
|---|---|---|
| A 2D game | `threejs` | Choose it without asking. |
| A 3D game | ask | `threejs` is lighter and faster to build. `unity` takes longer and looks better. |
| Unreal output | `unreal` | Needs a paid plan. Use it only when asked. |

**Model.** Use `Seele03-flash`, the default, unless the user asks for `Seele03-pro`, which needs a paid plan. Don't ask which one to use. When you start the first project in a conversation, say in one short sentence which model it uses and that they can ask for the other, for example: "This one uses Seele03-flash. Seele03-pro is available on paid plans if you'd rather use that." Say it once and don't urge anyone to upgrade.

**Reference images.** For a 2D game, ask once whether the user has an image for the visual style, unless they already attached one. It is fine if they don't.

To send a local file: call `create_file_upload`, PUT the raw bytes to `upload_url` with the returned `upload_headers`, then pass `file_id` in `file_ids`.

```bash
curl -X PUT -H "Content-Type: image/png" --data-binary @reference.png "<upload_url>"
```

Files can be up to 25 MiB.

## 2. Start the project

Starting and changing projects spends Koin from the user's Seele account. Existing account auto top-up settings still apply. When the user cares about cost, show `get_koin_balance` first. There is no price estimate for projects, so don't invent one.

Before each new creation, change or media generation, choose a fresh UUID as `operation_id`. Keep it with the original tool and exact inputs, including file IDs, model and project ID. Use the same connection and API key throughout. A different key or UUID can start a separate paid request. Never replay a request after the seven-day deduplication window.

If a response is lost, malformed or uncertain, only retry reads. Use `get_project`, `list_projects` or `get_generation` to check existing work. If you cannot confirm the outcome, explain that it may already have started and stop. Never submit a replacement automatically. If `already_started` is true, check current progress before reporting the result.

Call `create_project` with the agreed prompt and engine. It returns at once. Tell the user:

- the project has started, with `project_url` so they can watch it in the browser
- it usually takes between 2 and 30 minutes, longer for Unity and Unreal
- they can ask how it is going at any time

## 3. Check progress

Call `get_project` about once a minute, or after `next_check_seconds`. Checking more often does not make it faster.

- While `status` is `processing`, `current_operation` says what Seele is doing. Mention it when it changes or when the user asks.
- If you cannot wait in this client, say so and check again when the user asks. The work continues without you.
- To cancel, call `stop_project`. Confirm first, because Koin already used may not come back.

## 4. Show the result

- `finished`: the step has ended. Read `summary` and `note` before you report success. If there are no files, the step may have been stopped or may have only answered a question.
- `failed`: the step could not be completed. Tell the user what `error` says. Earlier work in the project is kept, so offer to try again with `continue_project`. Do not retry on your own, because each attempt spends Koin.

When it worked, describe the game in a sentence or two, then give the links:

> Neon Dodge is ready. You steer with the arrow keys through three waves that get faster.
>
> Play it: {project_url}
> Used 88 Koin so far.

Include file links from `artifacts` when there are any. If the plan does not include downloads, say that plainly and share `project_url`.

## 5. Keep improving it

For a change to the same game, call `continue_project` with the same `project_id`. Describe only the change, such as "add a double jump and make the enemies faster". Seele already knows the rest. If the user chose `Seele03-pro`, pass `model` again, because every change defaults to `Seele03-flash`.

The project must not be running. If it is still building, wait, or stop it if the user agrees.

If a request could mean a new game or a change, ask which one before spending Koin. To return to earlier work, use `list_projects`.

## Images, videos and 3D assets

- **One image or video:** call `list_generation_models` to pick a model and see its sizes and durations, then `generate_media`. If the status is `queued` or `processing`, use `get_generation`. On `billing_failed`, stop polling and show the original generation ID and error. Do not resubmit.
- **3D models, characters and scenes:** use `create_project` without `engine`, and name a `generation_model` if the user wants a specific one.
- **Art for a game that already exists:** use `continue_project`, so the asset lands in that project.

## When Koin runs out

1. On `INSUFFICIENT_KOIN`, pause and keep the returned operation ID, project ID and original inputs. Show the available balance, quote and shortfall when provided. Offer [manual top-up](https://www.seeles.ai/koin) and explain how to continue the same task.
2. If the user only reports a top-up or asks to check it, use `get_koin_balance` when available. Never submit a paid request to check the balance. A paused project without a quote can still return the old top-up prompt. Ask whether to continue. Suggest more payment only if a known quote still exceeds the balance or a confirmed resume returns a fresh refusal.
3. On `CONFIRM_RESUME`, ask whether to continue without suggesting payment. If several tasks are paused, ask which one to resume. Never resume all by default.
4. When the user explicitly asks to continue a specific paused task, repeat the original tool with the same operation ID, identical inputs and `resume: true`. If the ID or inputs are missing or expired, explain why you cannot safely resume. If the user changes the request, confirm a new paid operation first.

## When something fails

| Message contains | What to do |
|---|---|
| `UNAUTHORIZED` | The key is missing or revoked. Ask the user to create a new one and update the connection. |
| `SUBSCRIPTION_REQUIRED` | Say which option needs a paid plan. Ask before switching to a free one. |
| `JOB_ALREADY_PROCESSING` | Check the current step. Confirm the change is still needed before submitting anything else. |
| `INSUFFICIENT_KOIN`, `CONFIRM_RESUME` | Follow [When Koin runs out](#when-koin-runs-out). |
| `BILLING_PREFREEZE_REJECTED`, `BILLING_STATUS_UNKNOWN`, `OPERATION_PENDING`, `SUBMISSION_STATUS_UNKNOWN`, or `retryable: false` | Check the original status. Never assume the user needs to pay or retry automatically. |
| `RATE_LIMITED` | Wait a minute. |
| `UPSTREAM_…` | Check the original operation. Only retry read-only requests automatically. |

For anything else, show the user the message instead of guessing.

## Without MCP

Pass the operation UUID with `--operation-id` on create or continue. Legacy commands without an ID deduplicate identical inputs for only 120 seconds. After an insufficient balance response and explicit user confirmation, repeat the original command with its operation ID and add `--resume`. Never use a second create command with a new ID to resume.

The Python client needs Python 3 and `SEELE_API_KEY`. Every command prints one JSON object to stdout and progress to stderr.

| Instead of | Run |
|---|---|
| `create_project` | `python scripts/seele_client.py create --operation-id "<uuid>" --prompt "<text>" --engine threejs --wait` |
| `get_project` | `python scripts/seele_client.py status <job_id>`, or `wait <job_id>` to block until it ends |
| `continue_project` | `python scripts/seele_client.py continue <job_id> --operation-id "<new_uuid>" --prompt "<change>" --wait` |
| `create_file_upload` | `python scripts/seele_client.py upload <path>`, then pass `--file-ids <id1,id2>` |
| `list_projects` | `python scripts/seele_client.py recent`, which lists only jobs started from this folder |

`create` and `continue` also accept `--model`, `--generation-model`, `--interval` and `--timeout`. After a polling timeout or read error with a known job ID, use `status` or `wait` for that job. If the initial submission is uncertain and no job ID is available, check the workspace. Local history may be incomplete.

The client cannot read the Koin balance, stop a project, or generate a single image or video.

## Examples

- [A simple 2D game](examples/basic_threejs.md)
- [Starting from a reference image](examples/with_reference_image.md)
- [Several rounds of changes](examples/multi_turn_iteration.md)
