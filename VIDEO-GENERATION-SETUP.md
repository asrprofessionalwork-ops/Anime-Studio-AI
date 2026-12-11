# V19 AI Video Generation — self-hosted setup

V19 adds a real text-to-video route to the existing V18 studio. It sends prompts to a ComfyUI server that you control, waits for the configured video workflow, then copies the generated MP4/WebM/GIF into the studio output folder for preview and download. This is different from V18's procedural 2D animatic renderer.

## Required infrastructure

1. Run ComfyUI on a GPU machine/server that you control.
2. Install a compatible text-to-video model and its required custom nodes (examples include Wan, LTX-Video, or HunyuanVideo; compatibility depends on the workflow and ComfyUI version).
3. Load the workflow and test it inside ComfyUI.
4. Export it as **API format** JSON (not the normal UI workflow JSON).
5. Replace the literal prompt values in the API workflow with these placeholders where appropriate:
   - `{{PROMPT}}` — positive text prompt
   - `{{NEGATIVE_PROMPT}}` — negative prompt
   - `{{SEED}}` — random seed unless the user supplied one
   - `{{WIDTH}}`, `{{HEIGHT}}` — requested dimensions
   - `{{FRAMES}}` — requested seconds × 16, bounded by the server
   - `{{SECONDS}}` — requested seconds
6. Save that JSON on the Infinity media server, for example `workflows/video_api.json`.
7. Set the environment variables below and restart the Infinity server.

```env
COMFYUI_URL=http://127.0.0.1:8188
COMFYUI_VIDEO_WORKFLOW=/app/workflows/video_api.json
COMFYUI_VIDEO_TIMEOUT=1800
```

The ComfyUI workflow must expose its final output through a node returning a `videos` or `gifs` output with an `.mp4`, `.webm`, or `.gif` file. The integration polls ComfyUI history and retrieves the resulting media using its `/view` endpoint.

## Important limitations

- This repository does not bundle ComfyUI, model weights, custom nodes or a GPU.
- The feature will correctly report that it is not configured until a reachable ComfyUI server and valid API workflow are supplied.
- Text-to-video models need substantial GPU memory and can be slow/expensive to host. A normal 4 GB RAM laptop or typical Android phone cannot run these models locally.
- Generate short shots (1–12 seconds) and assemble multiple shots into a longer episode. This is the practical approach for current video models.
- Character identity consistency, prompt adherence, temporal stability and audio are model/workflow dependent. The current integration generates silent video clips; use the existing audio and episode render tools for sound and assembly.
- Do not expose an unauthenticated ComfyUI endpoint to the public internet. Put it behind private networking or authenticated access.

## API

- `GET /api/video/status` — reports configuration and ComfyUI reachability.
- `POST /api/video/generate` — submits a prompt and returns a generated clip URL.

Example request:

```json
{
  "prompt": "Anime cinematic shot of a ninja running over rooftops in the rain",
  "negative_prompt": "blurry, distorted, text, watermark",
  "seconds": 5,
  "width": 832,
  "height": 480
}
```
