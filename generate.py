"""
Fábrica diaria de Shorts con IA gratis.

1. Toma la próxima idea de ideas.json que no esté en done.json
2. Genera una imagen por escena (Qwen-Image, Hugging Face) y la anima (Wan 2.2)
3. Voz en español (Microsoft Edge TTS, gratis) + subtítulos palabra por palabra
4. Arma el Short 9:16 con ffmpeg
5. Lo sube a YouTube (si están cargados los secretos) y marca la idea como hecha

Variables de entorno: HF_TOKEN (obligatoria), HF_TOKEN_2..HF_TOKEN_6, GEMINI_API_KEY, YT_CLIENT_ID, YT_CLIENT_SECRET,
YT_REFRESH_TOKEN (opcionales)

Reglas de calidad: nunca se publica una escena con imagen quieta. Cada escena tiene que ser una animación aprobada
(sin tramos congelados y revisada por Gemini) y el video final se revisa entero antes de subirlo.
Horarios: el video terminado se sube a YouTube programado para el próximo horario libre (publish_slots_ar).
"""
import asyncio, hashlib, json, math, os, re, shutil, subprocess, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
OUT = ROOT / "output"
W, H, FPS = 1080, 1920, 30
AR = timezone(timedelta(hours=-3))  # hora de Argentina (no tiene horario de verano)
T0 = time.time()


def log(*a):
    print("[shorts]", *a, flush=True)


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-3000:])
        raise RuntimeError("ffmpeg falló")
    return r.stdout


def duration(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


# ---------------------------------------------------------------- Hugging Face
# cuentas de Hugging Face: HF_TOKEN, HF_TOKEN_2 ... HF_TOKEN_10 (las que estén cargadas; se usan en orden)
HF_TOKENS = [t for t in (os.environ.get(k) for k in ["HF_TOKEN"] + [f"HF_TOKEN_{n}" for n in range(2, 11)]) if t]
_tok = [0]


def hf_client(space):
    from gradio_client import Client
    return Client(space, token=HF_TOKENS[_tok[0]] if HF_TOKENS else None)


def is_quota(e):
    return "quota" in str(e).lower()


def with_tokens(fn, *a, **k):
    """Si se acaba la cuota con una cuenta de Hugging Face, sigue con la otra."""
    while True:
        try:
            return fn(*a, **k)
        except Exception as e:
            if is_quota(e) and _tok[0] + 1 < len(HF_TOKENS):
                _tok[0] += 1
                log(f"Cuota agotada en esta cuenta de Hugging Face; sigo con la cuenta {_tok[0] + 1}.")
                continue
            raise


def call_space(client, candidates, **kwargs):
    """Prueba los nombres de endpoint conocidos; si cambian, usa el primero que exista."""
    names = list(candidates)
    try:
        info = client.view_api(return_format="dict", print_info=False)
        names += [n for n in info.get("named_endpoints", {}) if n not in names]
    except Exception:
        pass
    last = None
    for n in names:
        try:
            return client.predict(api_name=n, **kwargs)
        except Exception as e:  # endpoint equivocado o cuota
            last = e
            if "quota" in str(e).lower():
                raise
    raise last


def as_path(x):
    """Las Spaces devuelven rutas, dicts o tuplas; saca la ruta del archivo."""
    if isinstance(x, (list, tuple)):
        for item in x:
            p = as_path(item)
            if p:
                return p
        return None
    if isinstance(x, dict):
        for k in ("video", "path", "image", "name", "value"):
            if k in x:
                p = as_path(x[k])
                if p:
                    return p
        return None
    if isinstance(x, str) and os.path.exists(x):
        return x
    return None


def make_image(prompt, dest):
    c = hf_client(CFG["image_space"])
    res = call_space(c, ["/generate_image", "/infer", "/generate"],
                     prompt=prompt, aspect_ratio="9:16", randomize_seed=True)
    p = as_path(res)
    if not p:
        raise RuntimeError(f"La imagen no volvió como archivo: {res!r}")
    run(["ffmpeg", "-v", "error", "-y", "-i", p, dest])
    return dest


def make_clip(image, prompt, seconds, dest):
    from gradio_client import handle_file
    c = hf_client(CFG["video_space"])
    res = call_space(c, ["/generate_video", "/generate", "/infer"],
                     input_image=handle_file(str(image)), prompt=prompt,
                     duration_seconds=seconds, steps=CFG["video_steps"], randomize_seed=True)
    p = as_path(res)
    if not p:
        raise RuntimeError(f"El video no volvió como archivo: {res!r}")
    shutil.copy(p, dest)
    return dest


def frozen_spans(path, min_secs=1.0, crop=None):
    """Tramos donde la imagen queda quieta al menos `min_secs` segundos: [(desde, hasta), ...].
    crop deja afuera los subtítulos y el nombre del canal (cambian aunque la imagen esté congelada)."""
    vf = (f"{crop}," if crop else "") + f"scale=270:-2,freezedetect=n=-60dB:d={min_secs}"
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", vf, "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"No pude revisar el movimiento de {Path(path).name}: {r.stderr[-300:]}")
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r.stderr)]
    end_all = duration(path)
    return [(a, ends[i] if i < len(ends) else end_all) for i, a in enumerate(starts)]


def clip_motion_ok(clip):
    """Revisión local (sin cuota): la animación tiene que durar lo pedido y moverse todo el tiempo."""
    try:
        d = duration(clip)
    except Exception:
        return False, "el archivo de la animación está roto"
    if d < 2.5:
        return False, f"la animación dura solo {d:.1f}s"
    try:
        spans = frozen_spans(clip, CFG.get("max_frozen_seconds", 1.0))
    except Exception:
        return False, "no se pudo leer la animación"
    if spans:
        return False, f"imagen congelada entre {spans[0][0]:.1f}s y {spans[0][1]:.1f}s"
    return True, ""


CHECK_PROMPT = """These are {n} frames, in order, from a 4-second AI-generated animation for an educational video (stylized 3D cartoon style is fine).
Intended scene: {image}
Intended motion: {motion}
Check ONLY for obvious AI mistakes a normal viewer would notice as weird or impossible: something moving where it can't
(a ship over land, a car through a wall), objects melting, merging, stretching or changing shape, things appearing or
disappearing, deformed bodies or extra limbs, things passing through each other, or the subject turning into something else.
Small imperfections are fine. Reply only JSON: {{"ok": true or false, "reason": "short reason in Spanish"}}"""


