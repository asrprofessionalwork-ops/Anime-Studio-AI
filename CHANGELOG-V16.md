# V16 — Infinity AI Chat Workspace

## Added
- New central **Infinity AI** chat workspace.
- Provider selector for Gemini, OpenAI / ChatGPT API, and Anthropic / Claude API.
- Separate optional API-key settings for each provider.
- Provider-swappable `/api/ai/chat` endpoint; keys are accepted per request and are not written to server files.
- Local chat history stored in the browser.
- Optional current-project context attachment, including project script, scene summaries/dialogue/visual prompts, and character notes.
- Creative-assistant system guidance for story writing, anime, short films, posters, thumbnails, captions, and production troubleshooting.

## Honest limits
- Users must supply their own provider API keys. Provider billing, model access, quotas, and regional availability are separate.
- Chat can discuss a project and use the context explicitly attached by the user. It does not yet directly edit scenes or run a complete autonomous production pipeline.
- This is not a merger or copy of the internal ChatGPT, Gemini, Claude, or Antigravity systems.
- Existing V15 story, scene artwork, character library, audio and rendering workflows are preserved.
