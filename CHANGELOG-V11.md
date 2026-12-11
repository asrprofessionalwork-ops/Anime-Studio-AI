# V11 Creator Edition — Upgrade from V10

## Implemented in this build
- Added Gemini story generation endpoint and UI with user-supplied API key.
- Added procedural animated 2D character-loop rendering using saved character colour/design data.
- Added scene captions in a lower safe-area panel.
- Added Edge TTS installation attempt at startup, retaining eSpeak fallback.
- Added user-uploaded background music and sound-effect mixing.
- Added 16:9, 9:16 and both-format export. The vertical alternate is a center crop from the landscape master.
- Added `imageio-ffmpeg` so the main rendering workflow does not require a separately installed system FFmpeg.
- Retained the V10 dialogue audio endpoint, project storage, character bank and optional Blender 3D preview.

## Verification performed in build environment
- Python syntax compilation passed.
- Browser JavaScript syntax check passed.
- Generated a 3-second 2D animated MP4 with offline eSpeak narration.
- Verified output dimensions: 1280x720 landscape and 720x1280 vertical.
- Verified optional uploaded music and SFX mixing with test audio.
- Gemini API live generation was not tested; it requires a valid user key and internet access.
- Windows startup was not tested on the user's PC. Python 3.10+ is still a prerequisite.

## Known gaps carried forward
- Not a cinematic AI video generator.
- No phoneme-accurate lip-sync.
- No bundled royalty-free audio library or automatic mood-based audio selection.
- No scene-specific AI regeneration, self-check agent, semantic auto-reframing, or Claude/OpenAI connectors yet.
