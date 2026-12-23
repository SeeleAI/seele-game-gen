# Starting from a reference image

**User:** Make a 2D platformer that looks like this. `./forest.png`

The gameplay, the 2D format and the image are all there, so the agent can start.

```
create_file_upload
  filename: "forest.png"
  content_type: "image/png"
  size: 482133
```

The result has `file_id`, `upload_url` and `upload_headers`. Send the file within 15 minutes:

```bash
curl -X PUT -H "Content-Type: image/png" --data-binary @forest.png "<upload_url>"
```

```
create_project
  prompt: "A 2D side-scrolling platformer in the style of the reference image: a misty
           pine forest with soft light. Run and jump, collect fireflies, reach the cabin."
  engine: "threejs"
  file_ids: ["<file_id>"]
```

In a chat client that cannot send HTTP requests, describe the image in the prompt instead, and tell the user that the file itself was not sent.