def gemini_check(clip, image_desc, motion):
    """Gemini mira fotogramas de la animación. Devuelve (ok, motivo); ok es None si no se pudo revisar."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key or not CFG.get("check_clips", True):
        return True, "sin revisión"
    import base64, urllib.request
    d, parts = duration(clip), []
    for j, t in enumerate((0.15, 0.4, 0.65, 0.9)):
        fr = clip.with_name(f"{clip.stem}_f{j}.jpg")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{d * t:.2f}", "-i", clip, "-frames:v", "1", "-vf", "scale=384:-2", fr])
        parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(fr.read_bytes()).decode()}})
        fr.unlink()
    parts.append({"text": CHECK_PROMPT.format(n=len(parts), image=image_desc, motion=motion)})
    body = json.dumps({"contents": [{"parts": parts}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}).encode()
    models = CFG.get("gemini_models", ["gemini-flash-latest", "gemini-flash-lite-latest"])
    for attempt in range(3):  # cada vuelta prueba todos los modelos; si todos están saturados, espera y reintenta
        for model in models:
            try:
                req = urllib.request.Request(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                    data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
                with urllib.request.urlopen(req, timeout=90) as r:
                    v = json.loads(json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"])
                if isinstance(v, list):
                    v = v[0]
                return bool(v.get("ok", True)), str(v.get("reason", ""))
            except Exception as e:  # saturado (503/429), lento o respuesta rara: pasa al otro modelo
                log(f"Revisión con Gemini {model} falló: {e}")
        if attempt < 2:
            time.sleep(20 * (attempt + 1))
    log("⚠️ No se pudo revisar con Gemini: el clip queda guardado y se revisa en la próxima corrida (no se publica sin aprobar)")
    return None, "sin revisión"


def clip_ok(clip, k, image_desc, motion, work):
    """Se revisa que la animación se mueva (sin tramos congelados) y Gemini busca errores de IA.
    Si falla, la borra para rehacerla.
    Si ya se rehízo `max_rejects` veces y sigue mal, también se borra la imagen de esa escena para empezar
    de cero con una imagen nueva. Nunca se publica una escena con imagen quieta."""
    mark, rej = work / f"scene{k}.ok", work / f"scene{k}.rej"
    if mark.exists():
        return True
    n = int(rej.read_text()) if rej.exists() else 0
    ok, why = clip_motion_ok(clip)  # primero lo gratis: que no tenga tramos quietos
    if ok:
        ok, why = gemini_check(clip, image_desc, motion)
    if ok is None:  # no se pudo revisar: queda guardada sin marca; no se publica hasta que Gemini la apruebe
        return False
    if ok:
        mark.touch()
        return True
    clip.unlink()
    if n >= CFG.get("max_rejects", 2):
        (work / f"scene{k}.png").unlink(missing_ok=True)
        rej.unlink(missing_ok=True)
        log(f"Clip {k} salió mal {n + 1} veces ({why}); en la próxima corrida pruebo con una imagen nueva")
        return False
    rej.write_text(str(n + 1))
    log(f"Clip {k} rechazado por la revisión ({why}); lo rehago")
    return False


# ---------------------------------------------------------------- Voz
def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


async def _tts(text, path):
    import edge_tts
    for attempt in range(6):  # el servicio de voz de Microsoft a veces corta sin mandar audio: reintenta
        try:
            await edge_tts.Communicate(text, CFG["voice"], rate=CFG["voice_rate"]).save(str(path))
            if Path(path).exists() and Path(path).stat().st_size > 1000:
                return
            raise RuntimeError("audio vacío")
        except Exception as e:
            if attempt == 5:
                raise
            log(f"La voz falló ({type(e).__name__}); reintento en {15 * (attempt + 1)} s")
            await asyncio.sleep(15 * (attempt + 1))


VOICE_WORDS = None  # con ElevenLabs: [[(inicio, fin), ...] por frase] = tiempo real de cada palabra para los subtítulos


def make_voice_eleven(text, work):
    # voz clonada de Valentín (ElevenLabs): todo el guion de una vez, con el tiempo real de cada frase
    import eleven
    frases = sentences(text)
    full, grupos = eleven.guion(frases, work, log)
    a, b = max(0.0, grupos[0][0][0] - 0.05), grupos[-1][-1][1] + 0.15
    raw = work / "voice_raw.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", full, "-af", f"atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS",
         "-ar", "48000", "-ac", "1", raw])
    voice = work / "voice.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
         "-ar", "48000", "-ac", "1", voice])
    global VOICE_WORDS
    VOICE_WORDS = [[(round(x - a, 3), round(y - a, 3)) for x, y, _ in g] for g in grupos]
    return voice, [(s, round(g[0][0] - a, 3), round(g[-1][1] - a, 3)) for s, g in zip(frases, grupos)]


def make_voice(text, work):
    global VOICE_WORDS
    VOICE_WORDS = None
    import eleven
    if eleven.activo():
        try:
            return make_voice_eleven(text, work)
        except Exception as e:  # sin créditos o caída del servicio: este video sale con la voz de siempre
            log(f"La voz de ElevenLabs falló ({str(e)[:200]}); sigue con la voz de siempre")
    pause = CFG["pause_between_sentences"]
    t, timeline, parts = 0.0, [], []
    for i, s in enumerate(sentences(text)):
        mp3, wav = work / f"v{i}.mp3", work / f"v{i}.wav"
        asyncio.run(_tts(s, mp3))
        run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af",
             "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
             "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
             "-ar", "48000", "-ac", "1", wav])
        d = duration(wav)
        timeline.append((s, t, t + d))
        parts.append(wav)
        t += d + pause
    gap = work / "gap.wav"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", pause, gap])
    lst = work / "list.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" + (f"file '{gap.as_posix()}'\n" if i < len(parts) - 1 else "")
                           for i, p in enumerate(parts)))  # sin silencio después de la última frase
    raw = work / "voice_raw.wav"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, raw])
    # normalizar el volumen en un paso aparte (dentro del armado cortaba el final de la voz)
    voice = work / "voice.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
         "-ar", "48000", "-ac", "1", voice])
    return voice, timeline


# ---------------------------------------------------------------- Subtítulos
def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def _norm(w):
    return re.sub(r"[^\wáéíóúñü]", "", w.lower())


def make_subs(timeline, out, highlight=(), video_len=None):
    st = CFG["captions"]
    stop = {"todos", "todo", "para", "como", "pero", "este", "esta", "cada", "solo", "tiene", "hasta", "desde"}
    hl = {_norm(w) for ph in highlight for w in ph.split()
          if (len(_norm(w)) >= 4 or _norm(w).isdigit()) and _norm(w) not in stop}
    color = st.get("highlight_color", "&H00D7FF&")
    caps = []
    for si, (sent, a, b) in enumerate(timeline):
        words = sent.split()
        real = VOICE_WORDS[si] if VOICE_WORDS and si < len(VOICE_WORDS) and len(VOICE_WORDS[si]) == len(words) else None
        k = 0
        weights = [len(w) + 2 for w in words]
        total = sum(weights)
        group, groups = [], []
        for w, wt in zip(words, weights):
            group.append((w, wt))
            if len(group) >= st["words_per_caption"] or re.search(r"[,.!?;:]$", w):
                groups.append(group); group = []
        if group:
            groups.append(group)
        t = a
        for g in groups:
            d = (b - a) * sum(x for _, x in g) / total
            ws = [w for w, _ in g]
            ws[-1] = ws[-1].rstrip(",;:")
            ws = [w.upper() if st["uppercase"] else w for w in ws]
            txt = " ".join(f"{{\\c{color}}}{w}{{\\c&HFFFFFF&}}" if _norm(w) in hl else w for w in ws)
            if real:  # sincronizado con la voz: aparece justo cuando se dice la primera palabra del grupo
                caps.append([real[k][0], real[k + len(g) - 1][1], txt])
            else:
                caps.append([t, t + d, txt])
            k += len(g)
            t += d
    for i in range(len(caps) - 1):  # sin huecos en las pausas
        caps[i][1] = caps[i + 1][0]
    pop = "{\\fscx85\\fscy85\\t(0,80,\\fscx100\\fscy100)}"
    lines = [f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{pop}{txt}" for a, b, txt in caps]
    end = video_len or (caps[-1][1] if caps else 0)
    if CFG.get("handle"):  # marca del canal arriba, por si lo suben a TikTok/Instagram
        lines.append(f"Dialogue: 1,{ts(0)},{ts(end)},Mark,,0,0,0,,{CFG['handle']}")
    if CFG.get("end_card", True) and end > 6:  # cartel final con la mascota
        a = end - CFG.get("end_card_seconds", 2.6)
        lines.append(f"Dialogue: 2,{ts(a)},{ts(end)},End,,0,0,0,,{{\\fscx40\\fscy40\\t(0,180,\\fscx110\\fscy110)\\t(180,300,\\fscx100\\fscy100)}}¡SUSCRIBITE!")
    out.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{st['font']},{st['size']},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,{st['outline']},0,2,80,80,{st['margin_bottom']},1
Style: Mark,{st['font']},38,&H60FFFFFF,&H60FFFFFF,&H90000000,&H00000000,0,0,0,0,100,100,1,0,1,2,0,8,40,40,150,1
Style: End,{st['font']},96,&H00FFFFFF,&H00FFFFFF,&H001A6BFF,&H00000000,0,0,0,0,100,100,2,0,1,8,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- Armado
def make_sfx(work, total, whooshes, pops):
    """Efectos de sonido propios (sin derechos de autor): whoosh en cada corte y pop en el dato fuerte."""
    wh, pp = work / "whoosh.wav", work / "pop.wav"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.45:c=pink:r=48000:a=0.9",
         "-af", "highpass=f=500,lowpass=f=5000,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.15,volume=0.5", wh])
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
         "aevalsrc=0.9*sin(2*PI*(500+900*exp(-28*t))*t)*exp(-22*t):s=48000:d=0.18", pp])
    ev = [(wh, max(0.0, t - 0.3)) for t in whooshes] + [(pp, t) for t in pops]
    out = work / "sfx.wav"
    if not ev:
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{total:.2f}", out])
        return out
    ins, ch = [], []
    for k, (f, t) in enumerate(ev):
        ins += ["-i", f]
        ch.append(f"[{k}:a]adelay={int(t * 1000)}:all=1[e{k}]")
    fc = ";".join(ch) + ";" + "".join(f"[e{k}]" for k in range(len(ev))) + \
        f"amix=inputs={len(ev)}:normalize=0,apad,atrim=0:{total:.2f}[a]"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[a]", "-ac", "1", "-ar", "48000", out])
    return out


def mascot_png(work):
    b = ROOT / "mascot.b64"
    if not b.exists():
        return None
    import base64
    p = work / "mascot.webp"
    p.write_bytes(base64.b64decode(b.read_text()))
    return p


def assemble(visuals, voice, subs, total, out, sfx=None, mascot=None):
    """visuals: lista de (archivo, es_video, segundos en pantalla[, opciones]). Solo se aceptan animaciones.
    Opciones para videos: full = duración de toda la escena, start = desde qué segundo de la escena empieza
    este tramo, zoom = acercamiento (ej. 1.12) para hacer un corte de ritmo dentro de la misma animación."""
    inputs, chains = [], []
    look = f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.6,fps={FPS},setsar=1"
    for i, v in enumerate(visuals):
        f, is_video, secs = v[:3]
        opt = v[3] if len(v) > 3 else {}
        if not is_video:  # regla del canal: nunca una imagen quieta en un video
            raise RuntimeError(f"Se intentó armar el video con una imagen quieta ({Path(f).name}): no se publica")
        d = duration(f)
        full, start, zoom = opt.get("full", secs), opt.get("start", 0.0), opt.get("zoom", 1.0)
        # cámara lenta suave hasta cubrir toda la escena (+2 % de margen): así el último cuadro nunca queda congelado
        stretch = max(full / d * 1.02, 1.0)
        punch = f",scale={round(W * zoom / 2) * 2}:{round(H * zoom / 2) * 2}:flags=lanczos,crop={W}:{H},setsar=1" if zoom > 1 else ""
        inputs += ["-i", f]
        chains.append(f"[{i}:v]setpts={stretch:.4f}*PTS,{look}{punch},tpad=stop_mode=clone:stop_duration=0.2,"
                      f"trim={start:.3f}:{start + secs:.3f},setpts=PTS-STARTPTS[s{i}]")
    n = len(visuals)
    fontsdir = (ROOT / "fonts").as_posix()
    vf = ";".join(chains) + ";" + "".join(f"[s{i}]" for i in range(n)) + \
        f"concat=n={n}:v=1:a=0,ass={subs.as_posix()}:fontsdir={fontsdir}[v]"
    vi, ai, si, mi = n, n + 1, n + 2, n + 3
    extra = ["-i", sfx] if sfx else ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=48000:cl=mono"]
    if mascot:  # la mascota entra saltando en el cartel final
        a = total - CFG.get("end_card_seconds", 2.6)
        extra += ["-loop", "1", "-t", f"{total:.2f}", "-i", mascot]
        vf = vf.replace("[v]", "[v0]") + (f";[{mi}:v]scale=-1:430,format=rgba[m];"
              f"[v0][m]overlay=x=(W-w)/2:y='if(lt(t-{a:.2f},0.35),H-(H-470)*(t-{a:.2f})/0.35,470)':enable='gte(t,{a:.2f})'[v]")
    tracks = sorted(p for p in (ROOT / "music").rglob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a", ".ogg"))
    if CFG.get("music_code", False):  # tema electrónico alegre hecho con código, distinto en cada video
        import random
        import music as music_gen
        track = music_gen.make_track(total + 2, random.randrange(10 ** 6), subs.with_name("music.wav"))
        tracks, start = [track], 0.0
        log("Música: tema hecho con código")
    if tracks:  # música de fondo que baja sola cuando habla la voz
        import random
        if not CFG.get("music_code", False):
            track = random.choice(tracks)
            start = random.uniform(0, max(0.0, duration(track) - total - 2))
            log(f"Música: {track.name}")
        ain = ["-ss", f"{start:.2f}", "-stream_loop", "-1", "-i", track]
        m = CFG["music"]
        af = (f"[{vi}:a]aresample=48000,asplit=2[vo][key];"
              f"[{ai}:a]aresample=48000,aformat=channel_layouts=mono,volume={m['volume']},afade=t=in:d=1[mus];"
              f"[mus][key]sidechaincompress=threshold=0.06:ratio={m['duck_ratio']}:attack=30:release=500[duck];"
              f"[{si}:a]aresample=48000,volume={CFG.get('sfx_volume', 0.5)}[fx];"
              f"[vo][duck][fx]amix=inputs=3:duration=first:normalize=0,apad=pad_dur=2,afade=t=out:st={total - 0.12:.2f}:d=0.12[a]")
    else:  # sin música: un zumbido ambiente muy bajo
        ain = ["-f", "lavfi", "-i", "anoisesrc=color=brown:amplitude=0.5:r=48000"]
        af = (f"[{ai}:a]lowpass=f=320,volume={CFG['ambience_volume']}[amb];[{vi}:a]aresample=48000[vo];"
              f"[{si}:a]aresample=48000,volume={CFG.get('sfx_volume', 0.5)}[fx];"
              f"[vo][amb][fx]amix=inputs=3:duration=first:normalize=0,apad=pad_dur=2,afade=t=out:st={total - 0.12:.2f}:d=0.12[a]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-i", voice, *ain, *extra,
         "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]", "-t", f"{total:.2f}",
         "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])


# ---------------------------------------------------------------- YouTube
def youtube_title(idea):
    t = idea.get("yt_title") or idea["title"]
    t = re.sub(r"\s*\((pedido|para) [^)]*\)", "", t).strip()  # 08/12: el nombre del seguidor no le dice nada a YouTube
    if idea.get("largo"):  # 09/12: recopilados largos (recopilado.py) no llevan #shorts
        return t[:100]
    return f"{t} #shorts"[:100]


def youtube_description(idea):
    hook = idea.get("descripcion") or sentences(idea["narration"])[0]  # 23/12: "descripcion" para los que no son un dato (consejos)
    if not idea.get("descripcion") and ":" in hook[:45]:  # el llamado del gancho ("Escuchame, forro: ...") no va en la descripción
        hook = hook.split(":", 1)[1].strip()
        hook = hook[:1].upper() + hook[1:]
    tags = [re.sub(r"[^\wáéíóúñü]", "", t.lower()) for t in idea.get("tags", [])]
    hashtags = " ".join(f"#{t}" for t in dict.fromkeys(tags + ["curiosidades", "sabiasque", "datoscuriosos", "shorts"]) if t)
    credito = f"{idea['credito']}\n\n" if idea.get("credito") else ""  # créditos que pide una licencia (ej. CC BY-SA)
    return (f"{hook}\n\n"
            + (f"{idea['question']} Contalo en los comentarios 👇\n" if idea.get("descripcion") and idea.get("question")
               else "🤔 ¿Lo sabías? Contalo en los comentarios 👇\n") +
            "🔔 Suscribite: un dato nuevo todos los días.\n\n"
            f"{credito}{hashtags}")


def upload(video, idea, work, publish_at):
    """Sube el video. Con publish_at (UTC, RFC3339) queda privado y YouTube lo publica solo a esa hora.
    Devuelve (id, publish_at) o None si no hay datos de YouTube."""
    need = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
    if not all(os.environ.get(k) for k in need):
        log("Sin datos de YouTube: el video queda para descargar desde GitHub.")
        return None
    from googleapiclient.http import MediaFileUpload
    mark = work / "uploaded.json"
    if mark.exists():  # una corrida anterior ya lo subió (y quizás no pudo guardar done.json)
        m = json.loads(mark.read_text(encoding="utf-8"))
        try:  # si ese video se borró de YouTube (por ejemplo para resubirlo con otra voz), la marca ya no vale
            vivo = bool(youtube_client().videos().list(part="id", id=m["id"]).execute().get("items"))
        except Exception as e:
            log(f"No pude revisar si sigue en YouTube ({str(e)[:120]}); no lo subo de nuevo")
            vivo = True
        if vivo:
            log(f"Este video ya se subió en una corrida anterior (https://youtube.com/shorts/{m['id']}): no lo subo de nuevo.")
            return m["id"], m.get("publish_at")
        log(f"El video que había subido antes ({m['id']}) ya no está en YouTube: lo subo de nuevo.")
        mark.unlink()
    yt = youtube_client()
    dup = recent_upload(yt, youtube_title(idea))
    if dup:
        log(f"Este video ya estaba subido (https://youtube.com/shorts/{dup[0]}): no lo subo de nuevo.")
        return dup
    status = {"privacyStatus": CFG["privacy"], "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    if publish_at:  # se sube privado y YouTube lo publica solo a la hora elegida
        status.update(privacyStatus="private", publishAt=publish_at)
    body = {
        "snippet": {"title": youtube_title(idea),
                    "description": youtube_description(idea),
                    "tags": list(dict.fromkeys(idea.get("tags", []) + CFG["extra_tags"]))[:15],
                    "categoryId": "27", "defaultLanguage": "es", "defaultAudioLanguage": "es"},
        "status": status,
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    log("Subido: https://youtube.com/shorts/" + resp["id"] +
        (f" (se publica solo el {ar_text(publish_at)} hora AR)" if publish_at else " (público ya)"))
    mark.write_text(json.dumps({"id": resp["id"], "publish_at": publish_at, "date": slot_day(publish_at)}), encoding="utf-8")
    extras(yt, resp["id"], idea, comment=not publish_at)  # si está programado, el comentario va cuando sea público
    return resp["id"], publish_at


def recent_upload(yt, title):
    """Busca entre los últimos videos del canal uno con el mismo título; devuelve (id, publish_at) o None."""
    try:
        ch = yt.channels().list(part="contentDetails", mine=True).execute()
        up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
        res = yt.playlistItems().list(part="snippet", playlistId=up, maxResults=15).execute()
        for it in res.get("items", []):
            if it["snippet"]["title"].strip() == title.strip():
                vid = it["snippet"]["resourceId"]["videoId"]
                st = yt.videos().list(part="status", id=vid).execute().get("items", [{}])[0].get("status", {})
                pa = st.get("publishAt")
                if pa:  # "2026-11-08T00:30:00Z" o con milisegundos
                    pa = iso(datetime.fromisoformat(pa.replace("Z", "+00:00")))
                return vid, pa
    except Exception as e:
        log(f"No pude revisar si ya estaba subido ({str(e)[:120]})")
    return None


def youtube_client():
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"],
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"],
                        token_uri="https://oauth2.googleapis.com/token")
    return build("youtube", "v3", credentials=creds)


def post_comment(yt, vid, idea):
    q = idea.get("question") or CFG.get("comment", "🤯 ¿Lo sabías? Escribí SÍ o NO 👇 ¿Qué tema querés para mañana?")
    try:
        yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": vid, "topLevelComment": {
            "snippet": {"textOriginal": q}}}}).execute()
        log("Comentario publicado")
        return True
    except Exception as e:
        log(f"Sin comentario automático ({str(e)[:120]})")
        return False


def pending_comments(done, ideas):
    """Comenta los videos programados que ya se hicieron públicos."""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    todo = [k for k, v in done.items() if v.get("comment_pending") and v.get("publish_at", "") <= now]
    if not todo or not os.environ.get("YT_REFRESH_TOKEN"):
        return False
    yt, by = youtube_client(), {i["id"]: i for i in ideas}
    for k in todo:
        if k in by and post_comment(yt, done[k]["youtube_id"], by[k]):
            done[k].pop("comment_pending", None)
    return True


def extras(yt, vid, idea, comment=True):
    """Comentario con pregunta + lista por tema. Necesita el permiso youtube.force-ssl; si no está, se saltea."""
    if comment:
        post_comment(yt, vid, idea)
    name = idea.get("playlist")
    if not name:
        return
    try:
        pid = None
        req = yt.playlists().list(part="snippet", mine=True, maxResults=50)
        while req and not pid:
            res = req.execute()
            pid = next((p["id"] for p in res.get("items", []) if p["snippet"]["title"] == name), None)
            req = yt.playlists().list_next(req, res)
        if not pid:
            pid = yt.playlists().insert(part="snippet,status", body={
                "snippet": {"title": name, "description": f"{name}: datos curiosos en 30 segundos. Uno nuevo cada día."},
                "status": {"privacyStatus": "public"}}).execute()["id"]
        for attempt in range(4):  # YouTube a veces responde 409 apenas se sube el video: espera y reintenta
            try:
                yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}}).execute()
                break
            except Exception as e:
                if getattr(getattr(e, "resp", None), "status", None) != 409 or attempt == 3:
                    raise
                time.sleep(15 * (attempt + 1))
        log(f"Agregado a la lista: {name}")
    except Exception as e:
        log(f"Sin lista ({str(e)[:120]})")


# ---------------------------------------------------------------- Ideas nuevas solas
IDEA_PROMPT = """Eres el guionista del canal de YouTube Shorts "El Porqué de Todo": datos curiosos explicados en 30 segundos.
Escribe {n} ideas NUEVAS en español rioplatense de Argentina, como habla un pibe de Buenos Aires: con voseo (vos tenés, sabés, comés, mirá, imaginate; nunca tú/tienes/sabes) y palabras argentinas (frutilla, banana, ananá, palta, ají picante, auto, manejar). Tono re zarpado y gracioso, como un amigo argentino que te bardea sin filtro: puteá al espectador casi en cada frase, con puteadas FUERTES y VARIADAS, distintas en cada video (no repitas siempre las mismas; mezclá entre: la concha de la lora, la puta madre, la puta que te parió, hijo de puta, forro de mierda, pedazo de mierda, sorete, soretazo, pelotudo, pelotudo a cuerda, boludo, flor de boludo, mogólico, pajero, cagón, chupapija, la concha de tu hermana, andá a cagar, me cago en todo, cabeza de termo, salamín, ortiva, forro, garca, tarado), con chistes cancheros y bien argentinos. Que quede re divertido: la puteada es parte del chiste, no un insulto suelto. Nada de discriminación (ni por gordo, raza, religión ni orientación) ni chistes de violencia. La narración ARRANCA con un llamado directo y zarpado al espectador que corte el scroll (pattern interrupt), seguido de dos puntos y enseguida el dato: por ejemplo "Escuchame, forro: …", "Prestá atención, pelotudo: …", "Pará de scrollear, sorete: …", "Mirá esto, la concha de la lora: …", "Ey, pajero: …". Variá el llamado en cada video, nunca el mismo dos veces seguidas. Temas distintos a estos ya usados:
{used}

