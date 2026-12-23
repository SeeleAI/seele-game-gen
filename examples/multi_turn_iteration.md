# Several rounds of changes

The project from the first round has finished.

**User:** The jumping feels heavy. And I want coins.

This changes the same game, so it keeps the same `project_id`. The prompt covers only the change.

```
continue_project
  project_id: "<project_id>"
  prompt: "Make jumping lighter: a higher jump, faster rise and more control in the air.
           Add coins along the platforms and a counter in the top left."
```

**Agent:** I'm making jumping lighter and adding coins. Same link as before: {project_url}

**User:** Also add a boss.

The project is still building, and `continue_project` would fail. The agent waits.

**Agent:** The last change is still in progress. I'll add the boss as soon as it's done.

When `get_project` says `finished`:

```
continue_project
  project_id: "<project_id>"
  prompt: "Add a boss at the end of the level: a stone golem with two attacks that the
           player can dodge, and three hits to beat it."
```

**User:** Now make me a racing game.

**Agent:** As a new project, or as a mode in this platformer?

**User:** New one.

That calls `create_project` again and gives a new `project_id`. The platformer stays in `list_projects`.
