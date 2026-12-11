# Anime Studio AI V20 — Cloud-first hybrid foundation

## Product target

- One Infinity AI assistant.
- Installable website/PWA for Android, desktop and tablet.
- Cloud-first operation so end users do not install Python, FFmpeg, ComfyUI or model weights.
- Optional self-hosted GPU workers can be connected later through the same backend.
- Projects have no artificial maximum runtime in the product data model. Actual generation throughput remains bounded by available compute, storage, model limits and network capacity.
- No credits, subscriptions or user-facing payment flow are introduced by this starter.

## Important deployment truth

This repository is deployable application source, not a hosted service. It does not provision a domain, database, GPU, model weights, cloud account, object storage or operating budget. Free unlimited high-quality video generation cannot be guaranteed without funded, sufficient compute. If capacity is unavailable, a real production system must report that honestly rather than fabricate a completed result.

Opening `index.html` with `file://` cannot launch the Python API or GPU workers. Users must open the deployed HTTPS website. The frontend now gives a clear error instead of the generic browser `Failed to fetch` when a local file has no configured backend URL.

## Current V20 implementation status

- Existing V19 frontend and studio preserved.
- Frontend `apiFetch` explains the `file://` limitation and gives a useful backend connection error.
- FastAPI health endpoint identifies V20 and deployment mode.
- `/api/capabilities` reports whether chat model configuration and ComfyUI workflow/reachability are present. This is a configuration check, not proof of successful inference.
- Existing text-to-video integration still uses a configured ComfyUI API workflow and generates short clips (1–12 seconds per request).
- Existing episode renderer can assemble its supported scene outputs, but a durable distributed long-form generation queue, persistent job database, account authentication, per-user cloud storage isolation, and production autoscaling are NOT implemented in this package.

## Intended production topology

1. Static HTTPS/PWA frontend.
2. Authenticated API gateway (this FastAPI service is a starter and currently does not implement account authentication).
3. Managed relational database for users, projects, scene records and job metadata.
4. Private object storage for reference images, generated clips, audio and final MP4s.
5. Durable queue (Redis-backed queue or managed task queue) for scene-level generation jobs.
6. GPU worker pool with model capability registration and health checks.
7. Optional self-hosted worker connector using authenticated outbound registration; do not expose ComfyUI directly to the public internet.
8. Render workers for audio mixing, clip assembly, subtitles and final exports.

## Hybrid routing policy

- Cloud GPU pool is the default worker pool because no user-owned hardware is assumed.
- Optional private/self-hosted workers can register later.
- Route only to workers advertising the required model, workflow version, resolution and memory capability.
- Use idempotent job IDs, leases, retries with backoff, checkpoints and per-scene output manifests.
- Keep jobs durable across browser closure and API restarts.
- If capacity is exhausted, do not claim the output exists. Capacity policy and funding must be established by the operator before public launch.

## Deployment

Build and run the included Docker service using `Dockerfile`, or deploy it to a container host. Configure:

- `INFINITY_MODEL_URL` and `INFINITY_MODEL_NAME` for a private OpenAI-compatible language-model server.
- `COMFYUI_URL` and `COMFYUI_VIDEO_WORKFLOW` for a compatible ComfyUI video worker and API-format workflow.
- `INFINITY_ALLOWED_ORIGINS` with the exact HTTPS frontend origin(s) if frontend and API are on different origins.
- `ANIME_STUDIO_DEPLOYMENT_MODE=cloud-first-hybrid`.

The API and inference endpoints must be protected by authentication/network controls before public launch. Do not put secrets in frontend JavaScript or commit `.env` files.

See `V20-DEPLOYMENT-CHECKLIST.md` and `.env.v20.example`.