Reglas:
- Solo datos reales y comprobados por la ciencia. Si no estás seguro de un dato, no lo uses.
- GANCHO: después del llamado ("Escuchame, forro:"), la primera frase dice YA lo más sorprendente del video, lo mismo que promete "yt_title". Nunca guardar la promesa del título para el final.
- Nunca empezar explicando ("Cuando cortás...", "La lluvia va..."). Los ganchos que mejor funcionan en el canal: una contradicción ("Un clavo de acero se hunde, pero un barco de miles de toneladas flota") o algo que todos vivieron con un giro ("Se te arrugan los dedos en el agua. Parece que absorben agua, pero no").
- La última frase es un final "wow".
- Narración de 70 a 85 palabras, frases cortas y fáciles de decir en voz alta. Números escritos en letras.
- El canal es de TODOS los temas (espacio, ciencia, cuerpo humano, historia, comida, tecnología, inventos, deportes, lugares, dinero, animales, vida cotidiana): mezclá temas distintos, con algo que todos vivieron.
- "yt_title" lleva una cifra concreta ("10 veces", "el doble", "68 años") o una contradicción clara.
- 5 escenas: "image" en inglés describiendo una imagen 3D estilo animación, y las 5 llevan "motion" en inglés (movimiento simple de 4 segundos).
- "motion" realista y chico: describe solo cómo se mueve lo que YA está en esa imagen (algo que respira, se balancea o fluye) y la cámara despacio. Nunca nombres en "motion" cosas que no aparecen en la escena, ni siquiera para decir que no se muevan. Los objetos grandes no viajan por la imagen: se quedan en su lugar.
- "playlist" es una de: Cuerpo humano, Espacio, Ciencia loca, Comida increíble, Inventos por accidente, Mitos falsos, Naturaleza, Lugares increíbles.
- "highlight": 2 palabras o frases cortas de la narración para resaltar en amarillo.
- "yt_title": título corto que dé curiosidad, con un emoji al final.

