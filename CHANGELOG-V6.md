# Version 6 — Jointed character animation

- Replaced static arm and leg geometry with a lightweight hierarchy of shoulder, elbow, hip and knee pivots.
- Walk and run now animate arm swing, hip swing and alternating knee bends.
- Jump raises both arms and bends both knees.
- Action lunge adds a raised striking arm and counterbalanced leg pose.
- Bow uses a coordinated upper-body/arm pose.
- Existing character colours, hair/outfit choices, facial expressions, scene timing and project data remain supported.

## Validation

- Python syntax compilation passed for the API server and Blender scene script.
- Browser JavaScript syntax check passed.
- Blender itself was not installed in the build environment, so a rendered MP4 could not be visually verified here. Install Blender 3.6+ (preferably 4.x) on the target PC and test with a 6-second 720p preview first.

## Limits

This is a procedural pivot rig, not a production-grade humanoid armature. It supports basic stylized motion presets, not detailed hand posing, foot planting, motion capture, combat choreography, or dialogue lip-sync.
