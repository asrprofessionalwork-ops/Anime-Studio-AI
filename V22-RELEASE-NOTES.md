# Anime Studio AI V22 — long-form AI scene jobs

V22 adds a persistent, scene-by-scene AI episode job pipeline on top of V21.

## New working source features
- `POST /api/episodes/ai-jobs`: submit up to 240 AI shot prompts, each 1–12 seconds.
- `GET /api/episodes/ai-jobs/{job_id}`: read progress and final MP4 result.
- `GET /api/episodes/ai-jobs`: list the latest 50 jobs.
- `POST /api/episodes/ai-jobs/{job_id}/cancel`: request cancellation between shots.
- SQLite stores job definitions and progress in `output/ai_episode_jobs.sqlite3`.
- The background worker generates each shot through the configured ComfyUI workflow, retains completed shot files, and concatenates them with FFmpeg.
- The AI Video Generator UI includes a long-form prompt-per-shot workflow and polls progress without requiring the tab to remain open for the GPU generation request.

## Important limits
- The queue is persistent on a single server process/disk; it is not a distributed queue and does not autoscale.
- Deploy on a host with a persistent disk mounted for the app's `output/` directory. Ephemeral filesystems lose job records and generated media on redeploy.
- On process restart, an in-flight shot is retried; completed clips are reused.
- Every scene is still generated as a separate 1–12 second clip. Character continuity depends on what the configured model/workflow supports; the app does not magically guarantee identity consistency.
- A 30–40 minute episode requires many clips and substantial GPU time. This code removes the short single-request episode cap but does not guarantee practical runtime, quality, free service, unlimited throughput or instant completion.
- Authentication, tenant-isolated accounts, cloud project sync, Google OAuth, image generation and managed cloud GPU provisioning remain unimplemented.

## Deploy
1. Deploy the Docker app.
2. Mount persistent storage at `/app/output`.
3. Configure private `COMFYUI_URL` and `COMFYUI_VIDEO_WORKFLOW` values.
4. Ensure the workflow outputs MP4/WebM/GIF video nodes in ComfyUI history.
5. Verify a real clip, then a multi-scene episode, on the deployed GPU worker.

## API sample
```json
{
  "title": "Pilot Episode",
  "scenes": [
    {"title":"Opening", "prompt":"Wide anime establishing shot of a coastal city at sunrise", "seconds":8, "width":832, "height":480},
    {"title":"Hero", "prompt":"Close-up of the protagonist looking toward the horizon", "seconds":8, "width":832, "height":480}
  ]
}
```
