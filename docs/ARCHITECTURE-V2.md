# Anime Studio AI 2.0 — Hybrid, 3D-first architecture

## Product target
- Android + desktop browser control surface
- 3D anime production
- 30–40 minute episode target
- 1920×1080, 24 fps delivery profile
- Free/self-hosted components by default; optional cloud providers only when the user explicitly enables them
- Persistent project, asset, scene, job and render history

## Honest constraints
“Unlimited” means no per-episode app quota for work performed on the user's own hardware with reusable assets. It does **not** mean unlimited hosted GPU inference. Free cloud tiers can change, queue, throttle or disappear. Do not make a paid API mandatory, and do not describe cloud generation as unlimited/free. A 30–40 minute episode at 24 fps contains 43,200–57,600 frames, so production must be chunked and resumable. 1080p is a delivery target, not a promise of real-time rendering.

The previously described 4 GB RAM / HDD laptop is suitable for the browser control panel and lightweight planning, not serious local AI video generation. Android is a remote control/review client; the desktop worker renders. Until the desktop is upgraded or a separately funded GPU worker is available, use low-complexity reusable scenes and preview renders.

## Architecture

```text
Android / Desktop Web UI
          |
          v
FastAPI application (local desktop host)
          |------------------------------|
          v                              v
SQLite project + job DB            Asset store on disk
          |                              |
          v                              v
Episode planner                  Character / rig / set library
          |
          v
Resumable job queue
    |           |             |
    v           v             v
Blender      ComfyUI       Local TTS
worker       adapter       adapter
    |           |             |
    +-----------+-------------+
                v
       Scene outputs + audio
                |
                v
       FFmpeg assembly/mux
                |
                v
        1080p H.264 MP4
```

## Components

### 1. Frontend
- Keep the existing responsive web app as the Android/desktop control surface.
- Replace browser-only IndexedDB as the long-term source of truth once the local backend is installed.
- Keep JSON export/import as a portable backup path.
- UI must clearly label every provider connection as `not connected`, `local`, `free tier`, or `paid`.

### 2. Backend and persistence
- Python + FastAPI on the user's desktop.
- SQLite for projects, episodes, characters, scenes, shot lists, job state and provider settings.
- Filesystem asset store for uploaded references, Blender files, generated images, audio, frame sequences and final exports.
- Never put provider secrets in browser JavaScript. Keep secrets in local environment variables or OS secret storage.
- Job states: `queued`, `running`, `paused`, `failed`, `completed`, `cancelled`.
- Every job records inputs, model/workflow version, seed where supported, logs, output paths and retry count.

### 3. Story and shot planning
- Import TXT/MD first; add DOCX/PDF parsing in a later backend milestone.
- Convert screenplay into structured episode → scene → shot → dialogue JSON.
- Keep human approval checkpoints before expensive or lengthy jobs.
- Create shot durations and a timing budget so scene durations sum to the episode target.
- Reuse saved character, location, prop, lighting and camera IDs rather than regenerating them.
- Optional Ollama adapter for local script analysis. Local model availability and speed depend on hardware; it is not required for manual planning.

### 4. Reusable 3D production (the unlimited-cost-control path)
- Blender is the primary 3D scene, rigging, animation and rendering tool.
- Store each character as a reusable rigged asset with approved materials, expressions and animation actions.
- Store locations as reusable environment assets.
- Build a shot template library: dialogue two-shot, close-up, over-shoulder, walk cycle, establishing shot, reaction, etc.
- Generate episodes by staging existing assets and actions; create new bespoke animation only where needed.
- Render frame sequences to disk, not directly to a single fragile video file. Resume from the last completed frame/chunk after interruption.

### 5. Optional AI adapters
- ComfyUI local adapter for image/keyframe workflows and compatible video workflows. ComfyUI can run locally and exposes workflows/API; model choice, GPU memory and license terms must be checked per model.
- Optional cloud adapters are disabled by default. Before each cloud job, show provider, free quota/credit estimate if known, expiry/limits and whether a payment method is required. Never auto-upgrade or silently spend money.
- No single AI provider is a hard dependency for the core pipeline.

### 6. Voice and audio
- Store dialogue as structured lines linked to character IDs and shot IDs.
- Add a local TTS adapter (Piper-compatible) as a replaceable backend module; voice availability and license vary by model.
- Save generated audio as separate WAV files and keep timing metadata for subtitles and lip-sync.
- Use licensed/original music and sound assets; keep music/SFX as separate timeline tracks.

### 7. Rendering and delivery
- Blender renders shots to numbered image sequences at the selected output profile.
- Use low-resolution proxy renders for review; render final approved shots at 1920×1080.
- FFmpeg assembles shots, dialogue, music, SFX and subtitles into H.264 MP4.
- Keep scene-level intermediate files so a failed final mux does not require re-rendering the episode.
- Provide storage estimate and disk-space warning before full-resolution rendering.

## API outline (planned)
- `POST /api/projects` — create project
- `GET /api/projects` — list projects
- `POST /api/projects/{id}/scripts/import` — import script
- `POST /api/projects/{id}/episodes` — create episode with target duration/profile
- `POST /api/episodes/{id}/analyze` — create structured scene/shot plan
- `POST /api/episodes/{id}/jobs` — queue a production job
- `GET /api/jobs/{id}` — job status/logs
- `POST /api/jobs/{id}/pause` and `/resume` — resumable control
- `POST /api/episodes/{id}/render` — queue final assembly
- `GET /api/episodes/{id}/exports` — list output files

## Milestones
1. **MVP v2 UI (current package):** document hybrid architecture, set 1080p default, show episode target and honest integration status.
2. **Local backend:** FastAPI + SQLite + asset folder + browser connection + job queue.
3. **Blender worker:** reusable character/set templates, shot staging, proxy and final frame rendering, resumability.
4. **Audio worker:** dialogue timeline, local TTS, subtitles and mixdown.
5. **ComfyUI adapter:** optional local AI keyframes/video; reference image conditioning; provider-neutral job interface.
6. **MP4 delivery:** FFmpeg assembly, progress, storage checks, recovery and export history.
7. **Optional cloud adapters:** opt-in only, explicit quota and billing disclosure.

## Current package status
The current `index.html` remains a browser-only production planner. This v2 package updates the in-app architecture and production profile, but it does **not** yet ship the FastAPI backend, Blender worker, ComfyUI integration, TTS generation or true 30–40 minute MP4 rendering. Those are the next engineering milestones, not completed features.
