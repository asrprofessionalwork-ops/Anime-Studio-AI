# Anime Studio AI V21 — Infinity AI hybrid studio

Anime Studio AI V21 is a deployable source package for a browser/PWA creative studio. It consolidates the existing Infinity AI chat, story/scene planning, character tools, audio tools, procedural episode renderer, optional Blender preview, and ComfyUI short-clip text-to-video integration.

**This ZIP is source code, not a live hosted service.** A hosting account, model endpoint, GPU worker, model weights and secure production data services must be configured by the operator. It does not provide unlimited free GPU compute.

- Full feature inventory and limitations: `V21-FINAL-BUILD.md`
- Launch checklist: `V21-LAUNCH-CHECKLIST.md`
- Video workflow setup: `VIDEO-GENERATION-SETUP.md`
- Deployment environment: `.env.v21.example`

For local development, install Python 3.11+, FFmpeg and `engine/requirements.txt`, then run `uvicorn engine.server:app --host 127.0.0.1 --port 8765` from this folder and open `http://127.0.0.1:8765`.

Do not open `index.html` with `file://` and expect it to start a backend. Public users should open the deployed HTTPS website and install its PWA from Chrome.

## V22 long-form AI episode jobs
The AI Video Generator now supports scene-by-scene episode jobs. Enter one shot prompt per line and submit it; the server tracks progress and assembles generated clips. See `V22-RELEASE-NOTES.md`. This requires a reachable ComfyUI GPU workflow and persistent storage mounted at `/app/output` in production. It is not unlimited or free compute.
