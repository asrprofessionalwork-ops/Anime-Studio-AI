# V14 — Stability & Creator Edition

- Replaced global Python package installation with an isolated per-app `.venv` in the Windows launcher.
- Added clearer setup failure handling and kept the server bound to localhost by default.
- Added baseline response headers for content-type sniffing, referrer behavior, framing, browser permissions and API cache behavior.
- Rewrote README to distinguish implemented functionality from future goals and to state the Play Store readiness accurately.
- Preserved V13 first-run tutorial, Google identity verification, PWA shell and local creator workflow.

## Not included in V14
No cloud sync, no AI image-generation integration, no reference-image-conditioned rendering, no cinematic AI video engine, no phoneme-accurate lip-sync and no Android AAB. These require separate architecture and real provider/device testing.
