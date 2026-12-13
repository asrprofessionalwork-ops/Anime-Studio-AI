from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from pydantic import BaseModel
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import subprocess, shutil, uuid, textwrap, math, os, json, platform, wave, struct, statistics, re, asyncio, importlib.util, urllib.request, urllib.error, urllib.parse, time, sqlite3, threading

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
OUT.mkdir(exist_ok=True)
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
def ffmpeg_path():
    system = shutil.which('ffmpeg')
    if system: return system
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None
app = FastAPI(title='Anime Studio AI — Infinity Hybrid', version='23.0')

class LocalSecurityHeaders(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        response = await call_next(request)
        response.headers.setdefault('X-Content-Type-Options', 'nosniff')
        response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
        response.headers.setdefault('X-Frame-Options', 'SAMEORIGIN')
        response.headers.setdefault('Permissions-Policy', 'camera=(), microphone=(), geolocation=()')
        response.headers.setdefault('Cache-Control', 'no-store' if request.url.path.startswith('/api/') else 'no-cache')
        return response

app.add_middleware(LocalSecurityHeaders)
_allowed_origins = [x.strip() for x in os.getenv('INFINITY_ALLOWED_ORIGINS', '').split(',') if x.strip()]
if _allowed_origins:
    app.add_middleware(CORSMiddleware, allow_origins=_allowed_origins, allow_methods=['GET','POST','OPTIONS'], allow_headers=['Content-Type','Authorization'])

class Scene(BaseModel):
    title: str = 'Scene'
    summary: str = ''
    visualPrompt: str = ''
    speaker: str = 'Narrator'
    dialogue: str = ''
    voiceProfile: str = 'default'
    duration: int = 6
    imagePath: str = ''
class CharacterDesign(BaseModel):
    name: str = 'Anime Hero'
    hairStyle: str = 'spiky'
    outfit: str = 'jacket'
    hairColor: str = '#17264f'
    skinColor: str = '#eaa982'
    eyeColor: str = '#7655db'
    outfitColor: str = '#2449a8'
    accentColor: str = '#45bce8'

class Render3DRequest(BaseModel):
    title: str = 'Anime Episode'
    character: CharacterDesign | None = None
    resolution: str = '720p'
    seconds: int = 12
    expression: str = 'determined'
    action: str = 'idle'
    dialogue: str = ''
    voiceProfile: str = 'default'
    scenes: list[Scene]

class CharacterVoice(BaseModel):
    name: str = ''
    voiceProfile: str = 'default'
    hairStyle: str = 'spiky'
    outfit: str = 'jacket'
    hairColor: str = '#17264f'
    skinColor: str = '#eaa982'
    eyeColor: str = '#7655db'
    outfitColor: str = '#2449a8'
    accentColor: str = '#45bce8'
    description: str = ''

class StoryRequest(BaseModel):
    prompt: str
    language: str = 'Hinglish'
    style: str = '2D cartoon'
    minutes: int = 3
    characters: list[str] = []

class RenderRequest(BaseModel):
    title: str = 'Anime Episode'
    language: str = 'English'
    style: str = '3D anime'
    resolution: str = '720p'
    narration: bool = True
    voiceMode: str = 'auto'
    aspectRatio: str = '16:9'
    musicAsset: str = ''
    sfxAsset: str = ''
    characters: list[CharacterVoice] = []
    scenes: list[Scene]


@app.get('/api/health')
def health():
    blender = shutil.which('blender')
    return {'ok': True, 'version':'23.0', 'ffmpeg': bool(ffmpeg_path()), 'espeak': bool(shutil.which('espeak-ng') or shutil.which('espeak')), 'edge_tts': importlib.util.find_spec('edge_tts') is not None, 'blender': bool(blender), 'blender_path': blender, 'engine': 'Anime Studio AI V23 hybrid backend', 'local_ai': bool(_local_ai_target()), 'deployment_mode': os.getenv('ANIME_STUDIO_DEPLOYMENT_MODE','cloud-first-hybrid'), 'video_provider_configured': bool(os.getenv('COMFYUI_URL','').strip() and os.getenv('COMFYUI_VIDEO_WORKFLOW','').strip())}


@app.get('/api/capabilities')
def capabilities():
    """Honest readiness report; configured means reachable/configured, not that generation was tested end-to-end."""
    target = _local_ai_target()
    comfy, workflow = _comfy_config()
    workflow_ok = bool(workflow and workflow.is_file())
    comfy_ok = False
    if comfy:
        try:
            _comfy_request(comfy + '/system_stats', timeout=2)
            comfy_ok = True
        except Exception:
            pass
    return {
        'ok': True, 'version':'23.0', 'deployment_mode':'cloud-first-hybrid',
        'chat': {'configured': bool(target), 'provider': target['engine'] if target else None},
        'video': {'configured': bool(comfy and workflow_ok), 'worker_reachable': comfy_ok, 'workflow_present': workflow_ok, 'max_clip_seconds': 12, 'long_form_assembly': 'SQLite-backed sequential scene job queue with progress, cancellation and FFmpeg assembly; single worker, not distributed autoscaling'},
        'self_hosted_worker': {'configured': bool(os.getenv('COMFYUI_URL','').strip())},
        'limits': {'project_duration_cap': None, 'ai_episode_max_scenes_per_job': 240, 'ai_clip_seconds_per_scene': 12, 'generation_capacity': 'depends on provisioned GPU capacity; no unlimited-capacity guarantee'},
        'note': 'This API reports configuration only. A successful real video generation test is required before marking video production ready.'
    }

class AIChatMessage(BaseModel):
    role: str
    content: str

class AIChatRequest(BaseModel):
    messages: list[AIChatMessage]
    project_context: str = ''
    task: str = 'chat'


def _local_ai_target():
    """Find a configured remote model endpoint or an optional local engine."""
    hosted_url = os.getenv('INFINITY_MODEL_URL', '').strip().rstrip('/')
    hosted_model = os.getenv('INFINITY_MODEL_NAME', '').strip()
    hosted_key = os.getenv('INFINITY_MODEL_API_KEY', '').strip()

    if hosted_url and hosted_model:
        if hosted_url.endswith('/v1'):
            hosted_url = hosted_url[:-3]
        return {
            'engine': 'openai-compatible',
            'base': hosted_url,
            'models': [hosted_model],
            'api_key': hosted_key
        }

    targets = [
        ('ollama', 'http://127.0.0.1:11434'),
        ('llama.cpp', 'http://127.0.0.1:8080'),
    ]

    for name, base in targets:
        try:
            path = '/api/tags' if name == 'ollama' else '/v1/models'
            req = urllib.request.Request(
                base + path,
                headers={'Accept': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=1.2) as r:
                data = json.loads(r.read().decode('utf-8'))

            if name == 'ollama':
                models = [
                    x.get('name') for x in data.get('models', [])
                    if x.get('name')
                ]
            else:
                models = [
                    x.get('id') for x in data.get('data', [])
                    if x.get('id')
                ]

            if models:
                return {
                    'engine': name,
                    'base': base,
                    'models': models
                }
        except Exception:
            pass

    return None


@app.get('/api/ai/status')
def local_ai_status():
    found = _local_ai_target()
    remote = bool(found and found['engine'] == 'openai-compatible')

    return {
        'ok': True,
        'available': bool(found),
        'engine': found['engine'] if found else None,
        'models': found['models'] if found else [],
        'offline_only': bool(found and not remote),
        'message': (
            'Remote Infinity model ready.' if remote
            else 'Local model ready.' if found
            else 'No Infinity model configured. Set INFINITY_MODEL_URL and INFINITY_MODEL_NAME on the server.'
        )
    }

@app.post('/api/ai/chat')
def ai_chat(req: AIChatRequest):
    """Single Infinity AI identity backed only by a model server on localhost."""
    target = _local_ai_target()
    if not target:
        raise HTTPException(503, 'No Infinity model is configured. Configure INFINITY_MODEL_URL and INFINITY_MODEL_NAME on the server, or use browser offline mode.')
    messages = [m for m in req.messages[-20:] if m.role in {'user','assistant'} and m.content.strip()]
    if not messages or messages[-1].role != 'user':
        raise HTTPException(400, 'Send a user message to start the conversation.')
    system = ('You are Infinity AI, one independent assistant inside Anime Studio AI. You are helpful with everyday questions, '
      'reasoning, writing, original stories, screenplays, anime, cartoons, short films, movie planning, characters, scene direction, '
      'image prompts, video workflows, posters, thumbnails, captions and production troubleshooting. Be candid about limitations. '
      'Do not claim to create media unless a studio tool actually did it. Preserve project continuity and use supplied project context. '
      + ("You run on the user's self-hosted Infinity server; do not claim internet access unless a web-search tool is configured." if target['engine']=='openai-compatible' else 'You run locally; do not claim internet access.'))
    if req.project_context.strip():
        system += '\n\nCURRENT PROJECT CONTEXT (local user data):\n' + req.project_context[:12000]
    try:
        if target['engine'] == 'ollama':
            payload = {'model':target['models'][0], 'stream':False,
              'messages':[{'role':'system','content':system}] + [{'role':m.role,'content':m.content[:12000]} for m in messages],
              'options':{'temperature':0.65, 'num_predict':1800}}
            url = target['base'] + '/api/chat'
            with urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'},method='POST'),timeout=180) as r:
                result=json.loads(r.read().decode())
            answer=result.get('message',{}).get('content','')
            model=result.get('model',target['models'][0])
        else:
            payload = {
                'model': target['models'][0],
                'messages': [{'role': 'system', 'content': system}] +
                    [{'role': m.role, 'content': m.content[:12000]} for m in messages],
                'temperature': 0.65,
                'max_tokens': 1800
            }
            headers = {'Content-Type': 'application/json'}
            api_key = target.get('api_key', '')
            if api_key:
                headers['Authorization'] = 'Bearer ' + api_key

            url = target['base'] + '/v1/chat/completions'
            request = urllib.request.Request(
                url,
                data=json.dumps(payload).encode(),
                headers=headers,
                method='POST'
            )
            with urllib.request.urlopen(request, timeout=180) as r:
                result = json.loads(r.read().decode())

            answer = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            model = target['models'][0]
        if not answer.strip(): raise ValueError('The local model returned an empty response.')
        return {'ok':True,'assistant':'Infinity AI','engine':target['engine'],'model':model,'reply':answer}
    except urllib.error.URLError as e:
        raise HTTPException(502, 'Could not reach the local model server: '+str(e)[:250])
    except Exception as e:
        raise HTTPException(502, 'Local model error: '+str(e)[:350])


@app.post('/api/story/generate')
def generate_story(req: StoryRequest):
    target = _local_ai_target()
    if not target:
        raise HTTPException(503, 'Install a local AI model first. Open Infinity AI setup and follow the offline setup steps.')
    cast = ', '.join(req.characters) or 'invent suitable characters'
    prompt = (f'Create an original, child-safe {max(1,min(req.minutes,10))}-minute {req.style} episode in {req.language}. '
      f'User brief: {req.prompt}. Existing characters: {cast}. Return ONLY valid JSON with keys title, logline, script, scenes. '
      'scenes must be an array of objects with title, summary, speaker, dialogue, visualPrompt, duration. Use 4 to 12 scenes. '
      'Keep dialogue natural and make visual prompts concrete. No markdown fences.')
    chat=AIChatRequest(messages=[AIChatMessage(role='user',content=prompt)],task='story')
    result=ai_chat(chat)
    raw=result['reply'].strip()
    raw=re.sub(r'^```(?:json)?\s*|\s*```$', '', raw, flags=re.I)
    try:
        data=json.loads(raw)
        if not isinstance(data.get('scenes'),list) or not data['scenes']: raise ValueError('Missing scenes')
        return data
    except Exception:
        raise HTTPException(502, 'The local model did not return valid story JSON. Try a shorter prompt or a model with stronger instruction following.')

class ImageGenerationRequest(BaseModel):
    prompt: str
    reference_image: str = ''

@app.post('/api/images/generate')
def generate_scene_image(req: ImageGenerationRequest):
    raise HTTPException(503, 'Offline image generation is not included in this first Infinity Core build. Scene prompts and existing procedural animation remain available; a local image model integration is planned next.')

@app.post('/api/assets/upload')
async def upload_asset(file: UploadFile = File(...), kind: str = 'music'):
    allowed = {'.mp3','.wav','.m4a','.ogg'}
    suffix = Path(file.filename or '').suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, 'Upload an MP3, WAV, M4A or OGG audio file.')
    if kind not in ('music','sfx'):
        raise HTTPException(400, 'Asset type must be music or sfx.')
    name = f'{kind}_{uuid.uuid4().hex[:10]}{suffix}'
    target = ASSETS / name
    data = await file.read(30 * 1024 * 1024 + 1)
    if len(data) > 30 * 1024 * 1024:
        raise HTTPException(413, 'Audio asset must be smaller than 30 MB.')
    target.write_bytes(data)
    return {'ok':True,'asset':name,'filename':file.filename,'kind':kind}

@app.get('/api/blender/status')
def blender_status():
    path = shutil.which('blender')
    if not path:
        return {'available': False, 'message': 'Blender was not found in PATH. Install Blender 4.x and add its installation folder to PATH, then restart Anime Studio AI.'}
    try:
        p = subprocess.run([path, '--version'], capture_output=True, text=True, timeout=15)
        version = (p.stdout.splitlines() or ['Blender detected'])[0]
    except Exception:
        version = 'Blender detected'
    return {'available': True, 'path': path, 'version': version}


def voice_args(profile: str, language: str = 'English'):
    lang = language.lower()
    base = 'hi' if lang == 'hindi' else ('ja' if lang == 'japanese' else ('en-in' if lang == 'hinglish' else 'en'))
    suffix = {'male': '+m3', 'female': '+f3', 'youthful': '+m2'}.get(profile, '')
    return ['-v', base + suffix]


def edge_voice(profile: str, language: str):
    lang = language.lower()
    gender = 'female' if profile == 'female' else 'male'
    if lang == 'hindi':
        return 'hi-IN-SwaraNeural' if gender == 'female' else 'hi-IN-MadhurNeural'
    if lang == 'japanese':
        return 'ja-JP-NanamiNeural' if gender == 'female' else 'ja-JP-KeitaNeural'
    if lang == 'hinglish':
        return 'en-IN-NeerjaNeural' if gender == 'female' else 'en-IN-PrabhatNeural'
    return 'en-IN-NeerjaNeural' if gender == 'female' else 'en-IN-PrabhatNeural'


def _edge_save(text: str, mp3_path: Path, voice: str):
    import edge_tts
    async def _run():
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(mp3_path))
    asyncio.run(_run())


