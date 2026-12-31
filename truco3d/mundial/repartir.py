"""Escribe truco3d/mundial/render.txt para un episodio entero, con el trabajo repartido parejo:
   EPISODIO=guion_ep2 python3 repartir.py CARPETA_DE_PLANES [mano,mano...]      las manos que se nombran NO van a GitHub (las hace Colab)
   Los planes salen de "armar.py CARPETA sonido x.wav". Los fondos se hacen una vez por mesa (la cámara y la mesa son las mismas en todas sus manos), no una vez por mano."""
import sys, os, json, math, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import clip, viajes, importlib
EP = os.environ['EPISODIO']; G = importlib.import_module(EP); R = sys.argv[1]; fuera = sys.argv[2].split(',') if len(sys.argv) > 2 else []
D = clip.guion(); C = [c for c in D if c not in fuera]; P = {c: json.load(open(f'{R}/{c}/plan.json')) for c in C}
SEG, CUADROS = 9, 110          # segundos de personajes y cuadros de fondo por trabajo: entre una y dos horas cada uno
M = collections.OrderedDict()
for c in C: M.setdefault(D[c]['p'], [c, set()])[1].update(P[c]['camaras'])
PL = 18; L = [f'CLIPS="{" ".join(C)}"', f'EPISODIO={EP}', 'PARTES=3', f'PLANOS={PL}'] + [f'PARTES_{c}={max(1, math.ceil(P[c]["total"] / SEG))}' for c in C]
L += ['FONDOS="' + ' '.join(f'{p}:{c}:{max(1, math.ceil(len(s) * 48 / CUADROS))}' for p, (c, s) in M.items()) + '"'] + [f'CAMARAS_{p}={",".join(sorted(s))}' for p, (_, s) in M.items()]
L += 'FPSV=60 FPSA=60 LAZO=48 FPS_LAZO=12 ANCHO_P=1408 MUESTRAS_P=12 ANCHO_A=1408 MUESTRAS_A=8 LIMPIEZA_A=BALANCED ANCHO_F=1280 MUESTRAS_F=14'.split()
t = PL + sum(int(x.split('=')[1]) for x in L if x.startswith('PARTES_')) + sum(int(x.split(':')[2]) for x in L if 'FONDOS=' in x for x in x.split('"')[1].split())
seg = sum(P[c]['total'] for c in C); f = sum(len(s) for _, s in M.values()) * 48; L.append(f'# {t} trabajos: {seg:.0f} s de personajes a 60, {f} cuadros de fondo'); assert t <= 250, t
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'render.txt') if not os.environ.get('SECO') else '/dev/stdout', 'w').write('\n'.join(L) + '\n')
