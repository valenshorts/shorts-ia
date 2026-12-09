#!/usr/bin/env python3
"""Recopilado largo para YouTube (Valentín, 09/12): "Los 10 bichos más hijos de puta", armado con los videos ya hechos.

Cuenta regresiva del #10 al #1: placa animada (número + bicho) → el video entero de ese bicho (sin el saludo del
final si era un pedido) → la próxima placa. Intro y cierre con placa propia. CERO ElevenLabs: no hay voz nueva.
Sale vertical 1080x1920 (YouTube lo toma como video largo porque pasa los 3 minutos) y suma horas de reproducción.

Uso:
  python3 recopilado.py salida.mp4 carpeta10 carpeta9 … carpeta1      (de la #10 a la #1)
  python3 recopilado.py salida.mp4                                   (usa TOP de abajo)
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, REPO)
import corto  # noqa: E402

# del #10 al #1, según TikTok Studio (stats/tiktok_top.md) + el ornitorrinco, el mejor de YouTube
TOP = [('hipopotamo', 'EL HIPOPÓTAMO'), ('caracol', 'EL CARACOL'), ('capibara', 'EL CARPINCHO'),
       ('ornitorrinco', 'EL ORNITORRINCO'), ('ajolote', 'EL AJOLOTE'), ('jirafa', 'LA JIRAFA'),
       ('perezoso', 'EL PEREZOSO'), ('calamar', 'EL CALAMAR'), ('panda', 'EL PANDA'), ('cucaracha', 'LA CUCARACHA')]
W, H, FPS = 1080, 1920, 30
YEL, NAVY = (255, 210, 46), (10, 16, 48)
ENC = ['-c:v', 'libx264', '-preset', os.environ.get('RECOP_PRESET', 'medium'), '-crf', '16', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2']


def fuente(size):
    for p in ('demo/plugin/hipopotamo/assets/Montserrat.ttf', 'boludatos3d/fuentes/Inter.ttf', 'fonts/Inter-Black.otf'):
        q = os.path.join(REPO, p)
        if os.path.exists(q):
            f = ImageFont.truetype(q, size)
            try:
                f.set_variation_by_axes([900])
            except Exception:
                pass
            return f
    return ImageFont.load_default()


def texto_centrado(d, y, s, size, color, stroke=10, maxw=W - 160):
    f = fuente(size)
    while d.textlength(s, font=f) > maxw and size > 30:
        size -= 4; f = fuente(size)
    d.text((W / 2, y), s, font=f, fill=color, anchor='mm', stroke_width=stroke, stroke_fill=NAVY)


def placa(lineas, ruta):
    """lineas: [(texto, tamaño, color)] centradas en la pantalla."""
    im = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for i in range(0, H, 6):  # degradé
        k = i / H
        d.line([(0, i), (W, i)], fill=(int(10 + 30 * k), int(16 + 10 * k), int(48 + 60 * k)))
    for r in range(900, 0, -60):  # rayos suaves
        d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=(40, 50, 110), width=3)
    alto = sum(s for _, s, _ in lineas) + 40 * (len(lineas) - 1)
    y = H / 2 - alto / 2
    for txt, size, col in lineas:
        texto_centrado(d, y + size / 2, txt, size, col)
        y += size + 40
    d.text((W / 2, 124), 'BOLUDATOS', font=fuente(28), fill=(200, 205, 230), anchor='mm')
    im.save(ruta)


def placa_mp4(png, seg, ruta, musica=None):
    """Placa con zoom lento (nunca queda quieta) + whoosh al entrar (+ música si se pasa)."""
    n = int(seg * FPS)
    vf = (f"scale={W * 2}:{H * 2},zoompan=z='1+0.10*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={n}:s={W}x{H}:fps={FPS},rotate='0.012*sin(2*PI*t)':fillcolor=0x0a1030")
    wh = (f"anoisesrc=d={seg}:c=pink:a=0.5,highpass=f=300,lowpass=f=5000,"
          f"afade=t=in:st=0:d=0.05,afade=t=out:st=0.05:d=0.5,volume=0.5")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', png, '-f', 'lavfi', '-i', wh]
    if musica:
        cmd += ['-i', musica, '-filter_complex', f'[2:a]atrim=0:{seg},volume=0.35[m];[1:a][m]amix=inputs=2:duration=first[a]',
                '-map', '0:v', '-map', '[a]']
    else:
        cmd += ['-map', '0:v', '-map', '1:a']
    subprocess.run(cmd + ['-vf', vf, '-t', str(seg)] + ENC + [ruta], check=True)


def clip(carpeta, ruta, tmp):
    """El video del bicho, sin el saludo final si lo tiene (usa la misma lógica que corto.py)."""
    D = os.path.join(REPO, 'demo', 'plugin', carpeta)
    video = os.path.join(D, 'video.mp4')
    try:
        pj = corto.leer(os.path.join(D, 'plugin.json'))
        base = os.path.join(REPO, 'demo', 'manual', pj['base'])
        tl, sb = corto.leer(os.path.join(base, 'timeline.json')), corto.leer(os.path.join(base, 'storyboard.json'))
        textos = {s['key']: s['text'] for s in sb.get('scenes', [])}
        textos = [textos.get(e['key'], '') for e in tl['scenes']]
        quedan = corto.elegir(tl['scenes'], textos, 9999)
        if len(quedan) < len(tl['scenes']):
            sin = os.path.join(tmp, f'{carpeta}_sin_saludo.mp4')
            corto.cortar(video, tl['scenes'], quedan, sin)
            video = sin
    except Exception as e:
        print(f'  {carpeta}: sin timeline ({e}), va entero')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'scale={W}:{H},fps={FPS}'] + ENC + [ruta], check=True)


def armar(salida, top):
    tmp = tempfile.mkdtemp(prefix='recop_')
    musica = os.path.join(REPO, 'music', 'music', 'curiosidad.mp3')
    partes = []
    placa([('LOS 10 BICHOS', 120, (255, 255, 255)), ('MÁS HIJOS DE P*TA', 104, YEL), ('DEL PLANETA', 90, (255, 255, 255))],
          f'{tmp}/intro.png')
    placa_mp4(f'{tmp}/intro.png', 3.5, f'{tmp}/00_intro.mp4', musica if os.path.exists(musica) else None)
    partes.append(f'{tmp}/00_intro.mp4')
    for i, (carpeta, nombre) in enumerate(top):
        n = len(top) - i
        print(f'#{n} {nombre} ({carpeta})', flush=True)
        placa([(f'#{n}', 300, YEL), (nombre, 110, (255, 255, 255))], f'{tmp}/p{n}.png')
        placa_mp4(f'{tmp}/p{n}.png', 1.8, f'{tmp}/{i + 1:02d}a.mp4')
        clip(carpeta, f'{tmp}/{i + 1:02d}b.mp4', tmp)
        partes += [f'{tmp}/{i + 1:02d}a.mp4', f'{tmp}/{i + 1:02d}b.mp4']
    placa([('¿CUÁL FALTÓ?', 120, YEL), ('COMENTALO, F*RRO', 90, (255, 255, 255)), ('Y SEGUÍ A BOLUDATOS', 70, (255, 255, 255))],
          f'{tmp}/fin.png')
    placa_mp4(f'{tmp}/fin.png', 3.5, f'{tmp}/99_fin.mp4', musica if os.path.exists(musica) else None)
    partes.append(f'{tmp}/99_fin.mp4')
    lista = f'{tmp}/lista.txt'
    open(lista, 'w').write(''.join(f"file '{p}'\n" for p in partes))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy',
                    '-movflags', '+faststart', salida], check=True)
    print(f'OK recopilado: {corto.duracion(salida):.0f} s → {salida}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    args = sys.argv[2:]
    top = [(c, dict(TOP).get(c, c.replace('_', ' ').upper())) for c in args] if args else TOP
    armar(sys.argv[1], top)
