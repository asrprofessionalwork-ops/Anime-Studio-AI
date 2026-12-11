# V10 — Hybrid automatic dialogue audio

## New features
- Added a one-click **Generate dialogue audio (MP3)** action that combines scene speech into one audio file.
- Added three voice modes: Hybrid automatic (online first, offline fallback), Offline only, and Online neural voices (with offline fallback).
- Added optional Edge TTS integration through a separate install script; the core app remains usable without it.
- Added per-character voice profiles in Character Studio.
- Dialogue lines written as `Character: spoken words` are split into speaker lines. Each line uses the saved voice profile for the matching character; unmatched names use the scene's voice profile.
- Script breakdown automatically extracts speaker-labeled lines when every line in a paragraph uses the `Name: words` format.
- If a scene has no dialogue, its summary is spoken as narration.
- Added engine health reporting for the optional online TTS package.

## How to use
1. Start Anime Studio AI with `START-WINDOWS.bat`.
2. For better online voices, run `INSTALL-ONLINE-VOICES.bat` once while connected to the internet. This add-on is optional.
3. Add characters in Character Studio and choose a voice profile for each.
4. Paste a script. For automatic speaker extraction, format dialogue lines like `Crow: I am thirsty.` and `Narrator: The crow searched for water.`
5. Generate the scene breakdown, then use **Generate dialogue audio (MP3)** or **Generate MP4 video**.
6. Choose Hybrid, Offline, or Online voice mode. Hybrid tries online neural speech first and falls back to eSpeak if unavailable.

## Important limitations
- This is automatic speech synthesis from text already present in the script or scene summary. It does **not** invent or creatively write new dialogue. If you provide unlabeled prose, the scene summary is narrated.
- The optional Edge TTS integration uses an online third-party service connector. It requires internet, may change or become unavailable, and is not an unlimited guaranteed service. Do not treat it as an official guaranteed API.
- eSpeak is the offline fallback and sounds robotic. Language and pronunciation quality vary.
- A character profile selects a basic voice preset, not a custom cloned actor. Voice identity consistency and emotion are limited.
- Hinglish may be pronounced inconsistently, especially when Roman Hindi and English are mixed in the same sentence.
- The generated MP3 is a voice track only; background music and sound effects are not automatically composed in V10.
- Existing local browser projects remain under the same localStorage key. Keep a JSON backup before updating.
