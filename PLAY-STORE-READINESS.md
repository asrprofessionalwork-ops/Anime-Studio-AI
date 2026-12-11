# Anime Studio AI — Play Store readiness (V24 branded preparation)

## Branding included
- Product: Anime Studio AI
- Assistant: Infinity AI
- Creator credit: Made by Ayan Shaikh
- Support: asr.professionalwork@gmail.com (opens the user's email app)

## Release status
**This source package is not ready to upload to Google Play.** It is a branded web/PWA prototype with a Python API, not a signed Android App Bundle (`.aab`). The support and creator branding are included, but the underlying V23 limitations remain.

## Blocking work before a Play Store submission
1. Deploy a stable HTTPS production website and API; configure a real domain.
2. Implement server-side registration, login, sessions, per-user project ownership and authorization. Current projects are browser-local; API job and media routes are not safely isolated by user.
3. Move media and job state to durable storage and a production database/queue. Do not expose private user uploads or generated media as public static files.
4. Configure and operate the language-model and video-generation services. The package does not include GPU capacity, model weights or a free unlimited inference service.
5. Finish the end-to-end creation workflow, including automatic prompt-to-scenes orchestration, image generation, audio mixing, retries, cancellation and recovery. The existing long-form builder accepts manually supplied shot prompts and does not guarantee a complete film from one prompt.
6. Add privacy policy, terms, support process, data retention/deletion, account deletion (if accounts are introduced), consent and accurate Google Play Data safety disclosures.
7. Build an Android Trusted Web Activity or native Android wrapper only after the production HTTPS site is stable. Configure a unique package ID, app icons, Digital Asset Links, signing key and target SDK required by Play at submission time.
8. Test on physical Android devices, including low-memory devices, interrupted networks, background/foreground transitions, large uploads/downloads, accessibility and crash recovery.
9. Complete Play Console developer verification, app content declarations, age/content rating, closed testing and review requirements applicable at submission time.

## Important product limitation
Unlimited free AI video generation cannot be promised with zero-cost infrastructure. GPU compute, storage and bandwidth have real operating costs. Do not advertise unlimited generation unless capacity and funding genuinely support it.

## Current checks
- Python syntax check: run `python -m py_compile engine/server.py engine/blender_scene.py`.
- This does not verify deployment, model connectivity, Android compatibility, security or end-to-end generation.

## Next engineering milestone
Build and test the production backend and account/privacy boundary first. Then deploy the HTTPS web app. Only after that create the Android wrapper and signed `.aab`.
