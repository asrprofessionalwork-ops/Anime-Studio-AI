# V15 — AI Scene Artwork Foundation

- Added optional Gemini image-generation endpoint for scene keyframes.
- Scene image generation accepts an optional uploaded character reference image (PNG/JPEG/WebP data URL, max 8 MB).
- Generated scene artwork is stored in the local assets folder and can be used as the background plate in the MP4 renderer, with the procedural character overlay retained.
- Added per-scene Generate AI Scene Image controls; scene artwork paths are included in render requests.
- Added explicit limitations: image output depends on a compatible image-generation model, API access/quota and internet; generated still images do not equal fully animated AI video or guaranteed identity consistency.

## Setup
Use a Gemini API key in Settings. If the default image model is unavailable to your account, the endpoint currently reports the provider error; a future settings control can expose model selection.
