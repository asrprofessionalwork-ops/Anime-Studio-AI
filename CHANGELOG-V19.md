# V19 — Real AI Video Generation Integration

- Added a dedicated AI Video Generator workspace in the UI.
- Added self-hosted ComfyUI connection/status endpoint.
- Added text-to-video job submission, polling, output retrieval and MP4/WebM/GIF preview/download.
- Supports configurable API-format workflows with prompt, negative prompt, seed, width, height, frames and seconds placeholders.
- Preserved the existing V18 Infinity chat, project editor, character library, audio generation, procedural animation and 3D preview.
- Requires the operator to install and configure ComfyUI, compatible video model weights, workflow/custom nodes and GPU infrastructure. No video model weights or hosted GPU are bundled.
- This is an actual generative-video integration, but not a bundled, plug-and-play video model or deployed GPU service.
