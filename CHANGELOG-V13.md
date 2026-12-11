# V13 — First-run onboarding, account identity and app-readiness foundation

- Added a first-launch, four-step welcome tutorial with progress and skip controls.
- Added replay control on the Tutorial page.
- Added optional Google sign-in using Google Identity Services and server-side ID-token verification against the configured OAuth client ID.
- Added PWA manifest, service worker and app icon.
- Added Play Store architecture and release roadmap.

Limitations: Google sign-in does not sync user projects; the app still uses a local Python renderer and is not directly uploadable to Google Play. A production hosted backend, Android wrapper/AAB, privacy policy, data safety disclosures and device testing are still required.
