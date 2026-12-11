# V18 Hybrid deployment

This package is a browser-first PWA. End users do not install Python, FFmpeg, Ollama or Blender. For online AI and cloud rendering, deploy the included FastAPI engine on a server and configure the app's Infinity server address. The hosting environment (not the end-user device) runs Python and media dependencies.

## Deploy with Docker
- Build: `docker build -t infinity-ai .`
- Run: `docker run -p 8000:8000 -e INFINITY_MODEL_URL=http://YOUR_SELF_HOSTED_MODEL:8000/v1 -e INFINITY_MODEL_NAME=YOUR_MODEL infinity-ai`
- Serve the app at the deployed service root. In Settings, use the service HTTPS URL.

`INFINITY_MODEL_URL` must point to a self-hosted OpenAI-compatible inference server (for example, vLLM or llama.cpp server). It is not a ChatGPT/Gemini/Claude API. Keep the inference endpoint private or protected; do not expose an unauthenticated model server publicly. This starter does not provision hosting, GPU capacity, TLS, user accounts, billing, or abuse controls.

## Offline chat
The optional browser-only offline mode uses WebLLM and WebGPU. The first model load downloads model files, requires internet, browser support and adequate memory. Offline mode is best-effort and not supported on every device. It covers chat only; episode video/audio rendering still requires the hosted media engine.

## Static/PWA behavior
Serve over HTTPS (or localhost for development) to enable installation and service workers. Browser local storage is device-specific; cross-device account sync is not implemented.
