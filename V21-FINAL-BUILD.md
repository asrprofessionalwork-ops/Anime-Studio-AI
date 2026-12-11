# Anime Studio AI V21 — consolidated build

This release consolidates the existing studio, Infinity AI chat integration, story/scene planning, character editor, audio tools, procedural episode renderer, Blender preview integration, ComfyUI text-to-video integration, PWA shell and hybrid deployment configuration.

## What is implemented in this source package

- Responsive browser studio and installable PWA shell.
- Infinity AI chat endpoint using a configured private OpenAI-compatible model server, Ollama or llama.cpp.
- Story-to-scene generation using that configured language model.
- Character profiles and project editing in the browser workspace.
- Existing audio generation/upload and episode rendering routes.
- Optional Blender 3D preview route.
- ComfyUI API workflow integration for short AI video clips (1–12 seconds per generation request).
- Capability and health endpoints that distinguish configuration from verified inference.
- Docker deployment starter and environment-variable configuration.

## Not implemented / not verified — do not advertise these as available

- No cloud account, domain, hosting service, GPU fleet, model weights or storage bucket is provisioned by this ZIP.
- No production Google/email sign-in or account-level project isolation.
- No managed database or cross-device project synchronization; browser project state remains local.
- No durable distributed queue, autoscaling, or restart-safe multi-scene generation jobs.
- No fully automated image-generation backend in this release.
- No verified 30–40 minute fully AI-generated episode pipeline. Existing episode rendering and short AI video clips are different workflows; do not label procedural animatics as AI-generated footage.
- No guarantee of unlimited, instant or free generation. Compute, storage and bandwidth must be funded and capacity-provisioned.

## Launch blockers before public users

1. Deploy API and frontend behind HTTPS.
2. Configure a private language model endpoint.
3. Provision a GPU worker and install a compatible ComfyUI video model/workflow.
4. Run real end-to-end chat, video, audio and export acceptance tests.
5. Add authentication, authorization, tenant-isolated database and private object storage.
6. Add durable scene-level jobs, progress, retries, checkpoints and final assembly for long-form output.
7. Add monitoring, backups, abuse prevention, capacity controls and an operating budget.

## Start locally for development

Install Python 3.11+, FFmpeg and dependencies from `engine/requirements.txt`, then run:

```bash
uvicorn engine.server:app --host 127.0.0.1 --port 8765
```

Open `http://127.0.0.1:8765`. Opening `index.html` as a `file://` URL cannot start a backend process. End users should use the deployed HTTPS website/PWA, not a local HTML file.

## Deployment configuration

Copy `.env.v21.example` to the hosting provider's secret/environment settings. Never commit credentials or expose model/ComfyUI endpoints directly to the public internet. See `V21-LAUNCH-CHECKLIST.md` and `VIDEO-GENERATION-SETUP.md`.
