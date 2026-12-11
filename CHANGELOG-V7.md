# Version 7 — dialogue mouth animation

## Added
- Optional dialogue text box in the procedural 3D preview.
- Dialogue is passed to the Blender renderer (limited to 1,200 characters).
- A lightweight syllable-beat estimate animates the mouth opening and closing over the preview duration.
- Existing jointed body motion, expression presets, character designs and project storage remain in place.

## Important limitations
- This is approximate text-timed mouth movement, not phoneme-accurate lip-sync.
- It does not create speech audio, accept an audio track for analysis, or match mouth shapes to recorded speech.
- The same single dialogue field is applied across the preview, not independently assigned to each scene or character.
- The procedural model remains a basic preview rig, not a production-ready anime rig.

## Validation
- Python syntax compilation passed for `server.py` and `blender_scene.py`.
- JavaScript syntax check passed for the browser app.
- Blender rendering cannot be confirmed in this build environment because Blender is not installed. Test a 6-second 720p render first on the target PC.
