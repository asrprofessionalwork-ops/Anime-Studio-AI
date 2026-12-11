# V21 launch checklist

## Operator setup
- [ ] Create an HTTPS hosting account and domain.
- [ ] Deploy this Docker application.
- [ ] Set `INFINITY_MODEL_URL` and `INFINITY_MODEL_NAME` to a private, authenticated model gateway.
- [ ] Provision a GPU worker; install ComfyUI and a compatible video model.
- [ ] Set `COMFYUI_URL` and `COMFYUI_VIDEO_WORKFLOW` as server-side secrets/configuration.
- [ ] Restrict network access to the model and ComfyUI services; do not expose them publicly.
- [ ] Set `INFINITY_ALLOWED_ORIGINS` only if frontend and API are on separate origins.
- [ ] Test `/api/health`, `/api/capabilities`, `/api/ai/status` and `/api/video/status`.
- [ ] Generate a real AI clip, play it, download it, and verify the file.
- [ ] Verify audio generation, episode rendering and project export.

## Required before accepting public accounts
- [ ] Google OAuth and email/password authentication with secure password hashing and verified email.
- [ ] Server-side authorization on every project, asset and job operation.
- [ ] Managed database and private object storage with tenant isolation.
- [ ] Durable job queue, worker leases, retries, checkpoints and cancellation.
- [ ] Long-form scene manifest, per-scene generation, continuity references and final audio/video assembly.
- [ ] Monitoring, backups, rate/abuse controls, privacy policy and incident response.
- [ ] GPU/storage/bandwidth budget sized for expected concurrent usage.

## Android PWA test
1. Open the deployed HTTPS URL in Chrome on Android.
2. Use the browser menu to install/add the app.
3. Open the installed app and confirm navigation, upload, preview and download.
4. Test on mobile data and Wi-Fi.
5. Close and reopen it; confirm expected project persistence.

## Acceptance criteria
A green configuration/status endpoint is not proof of generation. Mark a capability production-ready only after a real end-to-end test on the deployed environment. Never claim unlimited/free/instant capacity unless the operator has provisioned and funded enough resources to support that promise.
- [ ] For V22 long-form AI episode jobs, mount persistent storage at `/app/output` and verify job records/media survive a restart.
- [ ] Test cancellation between scenes and restart recovery with a multi-scene test job.