def _normalise_wav(source: Path, destination: Path):
    ffmpeg = ffmpeg_path()
    if not ffmpeg:
        shutil.copy2(source, destination)
        return
    subprocess.run([ffmpeg, '-y', '-i', str(source), '-ar', '22050', '-ac', '1', '-c:a', 'pcm_s16le', str(destination)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90, check=True)


def _synth_one(text: str, out_wav: Path, profile: str, language: str, mode: str):
    """Try optional Edge neural speech first; fall back to local eSpeak."""
    if mode in ('auto', 'online') and importlib.util.find_spec('edge_tts') is not None and ffmpeg_path():
        try:
            mp3 = out_wav.with_suffix('.mp3')
            _edge_save(text, mp3, edge_voice(profile, language))
            _normalise_wav(mp3, out_wav)
            if out_wav.exists() and out_wav.stat().st_size > 1000:
                return 'edge-tts'
        except Exception:
            pass
    exe = shutil.which('espeak-ng') or shutil.which('espeak')
    if exe:
        cmd = [exe, *voice_args(profile, language), '-s', '148', '-w', str(out_wav), text[:1200]]
        try:
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
            if p.returncode == 0 and out_wav.exists() and out_wav.stat().st_size > 1000:
                return 'espeak-fallback' if mode in ('auto', 'online') else 'espeak'
        except Exception:
            pass
    return 'none'


def _join_wavs(paths: list[Path], destination: Path):
    """Join normalised mono PCM WAV clips and insert a short natural pause."""
    if not paths:
        return False
    params = None
    frames = []
    for path in paths:
        with wave.open(str(path), 'rb') as wf:
            current = wf.getparams()
            if params is None:
                params = current
            elif (current.nchannels, current.sampwidth, current.framerate) != (params.nchannels, params.sampwidth, params.framerate):
                raise RuntimeError('Voice clips have incompatible audio formats.')
            frames.append(wf.readframes(wf.getnframes()))
    with wave.open(str(destination), 'wb') as out:
        out.setnchannels(params.nchannels); out.setsampwidth(params.sampwidth); out.setframerate(params.framerate)
        silence = b'\x00' * int(params.framerate * params.nchannels * params.sampwidth * 0.18)
        for i, chunk in enumerate(frames):
            if i: out.writeframes(silence)
            out.writeframes(chunk)
    return destination.exists() and destination.stat().st_size > 1000


def create_voice(text: str, wav_path: Path, profile: str = 'default', language: str = 'English', mode: str = 'auto', character_profiles: dict | None = None, fallback_speaker: str = 'Narrator'):
    """Create one scene's voice track. Labeled lines use the matching character's saved voice profile."""
    if not text.strip():
        return False, 'none'
    character_profiles = {str(k).strip().lower(): v for k, v in (character_profiles or {}).items()}
    lines = []
    for raw in text.splitlines():
        raw = raw.strip()
        if not raw:
            continue
        match = re.match(r'^([^:\n]{1,60}):\s*(.+)$', raw)
        if match:
            speaker, spoken = match.group(1).strip(), match.group(2).strip()
        else:
            speaker, spoken = fallback_speaker, raw
        if spoken:
            line_profile = character_profiles.get(speaker.lower(), profile) or profile
            lines.append((spoken[:1200], line_profile))
    if not lines:
        return False, 'none'
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    clip_paths = []
    engines = []
    for i, (spoken, line_profile) in enumerate(lines):
        clip = wav_path.parent / f'{wav_path.stem}_line_{i:02d}.wav'
        engine = _synth_one(spoken, clip, line_profile, language, mode)
        if engine == 'none':
            continue
        clip_paths.append(clip); engines.append(engine)
    if not clip_paths:
        return False, 'none'
    try:
        ok = _join_wavs(clip_paths, wav_path)
    except Exception:
        ok = False
    if not ok and len(clip_paths) == 1:
        shutil.copy2(clip_paths[0], wav_path); ok = True
    engine = 'edge-tts' if engines and all(x == 'edge-tts' for x in engines) else ('mixed' if 'edge-tts' in engines else engines[0])
    return ok, engine if ok else 'none'


def character_profile_map(characters):
    return {c.name.strip().lower(): c.voiceProfile for c in characters if c.name.strip()}

def font(size, bold=False):
    candidates = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 'C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf']
    for p in candidates:
        try: return ImageFont.truetype(p, size)
        except: pass
    return ImageFont.load_default()

