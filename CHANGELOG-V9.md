# V9 — Voice profiles and audio-driven mouth movement

- Added per-scene voice profile selection (Default, Masculine, Feminine, Youthful).
- Added voice-profile selection to the single-character 3D preview.
- Offline narration now uses the selected profile through eSpeak/eSpeak NG.
- 3D preview can generate a voice WAV, sample its amplitude envelope in Blender, and animate mouth opening/closing from audio volume.
- FFmpeg muxes the generated speech into the 3D preview while padding audio to the requested preview duration.
- Text-timed mouth movement remains as a fallback when audio is unavailable.

## Limitations
- Requires eSpeak/eSpeak NG and FFmpeg for speech; Blender is required for 3D rendering.
- Voice variants are basic synthesizer presets, not distinct custom character actors.
- Audio amplitude lip movement is approximate open/close animation, not phoneme or viseme lip-sync.
- Blender rendering and voice playback must be tested on the user's Windows machine; Blender is not available in this build environment.
