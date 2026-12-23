# A simple 2D game

**User:** I want to make a simple game where you dodge asteroids.

The gameplay is clear, but it could be 2D or 3D.

**Agent:** 2D from above, like the arcade classic, or 3D?

**User:** 2D, like the arcade one.

2D means `threejs`. The skill asks once about a reference image.

**Agent:** Do you have an image for the visual style? If not, I'll go with a retro look.

**User:** No, retro is good.

```
create_project
  prompt: "A 2D top-down arcade game. The player pilots a small spaceship and dodges
           asteroids of different sizes and speeds. Retro look, arrow keys to steer,
           score goes up with time survived."
  engine: "threejs"
```

**Agent:** It's building. You can watch it here: {project_url}. This usually takes between 2 and 30 minutes.

`get_project` reports `processing` a few times, then `finished` with a summary and files.

**Agent:** The game is ready. You steer with the arrow keys, and the asteroids get faster every 30 seconds.

Play it: {project_url}

Want to change anything, such as the speed or the controls?