def make_art(scene, idx, w, h, path):
    prompt = (scene.visualPrompt + ' ' + scene.summary).lower()
    palettes = [((16,20,48),(79,48,112),(255,164,120)), ((10,48,65),(42,112,126),(255,211,133)), ((44,18,38),(130,45,78),(255,178,140)), ((20,35,26),(55,105,70),(239,207,129))]
    top, bottom, glow = palettes[idx % len(palettes)]
    if any(x in prompt for x in ['night','dark','shadow','evil']): top,bottom,glow=((8,10,25),(35,28,58),(168,130,255))
    if any(x in prompt for x in ['forest','tree','nature']): top,bottom,glow=((13,42,38),(47,95,65),(198,224,145))
    if any(x in prompt for x in ['sunset','sunrise','evening']): top,bottom,glow=((65,28,58),(183,91,74),(255,195,119))
    im=Image.new('RGB',(w,h)); px=im.load()
    for y in range(h):
        t=y/max(1,h-1)
        c=tuple(int(top[k]*(1-t)+bottom[k]*t) for k in range(3))
        for x in range(w): px[x,y]=c
    d=ImageDraw.Draw(im,'RGBA')
    # cinematic sun / moon and atmospheric rings
    cx,cy=int(w*.77),int(h*.28); r=int(h*.105)
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(*glow,210))
    for rr in range(r+12,r+75,16): d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),outline=(*glow,35),width=3)
    # layered mountains / skyline
    d.polygon([(0,int(h*.67)),(int(w*.18),int(h*.43)),(int(w*.34),int(h*.68)),(int(w*.55),int(h*.48)),(int(w*.77),int(h*.69)),(w,int(h*.46)),(w,h),(0,h)],fill=(9,13,29,220))
    d.polygon([(0,int(h*.78)),(int(w*.25),int(h*.61)),(int(w*.45),int(h*.79)),(int(w*.68),int(h*.58)),(w,int(h*.77)),(w,h),(0,h)],fill=(7,10,22,240))
    # stylized anime hero silhouette
    x=int(w*.34); base=int(h*.91); head=int(h*.105)
    d.ellipse((x-head//2,base-int(h*.58)-head//2,x+head//2,base-int(h*.58)+head//2),fill=(8,10,20,255))
    d.polygon([(x-int(h*.10),base-int(h*.49)),(x+int(h*.10),base-int(h*.49)),(x+int(h*.17),base),(x-int(h*.16),base)],fill=(8,10,20,255))
    # hair spikes
    d.polygon([(x-head//2,base-int(h*.64)),(x-int(h*.45),base-int(h*.78)),(x-int(h*.12),base-int(h*.70)),(x+int(h*.04),base-int(h*.83)),(x+head//2,base-int(h*.62))],fill=(8,10,20,255))
    # title panel and scene text
    d.rounded_rectangle((int(w*.055),int(h*.065),int(w*.66),int(h*.27)),radius=18,fill=(5,8,20,145),outline=(255,255,255,45),width=2)
    d.text((int(w*.085),int(h*.09)),f'EPISODE SCENE {idx+1:02d}',font=font(max(17,int(h*.027)),True),fill=(207,190,255,255))
    title=scene.title[:48]
    d.text((int(w*.085),int(h*.145)),title,font=font(max(24,int(h*.045)),True),fill=(255,255,255,255))
    # subtitle-like story caption
    caption=' '.join(scene.summary.split())[:135]
    d.rounded_rectangle((int(w*.05),int(h*.82),int(w*.95),int(h*.96)),radius=15,fill=(3,5,15,190))
    lines=textwrap.wrap(caption,width=65 if w>1300 else 52)[:2]
    for j,line in enumerate(lines): d.text((int(w*.075),int(h*.845)+j*int(h*.045)),line,font=font(max(17,int(h*.026))),fill=(255,255,255,255))
    im.save(path,quality=94)

def run(cmd):
    p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    if p.returncode: raise RuntimeError(p.stderr[-1800:])




class VideoGenerationRequest(BaseModel):
    prompt: str
    negative_prompt: str = ''
    seconds: int = 5
    width: int = 832
    height: int = 480
    seed: int = -1
    aspect_ratio: str = '16:9'


def _comfy_config():
    base = os.getenv('COMFYUI_URL', '').strip().rstrip('/')
    workflow_path = os.getenv('COMFYUI_VIDEO_WORKFLOW', '').strip()
    return base, Path(workflow_path) if workflow_path else None


def _comfy_request(url, payload=None, timeout=30):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type':'application/json'} if data is not None else {}, method='GET' if data is None else 'POST')
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read()
        return json.loads(raw.decode('utf-8')) if 'json' in response.headers.get('Content-Type','') else raw


def _replace_video_tokens(value, req):
    seed = req.seed if req.seed >= 0 else int.from_bytes(os.urandom(4), 'big')
    typed = {
        '{{SEED}}': seed, '{{WIDTH}}': req.width, '{{HEIGHT}}': req.height,
        '{{FRAMES}}': max(16, min(req.seconds, 12) * 16),
        '{{SECONDS}}': max(1, min(req.seconds, 12)),
    }
    replacements = {'{{PROMPT}}': req.prompt, '{{NEGATIVE_PROMPT}}': req.negative_prompt}
    if isinstance(value, dict): return {k:_replace_video_tokens(v,req) for k,v in value.items()}
    if isinstance(value, list): return [_replace_video_tokens(v,req) for v in value]
    if isinstance(value, str):
        if value in typed: return typed[value]
        for token, replacement in replacements.items(): value=value.replace(token,replacement)
    return value


@app.get('/api/video/status')
def video_generation_status():
    base, workflow = _comfy_config()
    reachable = False
    if base:
        try:
            _comfy_request(base + '/system_stats', timeout=3)
            reachable = True
        except Exception: pass
    return {'ok':True, 'provider':'ComfyUI self-hosted video workflow', 'configured':bool(base and workflow and workflow.exists()),
            'reachable':reachable, 'workflow_loaded':bool(workflow and workflow.exists()),
            'message': 'Video model server and workflow are ready.' if reachable and workflow and workflow.exists() else 'Configure COMFYUI_URL and COMFYUI_VIDEO_WORKFLOW on the media server, then install a compatible video workflow (for example Wan, LTX-Video or HunyuanVideo) in ComfyUI.'}


@app.post('/api/video/generate')
def generate_ai_video(req: VideoGenerationRequest):
    """Run a user-configured self-hosted ComfyUI text-to-video API workflow."""
    base, workflow_path = _comfy_config()
    if not base or not workflow_path or not workflow_path.is_file():
        raise HTTPException(503, 'AI video generation is not configured yet. Set COMFYUI_URL and COMFYUI_VIDEO_WORKFLOW on the hosted Infinity media server and load a compatible ComfyUI API workflow.')
    if not req.prompt.strip(): raise HTTPException(400, 'Enter a video prompt.')
    if len(req.prompt) > 5000: raise HTTPException(400, 'Video prompt must be 5,000 characters or fewer.')
    if req.width < 256 or req.width > 1920 or req.height < 256 or req.height > 1920:
        raise HTTPException(400, 'Video dimensions must be between 256 and 1920 pixels.')
    if req.seconds < 1 or req.seconds > 12:
        raise HTTPException(400, 'Generate a short clip between 1 and 12 seconds per request. Longer videos should be assembled from multiple shots.')
    try:
        workflow = json.loads(workflow_path.read_text(encoding='utf-8'))
        if not isinstance(workflow, dict) or not workflow: raise ValueError('Workflow must be a non-empty ComfyUI API-format JSON object.')
        workflow = _replace_video_tokens(workflow, req)
        queued = _comfy_request(base + '/prompt', {'prompt':workflow}, timeout=60)
        prompt_id = queued.get('prompt_id')
        if not prompt_id: raise RuntimeError('ComfyUI did not return a prompt_id.')
        deadline = time.time() + max(180, int(os.getenv('COMFYUI_VIDEO_TIMEOUT', '1800')))
        output_item = None
        while time.time() < deadline:
            time.sleep(3)
            history = _comfy_request(base + '/history/' + prompt_id, timeout=30)
            record = history.get(prompt_id, {}) if isinstance(history, dict) else {}
            outputs = record.get('outputs', {})
            for node_output in outputs.values():
                for key in ('videos','gifs'):
                    items = node_output.get(key, []) if isinstance(node_output, dict) else []
                    for item in items:
                        filename = item.get('filename','')
                        if Path(filename).suffix.lower() in {'.mp4','.webm','.gif'}:
                            output_item = item; break
                    if output_item: break
                if output_item: break
            if output_item: break
            status = record.get('status', {})
            if status.get('status_str') == 'error' or status.get('completed') is False and status.get('messages'):
                raise RuntimeError('ComfyUI workflow failed. Check the ComfyUI server log and workflow node configuration.')
        if not output_item:
            raise TimeoutError('Timed out waiting for the video model. Check GPU memory, ComfyUI queue and workflow settings.')
        query = urllib.parse.urlencode({'filename':output_item['filename'],'subfolder':output_item.get('subfolder',''),'type':output_item.get('type','output')})
        req_view = urllib.request.Request(base + '/view?' + query)
        with urllib.request.urlopen(req_view, timeout=120) as response:
            media = response.read()
        suffix = Path(output_item['filename']).suffix.lower()
        if suffix not in {'.mp4','.webm','.gif'}: raise RuntimeError('Workflow returned an unsupported video format.')
        name = 'ai_video_' + uuid.uuid4().hex[:12] + suffix
        destination = OUT / name
        destination.write_bytes(media)
        return {'ok':True,'filename':name,'url':'/output/'+name,'prompt_id':prompt_id,'seconds':req.seconds,
                'width':req.width,'height':req.height,'format':suffix.lstrip('.'),
                'note':'Generated by your configured self-hosted ComfyUI video model. Clip length and quality depend on the installed model and GPU.'}
    except HTTPException: raise
    except urllib.error.URLError as e:
        raise HTTPException(502, 'Could not connect to ComfyUI: ' + str(e)[:250])
    except TimeoutError as e:
        raise HTTPException(504, str(e))
    except Exception as e:
        raise HTTPException(502, 'AI video generation failed: ' + str(e)[:500])


@app.post('/api/render-3d')
def render_3d(req: Render3DRequest):
    blender = shutil.which('blender')
    if not blender:
        raise HTTPException(400, 'Blender is not installed or not in PATH. Install Blender 4.x, add its folder to PATH, restart the app, then try again. The current renderer still works without Blender.')
    if not req.scenes:
        raise HTTPException(400, 'Create a scene breakdown first.')
    job = 'anime3d_' + uuid.uuid4().hex[:10]
    work = OUT / job; work.mkdir(parents=True)
    w,h = (1920,1080) if req.resolution == '1080p' else (1280,720)
    seconds = max(3, min(int(req.seconds or 12), 90))
    payload = {'title': req.title, 'character': req.character.model_dump() if req.character else None, 'scenes': [s.model_dump() for s in req.scenes[:20]], 'seconds': seconds, 'width': w, 'height': h, 'scale_percent': 60 if req.resolution == '1080p' else 75, 'expression': req.expression, 'action': req.action, 'dialogue': req.dialogue[:1200], 'voiceProfile': req.voiceProfile}
    input_json = work / 'render_input.json'; input_json.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    script = Path(__file__).with_name('blender_scene.py')
    output = OUT / f'{job}.mp4'
    voice_wav = work / 'preview_voice.wav'
    has_voice, voice_engine = create_voice(req.dialogue, voice_wav, req.voiceProfile, 'English', 'auto')
    if has_voice: payload['audio_path'] = str(voice_wav)
    input_json.write_text(json.dumps(payload, ensure_ascii=False), encoding='utf-8')
    try:
        p = subprocess.run([blender, '-b', '--python', str(script), '--', str(input_json), str(output)], capture_output=True, text=True, timeout=60*60)
        if p.returncode != 0 or not output.exists():
            detail = (p.stderr or p.stdout or 'Blender render failed')[-2400:]
            raise RuntimeError(detail)
        if has_voice and ffmpeg_path():
            muxed = work / 'preview_with_voice.mp4'
            run([ffmpeg_path(),'-y','-i',str(output),'-i',str(voice_wav),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-af','apad','-t',str(seconds),'-movflags','+faststart',str(muxed)])
            shutil.copy2(muxed, output)
        return {'ok': True, 'job': job, 'filename': output.name, 'url': f'/output/{output.name}', 'scenes': len(payload['scenes']), 'seconds': seconds, 'resolution': req.resolution, 'character': req.character.name if req.character else 'Default preview character', 'expression': req.expression, 'action': req.action, 'dialogue': bool(req.dialogue.strip()), 'voice': has_voice, 'voice_engine': voice_engine, 'voiceProfile': req.voiceProfile, 'note': 'Mouth opening follows the generated voice audio volume envelope and the WAV is added to the preview when eSpeak and FFmpeg are available. This is amplitude-driven open/close animation, not phoneme-accurate lip-sync. Voice profiles select basic eSpeak variants, not custom voice actors.'}
    except subprocess.TimeoutExpired:
        raise HTTPException(504, 'Blender render exceeded the one-hour limit. Try fewer seconds or 720p.')
    except Exception as e:
        raise HTTPException(500, f'3D render failed: {str(e)}')

@app.post('/api/generate-audio')
def generate_audio(req: RenderRequest):
    if not ffmpeg_path():
        raise HTTPException(500, 'FFmpeg is required to combine the dialogue clips. Install FFmpeg and restart the app.')
    if not req.scenes:
        raise HTTPException(400, 'Generate a scene breakdown first.')
    job = 'dialogue_' + uuid.uuid4().hex[:10]
    work = OUT / job; work.mkdir(parents=True)
    voice_map = character_profile_map(req.characters)
    clips = []; engines = []
    for i, scene in enumerate(req.scenes[:120]):
        spoken = (scene.dialogue.strip() if scene.dialogue and scene.dialogue.strip() else (scene.summary or scene.title)).strip()[:1200]
        if not spoken:
            continue
        wav = work / f'scene_{i:03d}.wav'
        ok, engine = create_voice(spoken, wav, scene.voiceProfile, req.language, req.voiceMode, voice_map, scene.speaker)
        if ok:
            clips.append(wav); engines.append(engine)
    if not clips:
        raise HTTPException(400, 'No audio was generated. Install eSpeak for offline speech, or install the optional online voice package and check your internet connection.')
    joined = work / 'episode_voice.wav'
    try:
        if not _join_wavs(clips, joined):
            raise RuntimeError('Could not combine the generated voice clips.')
        output = OUT / f'{job}.mp3'
        run([ffmpeg_path(), '-y', '-i', str(joined), '-codec:a', 'libmp3lame', '-q:a', '3', '-movflags', '+faststart', str(output)])
    except Exception as e:
        raise HTTPException(500, f'Audio export failed: {str(e)}')
    engine_label = 'online neural voices' if engines and all(x == 'edge-tts' for x in engines) else ('hybrid online/offline voices' if 'edge-tts' in engines else 'offline eSpeak voices')
    return {'ok': True, 'filename': output.name, 'url': f'/output/{output.name}', 'scenes': len(clips), 'engine': engine_label, 'note': 'Audio is assembled from the dialogue entered in each scene. If a scene has no dialogue, its scene summary is spoken as narration. Character-labeled lines use that character’s saved voice profile. This does not invent new dialogue.'}


def _hex_rgb(value, fallback):
    try:
        v = value.lstrip('#')
        return tuple(int(v[i:i+2],16) for i in (0,2,4))
    except Exception:
        return fallback

def make_2d_frame(scene, idx, w, h, path, frame, character=None):
    """Lightweight procedural 2D character rig frame; intentionally CPU/RAM friendly."""
    bg = Image.new('RGB',(w,h)); px=bg.load()
    # If an AI-generated scene keyframe exists, use it as the scene plate behind the animated character.
    try:
        candidate = (ASSETS / Path(scene.imagePath).name) if scene.imagePath else None
        if candidate and candidate.is_file() and candidate.suffix.lower() in ('.jpg','.jpeg','.png','.webp'):
            plate = Image.open(candidate).convert('RGB').resize((w,h), Image.Resampling.LANCZOS)
            bg.paste(plate, (0,0))
            px = None
    except Exception:
        pass
    palettes=[((24,35,70),(85,64,125)),((12,65,72),(52,130,112)),((65,30,55),(145,70,82)),((28,55,42),(78,125,76))]
    top,bottom=palettes[idx%len(palettes)]
    prompt=(scene.visualPrompt+' '+scene.summary).lower()
    if any(k in prompt for k in ('night','dark','moon')): top,bottom=(8,13,34),(37,36,72)
    if any(k in prompt for k in ('forest','tree','garden')): top,bottom=(13,53,42),(66,122,68)
    if any(k in prompt for k in ('beach','sea','ocean')): top,bottom=(35,100,145),(110,177,180)
    if px is not None:
        for y in range(h):
            t=y/max(1,h-1); c=tuple(int(top[k]*(1-t)+bottom[k]*t) for k in range(3))
            for x in range(w): px[x,y]=c
    d=ImageDraw.Draw(bg,'RGBA')
    # Procedural landscape only when no AI scene plate is available.
    if px is not None:
        d.ellipse((int(w*.72),int(h*.12),int(w*.86),int(h*.36)),fill=(255,218,151,210))
        d.polygon([(0,int(h*.68)),(int(w*.2),int(h*.46)),(int(w*.4),int(h*.69)),(int(w*.64),int(h*.43)),(w,int(h*.7)),(w,h),(0,h)],fill=(14,26,38,210))
        d.polygon([(0,int(h*.82)),(int(w*.3),int(h*.69)),(int(w*.55),int(h*.83)),(int(w*.8),int(h*.68)),(w,int(h*.82)),(0,h)],fill=(7,16,26,245))
    # Character rig with subtle looped movement
    c=character or {}
    skin=_hex_rgb(c.get('skinColor','#eaa982'),(234,169,130)); hair=_hex_rgb(c.get('hairColor','#17264f'),(23,38,79)); outfit=_hex_rgb(c.get('outfitColor','#2449a8'),(36,73,168)); accent=_hex_rgb(c.get('accentColor','#45bce8'),(69,188,232)); eye=_hex_rgb(c.get('eyeColor','#7655db'),(118,85,219))
    cx=int(w*(.36+0.025*math.sin(frame*math.pi/12))); ground=int(h*.88); scale=h/720
    action='jump' if 'jump' in prompt else ('run' if 'run' in prompt else ('walk' if 'walk' in prompt else ('wave' if 'wave' in prompt else 'idle')))
    bob=int((22 if action=='jump' else 7)*scale*math.sin(frame*math.pi/6)); head_r=int(62*scale); hy=ground-int(430*scale)+bob
    swing=math.sin(frame*math.pi/6)*(0.7 if action in ('walk','run') else .22)
    # legs and shoes
    hip_y=ground-int(210*scale)+bob
    legw=max(5,int(22*scale)); d.line((cx-int(20*scale),hip_y,cx-int((35+25*swing)*scale),ground-int(12*scale)),fill=(25,29,48,255),width=legw)
    d.line((cx+int(20*scale),hip_y,cx+int((35+25*swing)*scale),ground-int(12*scale)),fill=(25,29,48,255),width=legw)
    d.ellipse((cx-int((53+25*swing)*scale),ground-int(20*scale),cx-int((17+25*swing)*scale),ground+int(2*scale)),fill=(245,245,250,255))
    d.ellipse((cx+int((17+25*swing)*scale),ground-int(20*scale),cx+int((53+25*swing)*scale),ground+int(2*scale)),fill=(245,245,250,255))
    # torso, arms
    outfit_style=c.get('outfit','jacket')
    if outfit_style=='robe':
        d.polygon([(cx-int(55*scale),hip_y-int(175*scale)),(cx+int(55*scale),hip_y-int(175*scale)),(cx+int(95*scale),hip_y+int(5*scale)),(cx-int(95*scale),hip_y+int(5*scale))],fill=(*outfit,255),outline=(*accent,255))
    elif outfit_style=='armor':
        d.rounded_rectangle((cx-int(78*scale),hip_y-int(175*scale),cx+int(78*scale),hip_y+int(5*scale)),radius=int(22*scale),fill=(*outfit,255),outline=(*accent,255),width=max(3,int(8*scale)))
        d.ellipse((cx-int(88*scale),hip_y-int(160*scale),cx-int(48*scale),hip_y-int(115*scale)),fill=(*accent,255)); d.ellipse((cx+int(48*scale),hip_y-int(160*scale),cx+int(88*scale),hip_y-int(115*scale)),fill=(*accent,255))
    else:
        d.rounded_rectangle((cx-int(72*scale),hip_y-int(175*scale),cx+int(72*scale),hip_y+int(5*scale)),radius=int(35*scale),fill=(*outfit,255),outline=(*accent,255),width=max(2,int(5*scale)))
    left_end=(cx-int(112*scale),hip_y-int(210*scale)) if action=='wave' else (cx-int((112+22*swing)*scale),hip_y-int((45+25*swing)*scale))
    right_end=(cx+int(112*scale),hip_y-int(210*scale)) if action=='wave' else (cx+int((112-22*swing)*scale),hip_y-int((45-25*swing)*scale))
    d.line((cx-int(62*scale),hip_y-int(145*scale),*left_end),fill=(*skin,255),width=max(9,int(25*scale)))
    d.line((cx+int(62*scale),hip_y-int(145*scale),*right_end),fill=(*skin,255),width=max(9,int(25*scale)))
    # neck and face
    d.rectangle((cx-int(22*scale),hy+int(42*scale),cx+int(22*scale),hy+int(92*scale)),fill=(*skin,255))
    d.ellipse((cx-head_r,hy-head_r,cx+head_r,hy+head_r),fill=(*skin,255),outline=(28,25,42,255),width=max(2,int(5*scale)))
    # hair cap and spikes
    hair_style=c.get('hairStyle','spiky')
    d.pieslice((cx-head_r-int(5*scale),hy-head_r-int(20*scale),cx+head_r+int(5*scale),hy+int(35*scale)),180,360,fill=(*hair,255))
    if hair_style=='long':
        d.rounded_rectangle((cx-head_r-int(5*scale),hy-int(12*scale),cx-head_r+int(22*scale),hy+int(155*scale)),radius=int(16*scale),fill=(*hair,255))
        d.rounded_rectangle((cx+head_r-int(22*scale),hy-int(12*scale),cx+head_r+int(5*scale),hy+int(155*scale)),radius=int(16*scale),fill=(*hair,255))
    elif hair_style=='bob':
        d.rounded_rectangle((cx-head_r,hy-int(30*scale),cx-head_r+int(24*scale),hy+int(65*scale)),radius=int(12*scale),fill=(*hair,255))
        d.rounded_rectangle((cx+head_r-int(24*scale),hy-int(30*scale),cx+head_r,hy+int(65*scale)),radius=int(12*scale),fill=(*hair,255))
    elif hair_style=='spiky':
        for j in range(5):
            sx=cx-int(48*scale)+j*int(24*scale)
            d.polygon([(sx,hy-int(42*scale)),(sx+int(12*scale),hy-int((105+(j%2)*18)*scale)),(sx+int(29*scale),hy-int(38*scale))],fill=(*hair,255))
    # eyes, mouth and brows
    eye_y=hy+int(5*scale)
    for ex in (-1,1):
        exx=cx+ex*int(24*scale)
        d.ellipse((exx-int(10*scale),eye_y-int(9*scale),exx+int(10*scale),eye_y+int(12*scale)),fill=(250,250,255,255))
        d.ellipse((exx-int(5*scale),eye_y-int(4*scale),exx+int(5*scale),eye_y+int(8*scale)),fill=(*eye,255))
    mouth_y=hy+int(36*scale); mouth_open=frame%6 in (1,2,3)
    if mouth_open: d.ellipse((cx-int(10*scale),mouth_y-int(3*scale),cx+int(10*scale),mouth_y+int(12*scale)),fill=(90,30,48,255))
    else: d.arc((cx-int(12*scale),mouth_y-int(5*scale),cx+int(12*scale),mouth_y+int(9*scale)),5,175,fill=(90,30,48,255),width=max(2,int(3*scale)))
    # caption safe area
    caption=(scene.dialogue or scene.summary or scene.title).replace('\n',' ')[:150]
    d.rounded_rectangle((int(w*.045),int(h*.88),int(w*.955),int(h*.98)),radius=int(16*scale),fill=(5,8,18,215),outline=(255,255,255,45),width=2)
    lines=textwrap.wrap(caption,width=62 if w>1000 else 28)[:2]
    for j,line in enumerate(lines): d.text((int(w*.07),int(h*.895)+j*int(25*scale)),line,font=font(max(14,int(21*scale)),True),fill=(255,255,255,255))
    bg.save(path)

@app.post('/api/render')
def render(req: RenderRequest):
    if not ffmpeg_path(): raise HTTPException(500,'FFmpeg is missing. Install FFmpeg and restart the app.')
    if not req.scenes: raise HTTPException(400,'No scenes to render. Generate a scene breakdown first.')
    job='episode_'+uuid.uuid4().hex[:10]; work=OUT/job; work.mkdir()
    if req.aspectRatio == '9:16': w,h=(720,1280) if req.resolution!='1080p' else (1080,1920)
    else: w,h=(1280,720) if req.resolution!='1080p' else (1920,1080)
    parts=[]; voice_map = character_profile_map(req.characters); engines=[]
    character_map={c.name.strip().lower():c.model_dump() for c in req.characters if c.name.strip()}
    try:
        for i,s in enumerate(req.scenes[:60]):
            dur=max(3,min(int(s.duration or 6),90))
            speaker=(s.speaker or '').strip().lower()
            if speaker in ('','narrator') and s.dialogue:
                first_line=s.dialogue.splitlines()[0]
                if ':' in first_line: speaker=first_line.split(':',1)[0].strip().lower()
            character=character_map.get(speaker) or (req.characters[0].model_dump() if req.characters else None)
            frames_dir=work/f'scene_{i:03d}_frames'; frames_dir.mkdir()
            # 24-frame loop (2 seconds at 12 fps), repeated to scene duration.
            for frame in range(24):
                frame_path=frames_dir/f'frame_{frame:03d}.png'
                make_2d_frame(s,i,w,h,frame_path,frame,character)
            loop=work/f'loop_{i:03d}.mp4'
            run([ffmpeg_path(),'-y','-framerate','12','-i',str(frames_dir/'frame_%03d.png'),'-t','2','-c:v','libx264','-preset','ultrafast','-pix_fmt','yuv420p',str(loop)])
            wav=work/f'voice_{i:03d}.wav'; clip=work/f'clip_{i:03d}.mp4'
            has_voice=False
            if req.narration:
                spoken=(s.dialogue.strip() if s.dialogue and s.dialogue.strip() else (s.summary or s.title)).strip()[:1200]
                has_voice, voice_engine=create_voice(spoken,wav,s.voiceProfile,req.language,req.voiceMode,voice_map,s.speaker)
                if has_voice: engines.append(voice_engine)
            cmd=[ffmpeg_path(),'-y','-stream_loop','-1','-i',str(loop)]
            if has_voice: cmd += ['-i',str(wav)]
            cmd += ['-t',str(dur),'-map','0:v:0']
            if has_voice: cmd += ['-map','1:a:0','-af','apad','-c:a','aac','-b:a','128k']
            else: cmd += ['-an']
            cmd += ['-c:v','copy','-movflags','+faststart',str(clip)]
            run(cmd); parts.append(clip)
        listfile=work/'concat.txt'; listfile.write_text('\n'.join("file '"+p.as_posix().replace("'","'\\''")+"'" for p in parts),encoding='utf-8')
        out=OUT/f'{job}_{req.aspectRatio.replace(":","x")}.mp4'
        run([ffmpeg_path(),'-y','-f','concat','-safe','0','-i',str(listfile),'-c','copy','-movflags','+faststart',str(out)])
        # Optional creator-provided background music and sound effect; never bundle unlicensed tracks.
        music = ASSETS / Path(req.musicAsset).name if req.musicAsset else None
        sfx = ASSETS / Path(req.sfxAsset).name if req.sfxAsset else None
        if music and music.exists():
            mixed=work/'music_mix.mp4'
            inputs=['-i',str(out),'-stream_loop','-1','-i',str(music)]
            filters='[1:a]volume=0.16[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]' if engines else '[1:a]volume=0.22[a]'
            maps=['-map','0:v:0','-map','[a]']
            run([ffmpeg_path(),'-y',*inputs,'-filter_complex',filters,*maps,'-c:v','copy','-c:a','aac','-b:a','160k','-shortest',str(mixed)])
            shutil.copy2(mixed,out)
        if sfx and sfx.exists():
            mixed=work/'sfx_mix.mp4'
            if engines or (music and music.exists()):
                filt='[1:a]volume=0.28,aloop=loop=-1:size=2e+09[s];[0:a][s]amix=inputs=2:duration=first:dropout_transition=0[a]'
            else:
                filt='[1:a]volume=0.28,aloop=loop=-1:size=2e+09[a]'
            maps=['-map','0:v:0','-map','[a]']
            run([ffmpeg_path(),'-y','-i',str(out),'-i',str(sfx),'-filter_complex',filt,*maps,'-c:v','copy','-c:a','aac','-b:a','160k','-shortest',str(mixed)])
            shutil.copy2(mixed,out)
        alternate = None
        if req.aspectRatio == 'both':
            alternate=OUT/f'{job}_9x16.mp4'
            vw,vh=(720,1280) if req.resolution!='1080p' else (1080,1920)
            run([ffmpeg_path(),'-y','-i',str(out),'-vf',f'scale={vw}:{vh}:force_original_aspect_ratio=increase,crop={vw}:{vh},setsar=1','-c:v','libx264','-preset','ultrafast','-c:a','aac','-b:a','128k','-movflags','+faststart',str(alternate)])
        used = 'online neural voices' if engines and all(x == 'edge-tts' for x in engines) else ('hybrid online/offline voices' if 'edge-tts' in engines else ('offline eSpeak voices' if engines else 'no generated voice'))
        return {'ok':True,'job':job,'filename':out.name,'url':f'/output/{out.name}','scenes':len(parts),'resolution':req.resolution,'aspect_ratio':req.aspectRatio,'alternate_url':(f'/output/{alternate.name}' if alternate else None),'seconds':sum(max(3,min(int(s.duration or 6),90)) for s in req.scenes[:60]),'voice_engine':used,'music_added':bool(music and music.exists()),'sfx_added':bool(sfx and sfx.exists()),'note':'V12 renders looping procedural 2D character animation with scene captions. Character rigs are stylized and reusable, not AI-generated frame-by-frame animation. Voice is Edge neural when installed, otherwise eSpeak fallback. Uploaded music/SFX are mixed when supplied; no copyrighted audio is bundled.'}
    except Exception as e:
        raise HTTPException(500,f'Render failed: {str(e)}')



# Persistent scene-by-scene AI episode jobs. SQLite stores job state across restarts;
# a single worker processes jobs sequentially on the configured ComfyUI GPU.
JOB_DB = ROOT / 'output' / 'ai_episode_jobs.sqlite3'
_JOB_LOCK = threading.Lock()
_WORKER_STARTED = False

def _job_db():
    con = sqlite3.connect(JOB_DB, timeout=30)
    con.row_factory = sqlite3.Row
    con.execute('''CREATE TABLE IF NOT EXISTS ai_episode_jobs (
        id TEXT PRIMARY KEY, title TEXT NOT NULL, status TEXT NOT NULL,
        scenes_json TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0,
        total INTEGER NOT NULL, current_scene TEXT DEFAULT '', result_json TEXT DEFAULT '',
        error TEXT DEFAULT '', cancel_requested INTEGER NOT NULL DEFAULT 0,
        created_at REAL NOT NULL, updated_at REAL NOT NULL)''')
    con.commit()
    return con

class AIEpisodeScene(BaseModel):
    title: str = 'Scene'
    prompt: str
    negative_prompt: str = ''
    seconds: int = 8
    width: int = 832
    height: int = 480
    seed: int = -1

class AIEpisodeJobRequest(BaseModel):
    title: str = 'AI Episode'
    scenes: list[AIEpisodeScene]

@app.on_event('startup')
def start_ai_episode_worker():
    global _WORKER_STARTED
    if _WORKER_STARTED: return
    _WORKER_STARTED = True
    con = _job_db()
    # A process restart cannot resume a GPU request in flight; mark it queued so the
    # affected scene is retried from the beginning. Completed scene clips are retained.
    con.execute("UPDATE ai_episode_jobs SET status='queued', updated_at=? WHERE status='running'", (time.time(),))
    con.commit(); con.close()
    threading.Thread(target=_ai_episode_worker, daemon=True, name='ai-episode-worker').start()

def _job_update(job_id, **fields):
    if not fields: return
    allowed={'status','completed','current_scene','result_json','error','updated_at'}
    fields={k:v for k,v in fields.items() if k in allowed}
    fields['updated_at']=time.time()
    sql=', '.join(f'{k}=?' for k in fields)
    con=_job_db()
    con.execute(f'UPDATE ai_episode_jobs SET {sql} WHERE id=?', (*fields.values(),job_id))
    con.commit(); con.close()

def _ai_episode_worker():
    while True:
        con=_job_db()
        row=con.execute("SELECT * FROM ai_episode_jobs WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
        if row:
            con.execute("UPDATE ai_episode_jobs SET status='running', updated_at=? WHERE id=?",(time.time(),row['id']))
            con.commit()
        con.close()
        if not row:
            time.sleep(2); continue
        job_id=row['id']; work=OUT / ('ai_episode_'+job_id); work.mkdir(parents=True,exist_ok=True)
        clips=[]
        try:
            scenes=json.loads(row['scenes_json'])
            for index, scene in enumerate(scenes):
                con=_job_db(); state=con.execute('SELECT cancel_requested FROM ai_episode_jobs WHERE id=?',(job_id,)).fetchone(); con.close()
                if not state or state['cancel_requested']:
                    _job_update(job_id,status='cancelled',current_scene='Cancelled'); break
                _job_update(job_id,current_scene=scene.get('title') or f'Scene {index+1}')
                clip_name=work/f'scene_{index:04d}.mp4'
                if clip_name.exists() and clip_name.stat().st_size>0:
                    clips.append(clip_name)
                else:
                    result=generate_ai_video(VideoGenerationRequest(prompt=scene['prompt'],negative_prompt=scene.get('negative_prompt',''),seconds=scene['seconds'],width=scene['width'],height=scene['height'],seed=scene.get('seed',-1)))
                    source=OUT / Path(result['filename']).name
                    if not source.exists(): raise RuntimeError(f"Scene {index+1} returned no video file.")
                    shutil.copy2(source,clip_name); clips.append(clip_name)
                _job_update(job_id,completed=index+1)
            con=_job_db(); state=con.execute('SELECT status,cancel_requested FROM ai_episode_jobs WHERE id=?',(job_id,)).fetchone(); con.close()
            if not state or state['cancel_requested'] or state['status']=='cancelled': continue
            if not clips: raise RuntimeError('No scene clips were generated.')
            if not ffmpeg_path(): raise RuntimeError('FFmpeg is required to assemble the AI episode.')
            concat=work/'concat.txt'
            concat.write_text('\n'.join("file '"+x.as_posix().replace("'","'\\''")+"'" for x in clips),encoding='utf-8')
            final=OUT/f'ai_episode_{job_id}.mp4'
            run([ffmpeg_path(),'-y','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(final)])
            _job_update(job_id,status='completed',current_scene='Finished',result_json=json.dumps({'filename':final.name,'url':'/output/'+final.name,'scenes':len(clips)}))
        except Exception as exc:
            _job_update(job_id,status='failed',error=str(exc)[:1000])

@app.post('/api/episodes/ai-jobs')
def create_ai_episode_job(req: AIEpisodeJobRequest):
    if not req.scenes: raise HTTPException(400,'Add at least one scene.')
    if len(req.scenes)>240: raise HTTPException(400,'A job can contain at most 240 scenes.')
    total=0
    for scene in req.scenes:
        if not scene.prompt.strip(): raise HTTPException(400,'Every scene needs a video prompt.')
        if scene.seconds<1 or scene.seconds>12: raise HTTPException(400,'Each AI video scene must be 1–12 seconds; combine scenes for long episodes.')
        if scene.width<256 or scene.width>1920 or scene.height<256 or scene.height>1920: raise HTTPException(400,'Scene dimensions must be 256–1920 pixels.')
        total+=scene.seconds
    job_id=uuid.uuid4().hex[:16]; now=time.time()
    con=_job_db()
    con.execute('INSERT INTO ai_episode_jobs(id,title,status,scenes_json,total,created_at,updated_at) VALUES(?,?,?,?,?,?,?)',
        (job_id,req.title[:160],'queued',json.dumps([x.model_dump() for x in req.scenes]),len(req.scenes),now,now))
    con.commit(); con.close()
    return {'ok':True,'job_id':job_id,'status':'queued','scene_count':len(req.scenes),'planned_seconds':total,'note':'The server processes short AI shots scene by scene and assembles them. Actual time depends on GPU capacity and model speed.'}

@app.get('/api/episodes/ai-jobs/{job_id}')
def get_ai_episode_job(job_id: str):
    con=_job_db(); row=con.execute('SELECT * FROM ai_episode_jobs WHERE id=?',(job_id,)).fetchone(); con.close()
    if not row: raise HTTPException(404,'AI episode job not found.')
    result=json.loads(row['result_json']) if row['result_json'] else None
    return {'ok':True,'job_id':row['id'],'title':row['title'],'status':row['status'],'completed_scenes':row['completed'],'total_scenes':row['total'],'progress':round(row['completed']/max(1,row['total'])*100,1),'current_scene':row['current_scene'],'result':result,'error':row['error']}

@app.post('/api/episodes/ai-jobs/{job_id}/cancel')
def cancel_ai_episode_job(job_id: str):
    con=_job_db(); row=con.execute('SELECT status FROM ai_episode_jobs WHERE id=?',(job_id,)).fetchone()
    if not row: con.close(); raise HTTPException(404,'AI episode job not found.')
    if row['status'] in ('completed','failed','cancelled'): con.close(); return {'ok':True,'status':row['status']}
    con.execute('UPDATE ai_episode_jobs SET cancel_requested=1, updated_at=? WHERE id=?',(time.time(),job_id)); con.commit(); con.close()
    return {'ok':True,'status':'cancellation_requested'}

@app.get('/api/episodes/ai-jobs')
def list_ai_episode_jobs():
    con=_job_db(); rows=con.execute('SELECT id,title,status,completed,total,created_at,updated_at FROM ai_episode_jobs ORDER BY created_at DESC LIMIT 50').fetchall(); con.close()
    return {'ok':True,'jobs':[dict(x) for x in rows]}


app.mount('/output',StaticFiles(directory=str(OUT)),name='output')
app.mount('/assets',StaticFiles(directory=str(ASSETS)),name='assets')
app.mount('/',StaticFiles(directory=str(ROOT),html=True),name='studio')
