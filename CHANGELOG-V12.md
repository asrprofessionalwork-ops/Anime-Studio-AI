# V12 Creator Workflow Upgrade

## Added
- Dedicated in-app Tutorial page accessible from the sidebar and dashboard.
- Guided instructions for project setup, script formatting, scene review, rendering, audio and export.
- `Create video from script` shortcut that automatically creates a basic scene breakdown when one does not exist, then starts rendering.
- Script quality preflight checks for empty scripts, missing scene plans, missing visual direction, missing speaker names and runtime extremes.
- Editable visual direction and scene duration fields in each scene card.
- More precise Gemini story/scene prompt emphasizing story continuity, stable character names, speakable dialogue and detailed shot descriptions.

## Important limitations
- The video renderer remains a lightweight procedural 2D animatic/cartoon renderer.
- No AI image generation or image-reference conditioning is connected to the render pipeline yet.
- Character identity consistency is not guaranteed by the procedural renderer.
- Lip motion is not phoneme-accurate.
- Quality checks are rule-based warnings, not an AI critic and not a guarantee that a script is good.

## Validation
- Python engine syntax compilation passed.
- Browser JavaScript syntax check passed.
- The new tutorial, preflight and one-click workflow controls are present in the UI source.
- This build has not been tested on the user's Windows laptop or with a live Gemini API key.
