# Example: Multi-turn iteration on the same job

Demonstrates the `continue` flow, the important 409 guard, and how the agent carries `job_id` across turns.

## Conversation

**User (turn 1):** Let me play a 3D fruit-slicing game.

**Agent:** "3D works with `threejs` (faster) or `unity` (higher fidelity) — which would you prefer?"

**User:** threejs is fine.

```bash
python scripts/seele_client.py create \
  --prompt "A 3D first-person fruit-slicing game. The player slices fruits flying through the air by swinging a sword. Fast arcade pace, vibrant colors." \
  --engine threejs \
  --model Seele02-flash \
  --wait
```

→ finishes → agent presents the game. `job_id = job_xyz`.

---

**User (turn 2):** Nice! Can you make the fruits come in waves and add bombs I need to avoid?

**Agent (internal):** User wants to modify the *existing* game, not start over. Use `continue` on `job_xyz`. The job just finished, so it should be ready to continue. Describe the *change*, not the whole game.

```bash
python scripts/seele_client.py continue job_xyz \
  --prompt "Instead of a steady stream of fruit, spawn them in timed waves. Also introduce bombs mixed into the waves — slicing one ends the run." \
  --wait
```

→ finishes → agent presents the updated version using `summary`, `meta.platform_url`, and `artifacts[].urls`.

---

**User (turn 3):** Add a combo system.

```bash
python scripts/seele_client.py continue job_xyz \
  --prompt "Add a combo system: consecutive successful slices within 1 second increase a multiplier, resets on a miss." \
  --wait
```

---

## Handling the "continue too early" race

If the agent (or the user) calls `continue` while the job is still generating, the CLI surfaces this:

```json
{
  "ok": false,
  "error": {
    "code": "JOB_ALREADY_PROCESSING",
    "message": "job is still processing, continue is not allowed yet",
    "guidance": "The job is still generating. Wait for it to finish before calling continue."
  },
  "hint": "Call `seele_client.py wait job_xyz` first, then retry continue once finished."
}
```

The agent should then:

```bash
python scripts/seele_client.py wait job_xyz
# ...then retry the continue command.
```

## Recovering `job_id` after a context loss

If the agent loses track of the current `job_id` (e.g., a long conversation where the ID scrolled out), query local history:

```bash
python scripts/seele_client.py recent --limit 5
```

Returns the most recent jobs with their prompts, engines, and last known status — usually enough to identify "the one the user is talking about". If ambiguous, ask the user to confirm which job they mean before calling `continue`.

## Legacy note

Older local history may contain `game_id`. Treat that only as a compatibility alias if it refers to the same underlying v2 job. New instructions and user-facing references should use `job_id`.

## When *not* to use continue

If the user says something like "let's make a completely different game now" or "forget that one, I want to try X", **confirm first**:

> "Just to check — do you want a brand-new game, or keep iterating on the current one?"

For a new game, drop the current `job_id` and call `create` with a fresh prompt. Mixing unrelated requests into `continue` on the old job wastes the prior context and usually produces muddled results.
