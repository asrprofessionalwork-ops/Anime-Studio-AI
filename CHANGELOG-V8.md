# V8 — Scene dialogue and offline speech

- Added per-scene speaker labels and dialogue fields to the scene breakdown editor.
- Scene dialogue is saved in the existing project JSON/local browser storage and included in the production brief.
- The MP4 animatic renderer uses each scene's dialogue when present; otherwise it falls back to the scene summary/title.
- Optional offline eSpeak narration remains local. Speaker labels are organizational metadata; this version does not create unique character voices or perform audio-based lip-sync.
- Audio is padded to the scene duration so a short spoken line does not prematurely cut off the video.

## Limitations
- eSpeak must be installed separately and its available voices depend on the user's system.
- Voice quality is robotic/basic, not professional voice acting.
- The procedural Blender preview remains a separate single-character preview.
