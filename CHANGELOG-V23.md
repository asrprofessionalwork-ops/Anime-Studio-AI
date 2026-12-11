# V23 — AI diagnostics and tutorial repair

- Fixed page navigation metadata for the AI Video Generator view; unknown views no longer throw while updating the page header.
- Reworked the Tutorial page into a guided setup that explains the separate language-model and video-model dependencies.
- Added a guided-session entry point and live service diagnostics using `/api/ai/status` and `/api/video/status`.
- Corrected obsolete Gemini setup wording; the app uses its single Infinity AI identity and a configured language model.
- Settings connection test now verifies an actual configured language model instead of treating a healthy web server as proof that AI is ready.
- Clarified that procedural MP4 rendering and model-generated AI video are different capabilities.

## Remaining external requirements
A real language model must be configured with `INFINITY_MODEL_URL` and `INFINITY_MODEL_NAME` (or detected local Ollama/llama.cpp). Real video generation requires a reachable ComfyUI server and API workflow. This patch improves diagnostics and UX; it does not provision GPU/model services.
