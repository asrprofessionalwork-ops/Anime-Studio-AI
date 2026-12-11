# Android / Google Play release roadmap (V13)

## Important: this ZIP is not a Play Store upload package
V13 is still a local Windows app: its Python/FastAPI renderer runs on `127.0.0.1`. A Play Store app cannot rely on a Python server running on a user's PC. The web UI has a PWA manifest and service worker, but those do not by themselves make a Play Store AAB.

## Recommended production architecture
1. Separate the web UI from the local Python renderer.
2. Deploy the web UI and secure API to a public HTTPS domain.
3. Move render jobs to a hosted worker or build a native Android rendering service; do not expose a desktop localhost service to the public internet.
4. Store projects and generated media in authenticated cloud storage only after adding consent, access controls, deletion/export, quotas and abuse protections.
5. Wrap the verified HTTPS PWA as an Android Trusted Web Activity (TWA) using Bubblewrap, or build a native Android app with Capacitor.
6. Configure Android package name, signing key, Digital Asset Links (`/.well-known/assetlinks.json`), icons, screenshots, privacy policy and Data safety disclosures.
7. Build a signed Android App Bundle (`.aab`), test on physical devices and closed testing, then submit through Play Console.

## Google sign-in setup for local V13
1. Create a Google Cloud project and configure the OAuth consent screen.
2. Create an OAuth 2.0 Client ID of type **Web application**.
3. Add these authorized JavaScript origins for local testing: `http://localhost:8765` and `http://127.0.0.1:8765`.
4. Copy the client ID ending in `.apps.googleusercontent.com` into Settings → Account → Google OAuth Web Client ID, then save it.
5. Sign in using the Google button. The backend verifies the ID token.

This sign-in is identity verification only. V13 does not yet sync projects, scripts, images or videos to a cloud account. The local Google profile is stored in browser storage and can be cleared with Sign out / browser data removal.

## Before public release
- Replace local-only API assumptions and test server-side authentication/session handling.
- Never put a Google client secret or Gemini API key in frontend code.
- Add a real privacy policy and accurate Play Data safety disclosures.
- Add account deletion if accounts/cloud data are introduced.
- Test low-memory Android devices, network loss, uploads, large renders, backgrounding and recovery.
- Review Google Play's current target API, testing, content, billing and AI-generated-content policies at submission time.
