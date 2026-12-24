# Koin and recovery

Installing the plugin and reading your balance, projects and generation status cost no Koin. Creating a project, adding a step or generating media can spend Koin. Check your [account settings](https://www.seeles.ai/koin), including automatic top-up, before starting.

Projects have no exact advance quote. For media, show the quote only when returned. If a paid plan is required, adding Koin alone may not unlock the selected feature.

## Low balance

1. On `INSUFFICIENT_KOIN`, pause. Keep the original tool, connection, operation ID, project ID if available, and all inputs including file IDs and model.
2. Show the available balance, quote and shortfall when provided. Offer [manual top-up](https://www.seeles.ai/koin).
3. If the user says they topped up, check `get_koin_balance`. An earlier quote or error may be stale. Ask which paused request to continue.
4. For clients supporting recovery, resume only after explicit confirmation. Use the same API key, tool, `operation_id` and inputs with `resume: true`. A different key, ID or request can start a separate charge. See [Python CLI](tools.md#operation-ids-and-recovery) for version-specific flags.

If a request is missing its original ID or inputs, or they have expired, stop and check the workspace. A changed request is a new paid action and requires separate approval.

## Lost responses and other errors

| What happened | Next step |
|---|---|
| Lost response, timeout or server error during submission | Inspect the original project or media status. If you lack an ID, check recent projects and the workspace. Never resubmit just because the response was lost. |
| `already_started` or `JOB_ALREADY_PROCESSING` | Inspect the active step. Wait for it to finish before deciding whether another change is needed. |
| `CONFIRM_RESUME` | Confirm the specific paused operation with the user before resuming. |
| Unknown billing status, reservation failure or `retryable: false` | Preserve the error and check the original status. These responses alone do not establish a need to top up. |
| `billing_failed` on media | Stop polling. Keep the generation ID and error for a private report. |
| `UNAUTHORIZED` | Check the key and connection. Replace a revoked key and inspect any work already submitted before starting more. |
| `RATE_LIMITED` | Wait before repeating a read. Check the original status before taking any paid action. |

If you suspect duplicate charges, keep timestamps and request identifiers private and follow the [reporting guide](../SECURITY.md).