Devuelve SOLO un JSON con una lista de objetos con estas claves: title, yt_title, narration, scenes, tags, playlist, highlight.
Ejemplo de una idea:
{example}"""


def gemini_ideas(ideas, n=10):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return []
    import urllib.request
    used = "\n".join("- " + i["title"] for i in ideas)
    ex = {k: ideas[-1][k] for k in ("title", "yt_title", "narration", "scenes", "tags", "playlist", "highlight") if k in ideas[-1]}
    prompt = IDEA_PROMPT.format(n=n, used=used, example=json.dumps(ex, ensure_ascii=False))
    if CFG.get("idea_focus"):  # temas que mejor andan en el canal (se ajusta en config.json)
        prompt += "\n\n" + CFG["idea_focus"]
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.9}}).encode()
    for model in CFG.get("gemini_models", ["gemini-flash-latest", "gemini-2.5-flash"]):
        try:
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                data=body, headers={"Content-Type": "application/json", "x-goog-api-key": key})
            with urllib.request.urlopen(req, timeout=180) as r:
                txt = json.loads(r.read())["candidates"][0]["content"]["parts"][0]["text"]
            new = json.loads(txt)
            good = []
            for it in new:
                sc = it.get("scenes", [])
                if (isinstance(it.get("narration"), str) and 50 <= len(it["narration"].split()) <= 100
                        and len(sc) >= 3 and all("image" in x for x in sc) and it.get("title")):
                    good.append(it)
            log(f"Gemini ({model}) escribió {len(good)} ideas nuevas")
            return good
        except Exception as e:
            log(f"Gemini {model} falló: {e}")
    return []


def refill_ideas(ideas, done):
    pending = [i for i in ideas if i["id"] not in done]
    if len(pending) >= CFG.get("min_pending_ideas", 7):
        return ideas
    new = gemini_ideas(ideas)
    if not new:
        if len(pending) < 3:
            log("⚠️ Quedan muy pocas ideas. Pedile a Claude más ideas o cargá GEMINI_API_KEY.")
        return ideas
    nxt = max(int(i["id"]) for i in ideas) + 1
    for k, it in enumerate(new):
        it["id"] = f"{nxt + k:03d}"
        ideas.append(it)
    (ROOT / "ideas.json").write_text(json.dumps(ideas, ensure_ascii=False, indent=2), encoding="utf-8")
    return ideas


# ---------------------------------------------------------------- Horarios
def now_utc():
    return datetime.now(timezone.utc)


def today_ar():
    return datetime.now(AR).strftime("%Y-%m-%d")


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def ar_text(s):
    return parse_iso(s).astimezone(AR).strftime("%d/%m %H:%M")


def slot_day(s):
    """Día (AR) en que sale el video: el del horario programado, o hoy si se publicó directo."""
    return parse_iso(s).astimezone(AR).strftime("%Y-%m-%d") if s else today_ar()


def slots(now, days=6):
    """Horarios de publicación de los próximos días: [(hora UTC, es_principal)], en orden.
    publish_slots_ar = los principales (siempre se llenan); extra_slots_ar = solo para ponerse al día con TikTok (extra_si_atrasados)."""
    out, start = [], now.astimezone(AR).date() - timedelta(days=1)
    for dd in range(days + 1):
        day = start + timedelta(days=dd)
        for main, key in ((True, "publish_slots_ar"), (False, "extra_slots_ar")):
            for hhmm in CFG.get(key) or []:
                h, m = map(int, hhmm.split(":"))
                out.append((datetime(day.year, day.month, day.day, h, m, tzinfo=AR).astimezone(timezone.utc), main))
    return sorted(out)


def next_slot(done, now=None):
    """El mejor horario libre para el próximo video terminado (UTC), o None si no hay horarios configurados.
    - Nunca a menos de min_lead_minutes (YouTube tiene que tenerlo procesado) ni a menos de min_gap_hours de otro video.
    - Un horario extra (ej. mediodía) se usa solo si ya hay extra_if_queued videos programados esperando:
      o sea, cuando sobran videos. Así los horarios principales (los de más público) se llenan primero."""
    now = now or now_utc()
    taken = [parse_iso(v["publish_at"]) for v in done.values() if v.get("publish_at")]
    queued = sum(1 for t in taken if t > now)
    gap = timedelta(hours=CFG.get("min_gap_hours", 2.5))
    lead = timedelta(minutes=CFG.get("min_lead_minutes", 25))
    free = [(t, main) for t, main in slots(now) if t >= now + lead and all(abs(t - x) >= gap for x in taken)]
    best = next((t for t, main in free if main), None)
    extra = next((t for t, main in free if not main and (best is None or t < best)), None)
    # 29/12 (Valentín): los extra (12:00 y 19:00) ponen a YouTube al día con TikTok y se apagan solos: se usan solo si
    # hay al menos extra_si_atrasados videos que ya salieron en TikTok y en YouTube no.
    n = CFG.get("extra_si_atrasados")
    if extra and n:
        ideas = json.loads((ROOT / "ideas.json").read_text(encoding="utf-8"))
        if len(adelantables(ideas, done, extra)) >= n:
            return extra
    elif extra and (best is None or queued >= CFG.get("extra_if_queued", 1)):
        return extra
    return best


def give_up(msg):
    """Marca la corrida en rojo para que GitHub mande un mail de aviso."""
    log(f"❌ {msg}")
    sys.exit(1)


def quality_check(out, total, n_scenes, style, work=None, idea=None):
    """Control de calidad antes de publicar: ningún video que falle esto se sube.
    Devuelve (motivos, escenas):
      motivos = problemas graves → NO se sube y se avisa por mail (escena quieta de más de max_still_seconds,
                audio y video de distinto largo, falta una escena animada, formato o duración mal);
      escenas = escenas con algún tramo quieto de ≥ max_frozen_seconds (se rehacen solas)."""
    motivos = []
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(out)]))
    v = [x for x in info["streams"] if x["codec_type"] == "video"]
    a = [x for x in info["streams"] if x["codec_type"] == "audio"]
    d = float(info["format"].get("duration") or 0)
    if not v:
        motivos.append("el archivo no tiene imagen")
    elif (int(v[0]["width"]), int(v[0]["height"])) != (W, H):
        motivos.append(f"el tamaño es {v[0]['width']}x{v[0]['height']} y tiene que ser {W}x{H}")
    if not a:
        motivos.append("el video no tiene audio")
    if v and a:
        vd, ad = float(v[0].get("duration") or d), float(a[0].get("duration") or d)
        if abs(vd - ad) > CFG.get("max_av_diff_seconds", 0.3):
            motivos.append(f"el audio dura {ad:.1f}s y la imagen {vd:.1f}s (no coinciden)")
    if total and abs(d - total) > 0.6:
        motivos.append(f"dura {d:.1f}s y tenía que durar {total:.1f}s")
    if style == "ai" and work is not None and idea:  # cada escena tiene que tener su animación aprobada
        faltan = [k for k in range(1, len(idea["scenes"]) + 1)
                  if not ((work / f"scene{k}.mp4").exists() and (work / f"scene{k}.ok").exists())]
        if faltan:
            motivos.append("falta la animación de la(s) escena(s) " + ", ".join(map(str, faltan)))
    escenas = []
    if v:
        # se mira la franja del medio: los subtítulos (abajo) y el nombre del canal (arriba) quedan afuera
        spans = frozen_spans(out, CFG.get("max_frozen_seconds", 1.0), crop=f"crop={W}:{int(H * 0.5)}:0:{int(H * 0.14)}")
        per = (total or d) / n_scenes
        escenas = sorted({min(int(t / per) + 1, n_scenes) for a_, b_ in spans for t in (a_, max(a_, b_ - 0.01))})
        for a_, b_ in spans:
            log(f"⚠️ Imagen quieta en el video armado entre {a_:.1f}s y {b_:.1f}s")
        largos = [(a_, b_) for a_, b_ in spans if b_ - a_ > CFG.get("max_still_seconds", 2.0)]
        if largos:
            motivos.append(f"imagen quieta más de {CFG.get('max_still_seconds', 2.0):g} s (" +
                           ", ".join(f"de {a_:.1f}s a {b_:.1f}s" for a_, b_ in largos) + ")")
    return motivos, escenas


REJECT_FAILED = []  # avisos que no se pudieron mandar: la corrida termina en rojo (GitHub manda su mail)


def reject(idea, motivos, style, work, despues):
    """El video NO se sube: lo anota en el log y avisa por mail con el motivo.
    El mail sale de un "issue" del repo (GitHub le manda un mail al dueño). Una vez por motivo y por idea."""
    log(f"❌ Control de calidad: el video {idea['id']} NO se sube: " + "; ".join(motivos))
    print(f"::error title=Video {idea['id']} rechazado::" + "; ".join(motivos), flush=True)
    firma = re.sub(r"[\d.,]+", "#", " | ".join(motivos))  # sin números: mismos problemas = mismo aviso
    mark = work / "rechazo.txt"
    if mark.exists() and mark.read_text(encoding="utf-8") == firma:
        log("(este mismo motivo ya se avisó por mail: no lo repito)")
        return
    tok, repo = os.environ.get("GH_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not (tok and repo):
        REJECT_FAILED.append(idea["id"])
        return
    run_url = f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{repo}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
    owner = repo.split("/")[0]
    body = (f"@{owner} El video **{idea['id']} — {idea['title']}** (estilo {style}) **NO se subió** porque:\n\n" +
            "\n".join(f"- {m}" for m in motivos) + f"\n\n**Qué pasa ahora:** {despues}\n\nLog: {run_url}")
    title = f"Video {idea['id']} rechazado por el control de calidad"
    import urllib.request

    def gh(method, path, data=None):
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}{path}", method=method,
                                     data=json.dumps(data).encode() if data else None,
                                     headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"null")
    try:
        abiertos = gh("GET", "/issues?state=open&per_page=100")
        prev = next((i for i in abiertos if i.get("title") == title and not i.get("pull_request")), None)
        if prev:
            gh("POST", f"/issues/{prev['number']}/comments", {"body": body})
        else:
            gh("POST", "/issues", {"title": title, "body": body})
        mark.write_text(firma, encoding="utf-8")
        log("Aviso por mail enviado (issue en GitHub).")
    except Exception as e:
        log(f"No se pudo mandar el aviso por mail ({e}): la corrida termina en rojo para que GitHub avise.")
        REJECT_FAILED.append(idea["id"])


# ---------------------------------------------------------------- Resubidos
# Videos que pegaron en Instagram pero quedaron trabados en YouTube: resubir.py los anota en resubidos.json
# ("rehacer"). Acá se REHACEN de cero con el mismo guion (1080x1920, como cualquier video nuevo; nunca se usa la copia
# de Instagram, que viene en menor calidad), uno por día, y cuando el nuevo está subido el viejo pasa a privado.
def load_resubidos():
    p = ROOT / "resubidos.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save_resubidos(resub):
    (ROOT / "resubidos.json").write_text(json.dumps(resub, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def resubido_ese_dia(resub, done, slot):
    """¿Ya hay un video resubido que sale el mismo día (AR) que este horario?"""
    dia = slot_day(iso(slot)) if slot else today_ar()
    return any(r.get("estado") == "subido" and done.get(k, {}).get("date") == dia for k, r in resub.items())


def rehacer_uno(idea, done, slot, resub):
    k, r = idea["id"], resub[idea["id"]]
    viejo = done.pop(k)  # se genera como una idea nueva; si no llega a subirse, queda todo como estaba
    res = make_idea(idea, done, slot, set())
    if res != "uploaded" or k not in done:
        done[k] = viejo
        return res
    done[k]["resubido"] = True
    r.update(estado="subido", youtube_nuevo=done[k]["youtube_id"], subido=today_ar())
    try:
        yt = youtube_client()
        it = yt.videos().list(part="status", id=r["youtube_viejo"]).execute().get("items", [])
        if it:
            st = {x: y for x, y in it[0]["status"].items()
                  if x in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia")}
            st["privacyStatus"] = "private"
            yt.videos().update(part="status", body={"id": r["youtube_viejo"], "status": st}).execute()
            r["viejo_privado"] = True
            log(f"El video viejo ({r['youtube_viejo']}) pasó a privado (no se borró).")
    except Exception as e:
        log(f"No pude pasar a privado el video viejo {r['youtube_viejo']} ({str(e)[:150]}): hacelo a mano en YouTube Studio.")
    save_resubidos(resub)
    return res


def adelantables(ideas, done, slot, ya=()):
    """25/12: ideas con "desde" más adelante que YA salieron en TikTok a la hora de este horario, la más vieja primero.
    Van detrás de las que tocan ese día: rellenan los horarios que si no quedarían vacíos. Antes la cola tenía un video
    por día y YouTube salteaba el resto de los horarios aunque hubiera videos listos y ya publicados en TikTok."""
    try:
        import cola_ig
        salio = cola_ig._tiktok(now_utc())
        nunca = {str(x) for x in cola_ig.leer("tiktok_programados.json", {}).get("no_publicar", [])}
    except Exception as e:
        log(f"No pude leer lo que salió en TikTok ({str(e)[:100]}): sigo solo con las fechas de la cola.")
        return []
    hora = slot or now_utc()
    r = [i for i in ideas if i["id"] not in done and i["id"] not in ya and i["id"] not in nunca
         and not i.get("largo") and not i.get("pausa") and not i.get("publicar_ar")
         and i["id"] in salio and salio[i["id"]] <= hora]
    return sorted(r, key=lambda i: salio[i["id"]])


def en_orden(pending, ideas, done, slot):
    """29/12: orden de salida en YouTube. Antes se tomaba el orden de ideas.json: 11 bichos ya publicados en TikTok quedaron
    esperando hasta enero mientras salían los consejos, y el 28/12 fueron tres consejos y ningún bicho.
    Ahora sale primero lo más atrasado (el día que salió en TikTok o su "desde", lo que pase antes) y como mucho
    max_consejos_dia consejos absurdos ("solo_youtube") por día, siempre que haya otra cosa para poner."""
    try:
        import cola_ig
        salio = cola_ig._tiktok(now_utc())
    except Exception as e:
        log(f"No pude leer lo que salió en TikTok ({str(e)[:100]}): ordeno solo por fecha.")
        salio = {}
    hora = slot or now_utc()
    dia = slot_day(iso(slot)) if slot else today_ar()
    consejo = {i["id"] for i in ideas if i.get("solo_youtube")}
    hoy = sum(1 for k, v in done.items() if k in consejo and v.get("publish_at") and slot_day(v["publish_at"]) == dia)
    lleno = hoy >= CFG.get("max_consejos_dia", 2)

    def clave(i):
        t = salio.get(i["id"])
        fechas = [x for x in (i.get("desde"), slot_day(iso(t)) if t and t <= hora else None) if x]
        return (lleno and i["id"] in consejo, min(fechas) if fechas else "9999", t.timestamp() if t else 9e12)
    return sorted(pending, key=clave)


# ---------------------------------------------------------------- Principal
def make_one(ideas, done, slot):
    """Avanza el próximo video. Devuelve "uploaded", "wait" (le falta algo; sigue en otro intento) o "noideas"."""
    manual_dir = ROOT / "manual"  # videos hechos a mano (en tandas): si hay uno listo, pasa primero
    hechos = {p.stem for p in manual_dir.glob("*.mp4")} if manual_dir.exists() else set()
    hechos |= {i["id"] for i in ideas if i.get("recopilado")}  # 09/12: los recopilados largos se arman al subirlos
    resub = load_resubidos()
    rehacer = [k for k, r in resub.items() if r.get("estado") == "rehacer" and k in done]
    if CFG.get("solo_manual"):  # 08/12 Valentín: nada de videos con el motor viejo (gastan ElevenLabs al pedo)
        rehacer = []
    if rehacer and resubido_ese_dia(resub, done, slot):
        log(f"Ya sale un video rehecho ese día: los que faltan ({', '.join(rehacer)}) esperan al próximo.")
        rehacer = []
    idea = next((i for i in ideas if i["id"] in rehacer), None)  # uno por día, antes que lo demás
    if idea:
        log(f"Idea {idea['id']}: {idea['title']} (se rehace de cero: en YouTube había quedado trabada)")
        return rehacer_uno(idea, done, slot, resub)
    dia = slot_day(iso(slot)) if slot else today_ar()  # "desde" en ideas.json: esa idea no sale antes de ese día (AR)
    pending = [i for i in ideas if i["id"] not in done and i.get("desde", "") <= dia]
    pending += adelantables(ideas, done, slot, {i["id"] for i in pending})
    pending = en_orden(pending, ideas, done, slot)
    if CFG.get("solo_manual"):  # solo los hechos a mano (manual/<id>.mp4); el resto espera, sin generar nada
        sin = [i["id"] for i in pending if i["id"] not in hechos]
        pending = [i for i in pending if i["id"] in hechos]
        if sin:
            log(f"solo_manual: no se generan con el motor viejo ({', '.join(sin[:20])})")
    if not pending:
        log("No quedan ideas nuevas. Agregá más a ideas.json.")
        return "noideas"
    idea = next((i for i in pending if i["id"] in hechos), pending[0])
    log(f"Idea {idea['id']}: {idea['title']}")
    return make_idea(idea, done, slot, hechos)


def make_idea(idea, done, slot, hechos):
    """Arma y sube el video de una idea (hecho a mano si está en manual/, si no se genera)."""
    manual_dir = ROOT / "manual"
    if idea.get("recopilado") and not (manual_dir / f"{idea['id']}.mp4").exists():
        # 09/12: recopilado largo (recopilado.py): en el repo solo está la receta (pesa ~400 MB, GitHub no deja
        # archivos de más de 100 MB); se arma acá con los videos que ya están en demo/plugin/
        log(f"Armando el recopilado {idea['id']} ({len(idea['recopilado'])} videos)")
        subprocess.run([sys.executable, str(ROOT / "recopilado.py"), str(manual_dir / f"{idea['id']}.mp4")]
                       + idea["recopilado"], check=True, cwd=ROOT)
    if idea["id"] in hechos:  # video hecho a mano: se publica tal cual (después de la misma revisión)
        log("Estilo de este video: hecho a mano")
        work = ROOT / "work" / f"manual_{idea['id']}"  # carpeta aparte: no borra lo empezado de otra idea
        work.mkdir(parents=True, exist_ok=True)
        OUT.mkdir(exist_ok=True)
        out = OUT / f"short_{idea['id']}.mp4"
        # 22/12 (Valentín): YouTube lleva el video COMPLETO, igual que TikTok e Instagram. El corto de 25-32 s
        # (manual/yt/, corto.py) solo se usa si config.json tiene "yt_corto": true. Una prueba de ganchos
        # (canal.py gancho) deja su versión en manual/yt_gancho/<id>.mp4 y esa sí reemplaza a la de YouTube.
        gancho = manual_dir / "yt_gancho" / f"{idea['id']}.mp4"
        corto = manual_dir / "yt" / f"{idea['id']}.mp4"
        elegido = manual_dir / f"{idea['id']}.mp4"
        if gancho.exists():
            log("Versión de la prueba de ganchos para YouTube (manual/yt_gancho/)")
            elegido = gancho
        elif CFG.get("yt_corto") and corto.exists():
            log("Versión corta para YouTube (manual/yt/)")
            elegido = corto
        shutil.copy(elegido, out)
        return publish_ready(idea, done, slot, work, out, "manual")
    work = ROOT / "work" / idea["id"]
    # lo ya generado de esta idea (en un intento anterior) se reutiliza; lo de ideas viejas se borra
    for d in (ROOT / "work").glob("*"):
        if d.is_dir() and d.name != idea["id"]:
            shutil.rmtree(d, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    for f in list(work.glob("scene*.still")) + list(work.glob("scene*b.png")):  # restos del modo viejo con imágenes
        f.unlink()

    # Motor "escena" (pedido de Valentín, 24/11): Gemini escribe una animación propia para cada video, como las hechas
    # a mano. Cadena para que nunca se suba algo mal: escena → motor cine → animación con código de antes → esperar.
    if CFG.get("motor_escena") and not (work / "escena_off").exists() and video_style(done, work) == "code":
        log("Estilo de este video: escena animada propia (motor escena)")
        try:
            import escena
            out, total_e = escena.make_video(idea, work, OUT / f"short_{idea['id']}.mp4", CFG)
        except Exception as e:
            log(f"El motor escena falló ({str(e)[:300]}); sigue con el motor cine")
            (work / "escena_off").write_text("1")
        else:
            return publish_ready(idea, done, slot, work, out, "escena", total_e)

    # Motor "cine" (motion graphics automáticos): en el turno de la animación con código, si está activado.
    # Si falla, este video sigue con la animación con código de antes y, si también falla, con IA.
    if CFG.get("code_engine") == "cine" and not (work / "cine_off").exists() and video_style(done, work) == "code":
        log("Estilo de este video: motion graphics (motor cine)")
        try:
            import cine
            out, total_c = cine.make_video(idea, work, OUT / f"short_{idea['id']}.mp4", CFG)
        except Exception as e:
            log(f"El motor cine falló ({str(e)[:300]}); sigue con la animación con código de antes")
            (work / "cine_off").write_text("1")
        else:
            return publish_ready(idea, done, slot, work, out, "cine", total_c)

    voice, timeline = make_voice(idea["narration"], work)
    total = duration(voice) + CFG.get("end_padding", 0.15)  # corta apenas termina de hablar
    subs = work / "subs.ass"
    make_subs(timeline, subs, idea.get("highlight", []), total)
    log(f"Voz lista: {total:.1f}s")

    scenes = idea["scenes"]
    per = total / len(scenes)
    # la animación se pide un poco más larga si la escena es larga (máx. 5 s): así la cámara lenta es mínima
    secs = min(5.0, max(float(CFG["clip_seconds"]), math.ceil(per / CFG.get("max_slowmo", 1.3) * 10) / 10))

    # Estilo del video: animación con código o IA (Hugging Face). Se alternan para comparar (code_every).
    style = video_style(done, work)
    if style == "code":
        log("Estilo de este video: animación con código")
        try:
            import codeanim
            visuals, cuts = codeanim.make_visuals(idea, timeline, total, work, CFG.get("gemini_models", []))
        except Exception as e:  # si falla el navegador o algo del dibujo, este video se hace con IA
            if CFG.get("solo_codigo"):  # con Hugging Face en pausa no se pasa a IA: se reintenta en la próxima corrida
                log(f"La animación con código falló ({str(e)[:200]}); reintento en la próxima corrida")
                return "wait"
            log(f"La animación con código falló ({str(e)[:200]}); este video va con IA")
            (work / "style.txt").write_text("ai")
            return "wait"
        return finish_video(idea, done, slot, work, visuals, voice, subs, total, timeline, cuts, "code",
                            codeanim.LAST_HITS)
    if CFG.get("solo_codigo"):
        log("Hugging Face está en pausa: este video no se hace con IA")
        return "wait"
    log("Estilo de este video: IA (Hugging Face)")

    # 1) Primero todas las imágenes (gastan poca cuota), sin repetidas.
    imgs, hashes = [], set()
    for k, sc in enumerate(scenes, 1):
        img = work / f"scene{k}.png"
        ok = False
        if img.exists() and img.stat().st_size > 10000:  # ya estaba de un intento anterior
            hashes.add(hashlib.md5(img.read_bytes()).hexdigest())
            imgs.append(img)
            log(f"Imagen {k} lista (guardada)")
            continue
        for attempt in range(3):
            try:
                extra = "" if attempt == 0 else f", variation {attempt}, different composition"
                with_tokens(make_image, f"{CFG['style']} {sc['image']}{extra}. Vertical composition, no text.", img)
                h = hashlib.md5(img.read_bytes()).hexdigest()
                if h in hashes:
                    log(f"Imagen {k} salió repetida; pido otra")
                    continue
                hashes.add(h); ok = True
                log(f"Imagen {k} lista")
                break
            except Exception as e:
                log(f"Imagen {k} falló ({e})")
                if is_quota(e):
                    break
                time.sleep(10)
        if not ok:
            img.unlink(missing_ok=True)
            log(f"Imagen {k} no salió (cupo): guardo lo hecho y reintento más tarde.")
            return "wait"
        imgs.append(img)

    # 2) Animar cada escena. Una escena cuenta solo si su animación se mueve todo el tiempo y Gemini la aprobó.
    visuals, quota_out = [], False
    for k, (sc, img) in enumerate(zip(scenes, imgs), 1):
        clip = work / f"scene{k}.mp4"
        if clip.exists() and clip.stat().st_size <= 10000:  # archivo roto de un intento cortado
            clip.unlink()
            (work / f"scene{k}.ok").unlink(missing_ok=True)
        done_clip = False
        motion = sc.get("motion") or CFG.get("default_motion")
        if clip.exists():  # animación guardada de un intento anterior
            if clip_ok(clip, k, sc["image"], motion, work):
                done_clip = True
                log(f"Clip {k} listo (guardado)")
        elif not quota_out:  # un clip guardado que espera revisión no se rehace
            for attempt in range(3):
                try:
                    with_tokens(make_clip, img, f"{motion}, {CFG['motion_style']}", secs, clip)
                except Exception as e:
                    if is_quota(e):
                        log("Se terminó la cuota gratis de Hugging Face en todas las cuentas: sigo en el próximo intento.")
                        quota_out = True
                        break
                    log(f"Clip {k} falló ({e}); reintento" if attempt < 2 else f"Clip {k} falló otra vez")
                    clip.unlink(missing_ok=True)
                    time.sleep(20)
                    continue
                if clip_ok(clip, k, sc["image"], motion, work):
                    done_clip = True
                    log(f"Clip {k} listo")
                    break
                if not img.exists() or clip.exists():  # imagen nueva la próxima vez, o clip guardado esperando revisión
                    break
        if done_clip:
            if CFG.get("punch_in", True):
                # dos tomas de la misma animación: normal y, a mitad de escena, un acercamiento (corte de ritmo)
                visuals += [(clip, True, per / 2, {"full": per}),
                            (clip, True, per / 2, {"full": per, "start": per / 2, "zoom": CFG.get("punch_zoom", 1.12)})]
            else:
                visuals.append((clip, True, per))
    ready = sum(1 for k in range(1, len(scenes) + 1)
                if (work / f"scene{k}.mp4").exists() and (work / f"scene{k}.ok").exists())
    if ready < len(scenes) or len(visuals) != len(scenes) * (2 if CFG.get("punch_in", True) else 1):
        log(f"{ready}/{len(scenes)} escenas animadas y aprobadas: guardo lo hecho y sigo en el próximo intento.")
        return "wait"

    cuts = [per * k for k in range(1, len(scenes))]  # whoosh solo cuando cambia de escena
    return finish_video(idea, done, slot, work, visuals, voice, subs, total, timeline, cuts, "ai")


def video_style(done, work):
    """"code" o "ai". Con code_every = 2 se alternan: uno con animación con código, uno con IA.
    Una idea que ya tiene imágenes de IA empezadas sigue con IA (no se tira lo hecho)."""
    every = CFG.get("code_every", 0)
    mark = work / "style.txt"
    if CFG.get("solo_codigo"):  # Hugging Face en pausa (pedido de Valentín): todos los videos con código
        mark.write_text("code")
        return "code"
    if mark.exists():
        return mark.read_text().strip()
    if not every or any(work.glob("scene*.png")):
        style = "ai"
    else:
        streak = 0  # videos seguidos sin animación con código
        for v in reversed(list(done.values())):
            if v.get("style") in ("code", "cine", "manual", "escena"):
                break
            streak += 1
        style = "code" if streak >= every - 1 else "ai"
    mark.write_text(style)
    return style


def finish_video(idea, done, slot, work, visuals, voice, subs, total, timeline, cuts, style, pops=None):
    """Armado + revisión final (nunca se sube un video con un tramo congelado) + subida."""
    out = OUT / f"short_{idea['id']}.mp4"
    if not pops:  # "pop" en el dato fuerte del final (con animación con código: en cada impacto)
        pops = [timeline[-1][1]] if len(timeline) > 2 else []
    sfx = make_sfx(work, total, cuts, pops) if CFG.get("sfx", True) else None
    mascot = mascot_png(work) if CFG.get("end_card", True) else None
    assemble(visuals, voice, subs, total, out, sfx, mascot)
    n = len(idea["scenes"]) if style == "ai" else len(visuals)
    motivos, bad = quality_check(out, total, n, style, work, idea)
    if motivos or bad:
        out.unlink(missing_ok=True)
        if style == "code":  # no debería pasar; por las dudas este video se rehace con IA
            (work / "style.txt").write_text("ai")
            despues = "este video se rehace con imágenes animadas por IA en los próximos intentos."
            log("❌ La animación con código no pasó el control: NO se sube; se rehace con IA.")
        else:
            for k in bad:  # esas animaciones se rehacen en el próximo intento
                (work / f"scene{k}.mp4").unlink(missing_ok=True)
                (work / f"scene{k}.ok").unlink(missing_ok=True)
            despues = (f"se rehacen las escenas {bad} en los próximos intentos." if bad
                       else "se vuelve a armar en el próximo intento.")
            log(f"❌ El video armado no pasó el control (escenas quietas: {bad or 'ninguna'}): NO se sube.")
        if motivos:
            reject(idea, motivos, style, work, despues)
        return "wait"
    log(f"Short listo y revisado: {out}")

    res = upload(out, idea, work, iso(slot) if slot else None)
    vid, publish_at = res or (None, None)
    tags = " ".join("#" + _norm(t) for t in idea.get("tags", []) if _norm(t))
    (OUT / "meta.json").write_text(json.dumps({
        "id": idea["id"], "file": out.name, "youtube_id": vid,
        "caption": f"{idea.get('yt_title') or idea['title']}\n\n{sentences(idea['narration'])[0]}\n\n"
                   f"Seguinos para un dato nuevo cada día 🤯\n\n{tags} #curiosidades #sabiasque #datoscuriosos"},
        ensure_ascii=False, indent=2), encoding="utf-8")
    if not res:  # sin YouTube: queda para descargar, no se marca como hecho
        return "wait"
    done[idea["id"]] = {"title": idea["title"], "youtube_id": vid, "date": slot_day(publish_at), "style": style}
    if publish_at:
        done[idea["id"]].update(publish_at=publish_at, comment_pending=True)
    (ROOT / "done.json").write_text(json.dumps(done, indent=2, ensure_ascii=False), encoding="utf-8")
    return "uploaded"


def publish_ready(idea, done, slot, work, out, style, total=None):
    """Publica un video que ya viene armado (motor cine o hecho a mano), con la misma revisión final."""
    total = total or duration(out)
    motivos, bad = quality_check(out, total, 6, style)
    if motivos or bad:
        out.unlink(missing_ok=True)
        if style == "manual":
            rej = ROOT / "manual" / "revisar"
            rej.mkdir(exist_ok=True)
            shutil.move(str(ROOT / "manual" / f"{idea['id']}.mp4"), str(rej / f"{idea['id']}.mp4"))
            despues = "el video queda en manual/revisar/ y se sigue con la próxima idea."
            log("❌ El video hecho a mano no pasó el control: NO se sube; queda en manual/revisar/.")
        elif style == "escena":
            (work / "escena_off").write_text("1")
            despues = "este video se rehace con el motor cine."
            log("❌ El video del motor escena no pasó el control: NO se sube; se rehace con el motor cine.")
        else:
            (work / "cine_off").write_text("1")
            despues = "este video se rehace con el estilo de antes (animación con código o IA)."
            log("❌ El video del motor cine no pasó el control: NO se sube; se rehace con el estilo de antes.")
        if motivos:
            reject(idea, motivos, style, work, despues)
        return "wait"
    log(f"Short listo y revisado: {out}")
    res = upload(out, idea, work, iso(slot) if slot else None)
    vid, publish_at = res or (None, None)
    tags = " ".join("#" + _norm(t) for t in idea.get("tags", []) if _norm(t))
    (OUT / "meta.json").write_text(json.dumps({
        "id": idea["id"], "file": out.name, "youtube_id": vid,
        "caption": f"{idea.get('yt_title') or idea['title']}\n\n{sentences(idea['narration'])[0]}\n\n"
                   f"Seguinos para un dato nuevo cada día 🤯\n\n{tags} #curiosidades #sabiasque #datoscuriosos"},
        ensure_ascii=False, indent=2), encoding="utf-8")
    if not res:
        return "wait"
    if not idea.get("largo"):  # 25/12: todos con miniatura; la carga miniaturas.yml cuando YouTube termina de procesar
        import miniatura
        miniatura.asegurar(str(idea["id"]), out)
    done[idea["id"]] = {"title": idea["title"], "youtube_id": vid, "date": slot_day(publish_at), "style": style}
    if publish_at:
        done[idea["id"]].update(publish_at=publish_at, comment_pending=True)
    (ROOT / "done.json").write_text(json.dumps(done, indent=2, ensure_ascii=False), encoding="utf-8")
    return "uploaded"


def main():
    ideas = json.loads((ROOT / "ideas.json").read_text(encoding="utf-8"))
    done_p = ROOT / "done.json"
    done = json.loads(done_p.read_text(encoding="utf-8")) if done_p.exists() else {}
    try:
        if pending_comments(done, ideas):
            done_p.write_text(json.dumps(done, indent=2, ensure_ascii=False), encoding="utf-8")
    except Exception as e:
        log(f"Comentarios pendientes: falló ({e})")
    # 25/12 (Valentín): hora exacta. Una idea con "publicar_ar": "2026-12-25 20:00" va primero y sale justo a esa hora,
    # sin importar los horarios fijos. Si la hora ya pasó (o faltan menos de 15 min), sigue la cola normal.
    for idea in ideas:
        if not idea.get("publicar_ar") or idea["id"] in done or not (ROOT / "manual" / f"{idea['id']}.mp4").exists():
            continue
        t = datetime.strptime(idea["publicar_ar"], "%Y-%m-%d %H:%M").replace(tzinfo=AR).astimezone(timezone.utc)
        if t - now_utc() < timedelta(minutes=15):
            continue
        log(f"Idea {idea['id']}: {idea['title']} → hora exacta {ar_text(iso(t))} AR")
        make_idea(idea, done, t, {idea["id"]})
    ahead = timedelta(hours=CFG.get("max_hours_ahead", 40))
    result = "wait"
    for n in range(CFG.get("max_videos_per_run", 3)):
        slot = next_slot(done)
        if slot and slot - now_utc() > ahead:
            log(f"Ya hay videos de sobra programados (el próximo horario libre es el {ar_text(iso(slot))} AR): por ahora no hace falta preparar más.")
            return
        log(f"Próximo horario libre: {ar_text(iso(slot)) + ' AR' if slot else 'publicar ya'}")
        if not CFG.get("solo_manual"):  # con solo_manual no se escriben ideas automáticas
            ideas = refill_ideas(ideas, done)
        result = make_one(ideas, done, slot)
        if result != "uploaded" or time.time() - T0 > CFG.get("more_videos_if_minutes_left", 30) * 60:
            break
    if result == "wait" and CFG.get("alert_slot_ar"):  # aviso por mail si el horario principal de hoy queda vacío
        slot = next_slot(done)
        if slot and slot.astimezone(AR).strftime("%H:%M") == CFG["alert_slot_ar"] and slot - now_utc() < timedelta(hours=3, minutes=10):
            give_up(f"Todavía no hay video para las {CFG['alert_slot_ar']} AR (falta cuota de Hugging Face): sigue en los próximos intentos.")
    if REJECT_FAILED:
        give_up(f"Videos rechazados por el control de calidad (no se pudo avisar por mail): {', '.join(REJECT_FAILED)}")


if __name__ == "__main__":
    main()
