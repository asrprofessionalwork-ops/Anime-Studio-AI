# V18 — Infinity AI Hybrid
- Browser-first PWA direction: online by default, optional browser WebGPU offline chat.
- One Infinity AI identity; no user-facing ChatGPT/Gemini/Claude provider picker.
- Configurable Infinity server URL; chat and story generation use the configured server in online mode.
- Offline browser chat uses WebLLM, requires WebGPU and a one-time model download.
- Added Docker deployment starter and hosting notes so Python/media dependencies run on the server, not on the user's device.
- Existing studio and rendering tools retained; they require the hosted media backend.
- Cloud deployment, model hosting, account sync, and native app-store packaging are not included or claimed as complete.
