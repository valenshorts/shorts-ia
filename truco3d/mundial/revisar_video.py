"""Revisión del video ya armado, sin mirar los planes: qué dice el archivo de verdad.
   python3 revisar_video.py video.mp4 carpeta [guion_ep2]    deja planchas de cuadros y sale con error si algo no cierra
Mira: 60 cuadros por segundo y que sean distintos (no repetidos), congelados, negros, cuadros sueltos que saltan, volumen y picos."""
import sys, os, json, subprocess as sp, numpy as np
V, S = sys.argv[1:3]; os.makedirs(S, exist_ok=True); mal = []
j = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', V], capture_output=True, text=True).stdout)
v = next(s for s in j['streams'] if s['codec_type'] == 'video'); a = next(s for s in j['streams'] if s['codec_type'] == 'audio')
n, d = map(int, v['avg_frame_rate'].split('/')); fps = n / d; dur = float(j['format']['duration'])
print(f"ARCHIVO  {v['width']}x{v['height']}, {fps:.2f} cuadros por segundo, {dur:.2f} s, {v.get('nb_frames')} cuadros")
if abs(fps - 60) > 0.01: mal.append('no está a 60')
if abs(float(v['duration']) - float(a['duration'])) > 0.12: mal.append(f"imagen {v['duration']} s y sonido {a['duration']} s")
W, H = 320, 180; p = sp.Popen(['ffmpeg', '-v', 'error', '-i', V, '-vf', f'scale={W}:{H}:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
ant = ant2 = None; dif, dif2, luz = [], [], []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    f = np.frombuffer(b, np.uint8).astype(np.int16).reshape(H, W); luz.append(f.mean())
    if ant is not None: dif.append(np.abs(f - ant).mean())
    if ant2 is not None: dif2.append(np.abs(f - ant2).mean())
    ant2, ant = ant, f
dif, dif2, luz = map(np.array, (dif, dif2, luz)); rep = dif < 0.004
mov = np.maximum(dif[:-2], dif[2:]) > 0.25; med = dif[1:-1][mov] / np.maximum(1e-6, (dif[:-2] + dif[2:])[mov] / 2); casi = float((med < 0.3).mean()) if mov.any() else 0     # un 30 pasado a 60 repite uno de cada dos, aunque la compresión los haga apenas distintos
print(f'REPETIDOS  en lo que se mueve, {100 * casi:.1f}% casi no cambia respecto del vecino')
if casi > 0.15: mal.append('cuadros duplicados: es un 30 estirado, no 60 de verdad')
print(f'CUADROS  {len(luz)}: {100 * (1 - rep.mean()):.1f}% distintos del anterior')
c = 0; peor = (0, 0)
for i, r in enumerate(rep):
    c = c + 1 if r else 0; peor = max(peor, (c, i))
print(f'CONGELADO  lo más largo: {peor[0] / fps:.2f} s, en el segundo {(peor[1] - peor[0]) / fps:.2f}')
if 1 - rep.mean() < 0.9: mal.append('hay cuadros repetidos: no son 60 de verdad')
if peor[0] / fps > 0.5: mal.append('imagen congelada')
neg = np.flatnonzero(luz[:-30] < 6)          # el último medio segundo puede fundir a negro
if len(neg): mal.append(f'cuadros negros, el primero a los {neg[0] / fps:.2f} s')
salta = [i + 1 for i in range(1, len(dif) - 1) if dif[i] > 6 and dif[i + 1] > 6 and dif2[i] < min(dif[i], dif[i + 1]) * 0.4]     # va y vuelve en un cuadro
if salta: mal.append(f'cuadros sueltos a los {[round(i / fps, 2) for i in salta[:8]]}')
cortes = [round((i + 1) / fps, 2) for i in np.flatnonzero(dif > 14)]; print('CORTES  ', len(cortes), cortes[:80])
e = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', V, '-map', '0:a', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary:')[-1]
I = float(e.split('I:')[1].split()[0]); P = float(e.split('Peak:')[1].split()[0]); print(f'SONIDO   {I} LUFS, pico {P} dBTP')
if not -17.5 < I < -12.5: mal.append(f'volumen {I}')
if P > -0.3: mal.append(f'pico {P}')
paso = max(1.0, dur / 180); sp.run(['ffmpeg', '-y', '-v', 'error', '-i', V, '-vf', f"fps=1/{paso},scale=640:-2,drawtext=text='%{{pts\\:hms}}':x=8:y=8:fontsize=22:fontcolor=white:box=1:boxcolor=black@0.6,tile=3x4", '-q:v', '3', f'{S}/plancha_%02d.jpg'])
print('REVISIÓN DEL VIDEO:', 'pasa' if not mal else 'NO PASA: ' + '; '.join(mal)); sys.exit(bool(mal))
