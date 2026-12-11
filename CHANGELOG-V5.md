# Version 5 changelog

- Added expression selector to the Blender preview UI.
- Added motion selector: idle, walk, run, jump, attack lunge and bow.
- Added procedural eyebrows and mouth geometry driven by expression selection.
- Added animation keyframes for the selected body-motion preset.
- Extended `/api/render-3d` request/response to include expression and action.
- Retained existing local projects, character library, storyboard renderer and MP4 output.

# Version 6 changelog

- Rebuilt procedural character limbs as a lightweight pivot-based rig.
- Added independent shoulder, elbow, hip and knee controls.
- Walk/run presets now swing arms and legs in opposition and bend knees.
- Jump, action lunge and bow presets now keyframe joint poses as well as root motion.
- Kept the procedural low-poly style and low-compute preview approach.
- Blender rendering still requires Blender installed locally; no Blender render was available in the build environment for visual verification.
