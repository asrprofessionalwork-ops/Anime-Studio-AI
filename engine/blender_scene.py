"""Procedural low-poly anime preview scene for Blender 3.6+. Run by server.py."""
import bpy, json, math, sys, os, wave, struct
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if len(args) < 2:
    raise SystemExit('Expected input JSON and output MP4 paths')
with open(args[0], 'r', encoding='utf-8') as f:
    data = json.load(f)
out_path = args[1]

# Clean scene
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for block in bpy.data.materials: bpy.data.materials.remove(block)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 2, 0) else 'BLENDER_EEVEE'
if hasattr(scene, 'eevee'):
    scene.eevee.taa_render_samples = 16
scene.render.resolution_x = int(data.get('width', 1280)); scene.render.resolution_y = int(data.get('height', 720)); scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'; scene.render.ffmpeg.codec = 'H264'; scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'; scene.render.ffmpeg.ffmpeg_preset = 'REALTIME'
scene.render.filepath = out_path
scene.world.color = (0.035, 0.045, 0.09)


def mat(name, color, metallic=0.0, rough=0.65, emission=0.0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Metallic'].default_value = metallic; bs.inputs['Roughness'].default_value = rough
    if emission:
        bs.inputs['Emission Color'].default_value = (*color, 1); bs.inputs['Emission Strength'].default_value = emission
    return m

design = data.get('character') or {}
def rgb(hex_value, fallback):
    try:
        h=str(hex_value).lstrip('#')
        if len(h)!=6: return fallback
        return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
    except Exception: return fallback
skin = mat('custom anime skin', rgb(design.get('skinColor'), (0.92,0.61,0.46)))
hair = mat('custom anime hair', rgb(design.get('hairColor'), (0.035,0.055,0.16)), rough=.42)
shirt = mat('custom outfit', rgb(design.get('outfitColor'), (0.12,0.22,0.62)))
pants = mat('dark trousers', (0.045,0.06,0.12)); white = mat('eye whites', (0.92,0.95,1))
iris = mat('custom eyes', rgb(design.get('eyeColor'), (0.28,0.12,0.72)), emission=.12)
shoe = mat('boots', (0.025,0.03,0.06)); groundmat = mat('stage', (0.045,0.075,0.14))
accent = mat('custom accent glow', rgb(design.get('accentColor'), (0.2,0.55,0.95)), emission=.35)
hair_style = design.get('hairStyle', 'spiky')
outfit_style = design.get('outfit', 'jacket')

def uv(name, loc, scale, material, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.shade_smooth(); o.data.materials.append(material)
    if parent: o.parent=parent
    return o

def cube(name, loc, scale, material, bevel=.12, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('soft stylized edges','BEVEL'); mod.width=bevel; mod.segments=3
        o.modifiers.new('weighted corner normals','WEIGHTED_NORMAL')
    if parent: o.parent=parent
    return o

def cone(name, loc, radius, depth, material, rot=(0,0,0), parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=radius, radius2=0, depth=depth, location=loc, rotation=rot); o=bpy.context.object; o.name=name; o.data.materials.append(material)
    if parent: o.parent=parent
    return o

def limb(name, a, b, radius, material, parent=None):
    mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=vec.length, location=mid); o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=vec.to_track_quat('Z','Y'); o.data.materials.append(material)
    if parent: o.parent=parent
    uv(name+' joint A',a,(radius,radius,radius),material,parent); uv(name+' joint B',b,(radius,radius,radius),material,parent)
    return o

# Character root and reusable model components
root=bpy.data.objects.new('CHARACTER_ROOT',None); scene.collection.objects.link(root); root.location=(0,0,0)
# Body proportions in a friendly stylized chibi/anime look
torso_width = .88 if outfit_style == 'robe' else (.82 if outfit_style == 'armor' else .78)
cube('character outfit torso',(0,0,1.42),(torso_width,.48,.92),shirt,.18,root)
if outfit_style == 'armor':
    cube('chest armor plate',(0,-.255,1.52),(.48,.055,.42),accent,.08,root)
elif outfit_style == 'uniform':
    cube('uniform tie',(0,-.265,1.55),(.07,.035,.30),accent,.025,root)
elif outfit_style == 'robe':
    cube('robe sash',(0,-.26,1.25),(.86,.045,.12),accent,.03,root)
uv('neck',(0,0,1.94),(.16,.16,.18),skin,root)
uv('face',(0,-.015,2.35),(.48,.43,.55),skin,root)
# Consistent hair silhouette selected in Character Studio
uv('hair cap',(0,.035,2.68),(.51,.46,.34),hair,root)
if hair_style == 'spiky':
    locks=[(-.38,2.67,-.25),(-.22,2.84,-.12),(0,2.91,0),(.22,2.83,.12),(.39,2.68,.25)]
    for i,(x,z,lean) in enumerate(locks): cone('hair spike '+str(i),(x,.01,z),.20,.48,hair,(0,lean,0),root)
elif hair_style == 'long':
    for x in [-.39,.39]: cube('long hair side',(x,.12,2.22),(.19,.32,.95),hair,.08,root)
elif hair_style == 'bob':
    for x in [-.39,.39]: cube('bob hair side',(x,.10,2.38),(.18,.28,.52),hair,.08,root)
else:
    uv('short hair fringe',(0,-.30,2.66),(.43,.20,.18),hair,root)
# Eyes face toward camera (-Y)
for x in [-.19,.19]:
    uv('eye white',(x,-.407,2.39),(.105,.045,.14),white,root)
    uv('iris',(x,-.447,2.385),(.052,.025,.09),iris,root)
    uv('eye shine',(x-.018,-.47,2.43),(.018,.012,.025),white,root)
# Lightweight pivot rig: shoulders, elbows, hips and knees move independently.
def pivot(name, location, parent=root):
    o=bpy.data.objects.new(name, None); scene.collection.objects.link(o); o.parent=parent; o.location=location
    return o

rig = {}
for side, sign in [('left',-1),('right',1)]:
    shoulder=pivot(side.upper()+'_SHOULDER',(sign*.43,0,1.78)); rig[side+'_shoulder']=shoulder
    limb(side+' upper arm',(0,0,0),(sign*.18,-.02,-.36),.13,shirt,shoulder)
    elbow=pivot(side.upper()+'_ELBOW',(sign*.18,-.02,-.36),shoulder); rig[side+'_elbow']=elbow
    limb(side+' forearm',(0,0,0),(sign*.035,-.015,-.27),.105,shirt,elbow)
    uv(side+' hand',(sign*.035,-.015,-.32),(.12,.12,.12),skin,elbow)
# Expression details: brows and mouth are generated from the selected expression.
expression = data.get('expression', 'determined')
face_dark = mat('facial linework', (0.055, 0.035, 0.075), rough=.9)
left_brow = cube('left expressive eyebrow',(-.19,-.435,2.57),(.22,.045,.055),hair,.025,root)
right_brow = cube('right expressive eyebrow',(.19,-.435,2.57),(.22,.045,.055),hair,.025,root)
mouth_scale = (.085,.025,.018)
if expression == 'happy':
    left_brow.rotation_euler[1] = -.10; right_brow.rotation_euler[1] = .10; mouth_scale = (.105,.025,.055)
elif expression == 'angry':
    left_brow.rotation_euler[1] = .38; right_brow.rotation_euler[1] = -.38; mouth_scale = (.09,.025,.018)
elif expression == 'sad':
    left_brow.rotation_euler[1] = .30; right_brow.rotation_euler[1] = -.30; mouth_scale = (.075,.025,.045)
elif expression == 'surprised':
    mouth_scale = (.055,.028,.085)
elif expression == 'neutral':
    mouth_scale = (.075,.022,.012)
else:  # determined
    left_brow.rotation_euler[1] = .18; right_brow.rotation_euler[1] = -.18
mouth = uv('expressive mouth',(0,-.452,2.19),mouth_scale,face_dark,root)
# Audio-driven mouth animation: sample the generated WAV amplitude at the scene frame rate.
dialogue = str(data.get('dialogue', '')).strip()[:1200]
audio_path = data.get('audio_path')
end_frame = max(2, int(data.get('seconds', 12)) * scene.render.fps)
audio_levels = []
if audio_path and os.path.isfile(audio_path):
    try:
        with wave.open(audio_path, 'rb') as wf:
            rate = wf.getframerate(); channels = wf.getnchannels(); width = wf.getsampwidth()
            raw = wf.readframes(wf.getnframes())
        if width == 2:
            values = struct.unpack('<' + 'h' * (len(raw)//2), raw)
            mono = [sum(abs(values[j]) for j in range(i, min(i+channels, len(values)))) / max(1, channels) for j in range(0, len(values), channels)]
            samples_per_frame = max(1, int(rate / scene.render.fps))
            for frame in range(int(end_frame)+1):
                chunk = mono[frame*samples_per_frame:(frame+1)*samples_per_frame]
                rms = math.sqrt(sum(v*v for v in chunk)/len(chunk)) if chunk else 0.0
                audio_levels.append(min(1.0, rms / 9000.0))
    except Exception:
        audio_levels = []
if audio_levels:
    # Use a small smoothing window and a noise gate to avoid mouth flutter in silence.
    for frame in range(1, int(end_frame)+1, 2):
        nearby = audio_levels[max(0,frame-2):min(len(audio_levels),frame+2)]
        level = sum(nearby)/len(nearby) if nearby else 0.0
        openness = 0.0 if level < 0.055 else min(1.0, (level-0.055)*1.8)
        height = mouth_scale[2] + openness * max(.025, mouth_scale[2]*2.8)
        mouth.scale=(mouth_scale[0], mouth_scale[1], height)
        mouth.keyframe_insert(data_path='scale', frame=frame)
    mouth.scale=(mouth_scale[0], mouth_scale[1], mouth_scale[2]); mouth.keyframe_insert(data_path='scale', frame=end_frame)
elif dialogue:
    # Text-timed fallback remains available when eSpeak is not installed.
    words = max(1, len(dialogue.split())); beats = min(180, max(1, int(words * 1.6)))
    for idx in range(beats):
        center = 2 + int((idx + .5) * max(1, end_frame-4) / beats)
        for frame, height in [(max(1,center-2),mouth_scale[2]),(center,max(.065,mouth_scale[2]*2.5)),(min(end_frame,center+2),mouth_scale[2])]:
            mouth.scale=(mouth_scale[0],mouth_scale[1],height)
            mouth.keyframe_insert(data_path='scale', frame=frame)
    mouth.scale=(mouth_scale[0],mouth_scale[1],mouth_scale[2]); mouth.keyframe_insert(data_path='scale', frame=end_frame)
# Jointed legs with separate knee pivots and reusable boot pieces.
for side, sign in [('left',-1),('right',1)]:
    hip=pivot(side.upper()+'_HIP',(sign*.20,0,.98)); rig[side+'_hip']=hip
    limb(side+' thigh',(0,0,0),(sign*.025,0,-.34),.15,pants,hip)
    knee=pivot(side.upper()+'_KNEE',(sign*.025,0,-.34),hip); rig[side+'_knee']=knee
    limb(side+' shin',(0,0,0),(0,0,-.30),.12,pants,knee)
    uv(side+' boot',(0,-.08,-.42),(.22,.34,.16),shoe,knee)
# jacket badge
uv('jacket badge',(.22,-.248,1.58),(.075,.025,.075),accent,root)

# Stage
cube('ground',(0,0,-.12),(200,200,.2),groundmat,0)
# Distant stylized pillars
for i,x in enumerate([-4,-2.8,2.8,4]):
    cube('background pillar '+str(i),(x,2,1.1),(.55,.5,2.2),mat('pillar '+str(i),(.07+.015*i,.09,.2+.025*i)),.12)
# Camera
bpy.ops.object.camera_add(location=(0,-9,3.1)); cam=bpy.context.object; cam.name='Cinematic Camera'; cam.data.type='ORTHO'; cam.data.ortho_scale=7.4
cam.rotation_euler=(Vector((0,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
# Lighting
for name, loc, power, color, size in [('Key',( -3,-4,6),900,(.62,.72,1),5),('Fill',(4,-2,3.5),650,(.55,.35,1),4),('Rim',(0,3,5),1100,(.2,.55,1),3)]:
    bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size; l.rotation_euler=(Vector((0,0,1.4))-l.location).to_track_quat('-Z','Y').to_euler()

# Animate a subtle idle + walk-in between scenes. Reusable same model throughout.
scenes = data.get('scenes') or [{'title':'Preview','summary':'A hero stands ready.'}]
secs=max(3,min(int(data.get('seconds', max(4,len(scenes)*3))),90)); total_frames=secs*scene.render.fps
scene.frame_start=1; scene.frame_end=total_frames
# Motion presets animate the same reusable character throughout the preview.
action = data.get('action', 'idle')
for i, item in enumerate(scenes):
    start=int(i/len(scenes)*total_frames)+1; end=max(start+1,int((i+1)/len(scenes)*total_frames))
    mid=(start+end)//2
    # Base pose at the beginning of each scene.
    root.location=(0,0,0); root.rotation_euler=(0,0,0)
    root.keyframe_insert(data_path='location',frame=start)
    root.keyframe_insert(data_path='rotation_euler',frame=start)
    cam.location.x=0; cam.keyframe_insert(data_path='location',frame=start)
    # Reset every joint at each scene boundary so clips do not inherit the prior pose.
    for joint in rig.values():
        joint.rotation_euler=(0,0,0); joint.keyframe_insert(data_path='rotation_euler',frame=start)
    def pose_joint(key, angle, frame):
        rig[key].rotation_euler[1]=angle
        rig[key].keyframe_insert(data_path='rotation_euler',frame=frame)
    if action in ('walk','run'):
        swing = .48 if action == 'walk' else .82
        knee_bend = .18 if action == 'walk' else .62
        for key, angle in [('left_hip',swing),('right_hip',-swing),('left_shoulder',-swing*.75),('right_shoulder',swing*.75),('left_knee',knee_bend),('right_knee',0)]: pose_joint(key,angle,mid)
        for key, angle in [('left_hip',-swing),('right_hip',swing),('left_shoulder',swing*.75),('right_shoulder',-swing*.75),('left_knee',0),('right_knee',knee_bend)]: pose_joint(key,angle,end)
    elif action == 'jump':
        for key, angle in [('left_hip',-.35),('right_hip',-.35),('left_knee',.55),('right_knee',.55),('left_shoulder',-.85),('right_shoulder',-.85)]: pose_joint(key,angle,mid)
        for key in rig: pose_joint(key,0,end)
    elif action == 'attack':
        for key, angle in [('right_shoulder',-1.25),('right_elbow',-.35),('left_shoulder',.45),('left_elbow',-.25),('left_hip',-.18),('right_hip',.18)]: pose_joint(key,angle,mid)
        for key in rig: pose_joint(key,0,end)
    elif action == 'bow':
        for key, angle in [('left_shoulder',.35),('right_shoulder',.35),('left_hip',.12),('right_hip',.12)]: pose_joint(key,angle,mid)
        for key in rig: pose_joint(key,0,end)
    if action == 'walk':
        root.location=(0,0,.035); root.rotation_euler=(.025,0,-.10); root.keyframe_insert(data_path='location',frame=mid); root.keyframe_insert(data_path='rotation_euler',frame=mid)
        root.location=(0,0,0); root.rotation_euler=(-.025,0,.10); root.keyframe_insert(data_path='location',frame=end); root.keyframe_insert(data_path='rotation_euler',frame=end)
    elif action == 'run':
        root.location=(0,0,.10); root.rotation_euler=(.10,0,-.16); root.keyframe_insert(data_path='location',frame=mid); root.keyframe_insert(data_path='rotation_euler',frame=mid)
        root.location=(0,0,.02); root.rotation_euler=(-.05,0,.16); root.keyframe_insert(data_path='location',frame=end); root.keyframe_insert(data_path='rotation_euler',frame=end)
    elif action == 'jump':
        root.location=(0,0,.75); root.rotation_euler=(-.08,0,0); root.keyframe_insert(data_path='location',frame=mid); root.keyframe_insert(data_path='rotation_euler',frame=mid)
        root.location=(0,0,0); root.rotation_euler=(0,0,0); root.keyframe_insert(data_path='location',frame=end); root.keyframe_insert(data_path='rotation_euler',frame=end)
    elif action == 'attack':
        root.location=(.55,0,.04); root.rotation_euler=(.12,0,-.28); root.keyframe_insert(data_path='location',frame=mid); root.keyframe_insert(data_path='rotation_euler',frame=mid)
        root.location=(-.08,0,0); root.rotation_euler=(0,0,.12); root.keyframe_insert(data_path='location',frame=end); root.keyframe_insert(data_path='rotation_euler',frame=end)
        cam.location.x=-.18 if i%2==0 else .18; cam.keyframe_insert(data_path='location',frame=mid)
        cam.location.x=0; cam.keyframe_insert(data_path='location',frame=end)
    elif action == 'bow':
        root.rotation_euler=(.28,0,0); root.keyframe_insert(data_path='rotation_euler',frame=mid)
        root.rotation_euler=(0,0,0); root.keyframe_insert(data_path='rotation_euler',frame=end)
    else:  # idle / breathing with a gentle turn
        root.location=(0,0,.045); root.rotation_euler=(0,0,.055 if i%2==0 else -.055)
        root.keyframe_insert(data_path='location',frame=mid); root.keyframe_insert(data_path='rotation_euler',frame=mid)
        root.location=(0,0,0); root.rotation_euler=(0,0,-.055 if i%2==0 else .055)
        root.keyframe_insert(data_path='location',frame=end); root.keyframe_insert(data_path='rotation_euler',frame=end)
        cam.location.x=(.12 if i%2==0 else -.12); cam.keyframe_insert(data_path='location',frame=end)
# Smooth interpolation
for obj in [root,cam,mouth,*rig.values()]:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='BEZIER'
scene.frame_set(1)
# Render at a modest preview quality; user can increase settings later.
scene.render.resolution_percentage=int(data.get('scale_percent',75))
if hasattr(scene, 'eevee'):
    scene.eevee.taa_render_samples = 16
bpy.ops.render.render(animation=True)
print('ANIME_STUDIO_RENDER_OK:'+out_path)
