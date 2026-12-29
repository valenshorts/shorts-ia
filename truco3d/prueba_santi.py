"""Prueba de 10 s del estilo nuevo (copiado más o menos de Santi Fiorino), render nativo 1920x1080.

Arma el patio con escena.py (sin trabajos) y renderiza dos tomas largas:
  A) presentación de GPT ("El Chamuyero") con la cámara acercándose lento.
  B) primera persona de Claude: sus 3 cartas grandes abajo, GPT enfrente tira y canta truco. Cámara casi quieta.
Uso (blender python / bpy):
  GUION=truco3d/guiones/prueba_santi.json python3 truco3d/prueba_santi.py salida/ [desde hasta] [muestras]
Cada cuadro sale como salida/f0000.png. fps 24.
"""
import os, sys, json, math, runpy, tempfile
import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
SAL = sys.argv[1]
DESDE = int(sys.argv[2]) if len(sys.argv) > 2 else 0
HASTA = int(sys.argv[3]) if len(sys.argv) > 3 else 288
MUESTRAS = int(sys.argv[4]) if len(sys.argv) > 4 else 24
SOLO = os.environ.get("SOLO")  # "12,130" -> solo esos cuadros (pruebas)
os.makedirs(SAL, exist_ok=True)

vacio = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
json.dump([], vacio); vacio.close()
sys.argv = ["escena.py", vacio.name, os.path.join(AQUI, "cartas"), "1920", "1080", str(MUESTRAS)]
E = runpy.run_path(os.path.join(AQUI, "escena.py"))
import bpy

FPS = 24
CORTE = 161                     # toma A: 0-160 (6,7 s, relator); toma B: 161-287 (5,3 s)
cam, cd, sc = E["cam"], E["cd"], E["sc"]
CARTA, CARAS, MANOS = E["CARTA"], E["CARAS"], E["MANOS"]
lugar_mano, lugar_jugada, poner, ease = E["lugar_mano"], E["lugar_jugada"], E["poner"], E["ease"]
sc.render.fps = FPS
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass

# cartas de GPT boca abajo frente a él; la primera es la que tira
for idx, n in enumerate(MANOS["gpt"]):
    pos, yaw = lugar_mano("gpt", idx)
    poner(CARTA[n][1], pos, yaw, boca_arriba=False)

# cartas de Claude: en la mano, pegadas a la cámara (primera persona)
MANO_C = []
for i, n in enumerate(MANOS["claude"]):
    o = CARTA[n][1]
    o.parent = cam
    MANO_C.append(o)

def cartas_en_mano(t, visibles):
    for i, o in enumerate(MANO_C):
        if not visibles:
            o.location = (0, 0, 50); continue
        a = (i - 1)
        resp = 0.0
        o.location = (0.2 + a * 0.12, -0.34 + abs(a) * 0.025 + resp, -0.95 - 0.006 * i)
        o.rotation_euler = (math.radians(-12), math.radians(a * -6), math.radians(-a * 11))

GPT_YAW0 = CARAS["gpt"]["grupo"].rotation_euler.z

def pose(k, boca=0, sonrisa=0, ceja=0, sorpresa=0, mirada=0, salto=0):
    c = CARAS[k]
    c["grupo"].location.z = c["z0"] + 0.25 * salto
    for o in c["gotas"]:
        o.hide_render = True
    for o in c["ojos"]:
        bx, by, bz = o["base"]
        o.location = (bx, by - 0.03 * mirada, bz)
    c["bocao"].hide_render = not sorpresa
    c["abierta"].hide_render = not (boca and not sorpresa)
    c["sonrisa"].hide_render = not (sonrisa and not boca and not sorpresa)
    c["cerrada"].hide_render = bool(boca or sorpresa or sonrisa)
    for o in c["cejas"]:
        o.rotation_euler = (0, 0, math.radians(-22 if o["ceja_x"] < 0 else 22) * (1 if ceja > 0 else 0))
        o.location.y = 0.2 + (0.045 if (ceja < 0 or sorpresa) else 0)

def mirar(loc, mira, lens, foco=None, fstop=2.8):
    cam.location = loc
    cam.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.dof.use_dof = foco is not None
    if foco is not None:
        cd.dof.focus_distance = foco
        cd.dof.aperture_fstop = fstop

TIRA = MANOS["gpt"][0]
T_TIRA = (CORTE + 12, CORTE + 28)     # GPT tira (es mano)
T_HABLA = [(CORTE + 29, CORTE + 60), (CORTE + 70, CORTE + 91)]   # "Doce de copa" y "¡Truco!"
T_CANTA = T_HABLA[1]

def cuadro(f):
    t = f / FPS
    if f < CORTE:
        # A) presentación: acercamiento lento a GPT
        u = ease(f / (CORTE - 1))
        ini, fin = Vector((-0.15, -2.45, 1.52)), Vector((0.3, -1.75, 1.45))
        loc = ini.lerp(fin, u)
        cara = Vector((1.32, 0.05, 1.3))
        mira = Vector((0.92 + 0.1 * u, 0.05, 1.22))       # GPT en el tercio derecho: a la izquierda va el apodo
        mirar(loc, mira, 38, foco=(cara - loc).length, fstop=2.2)
        CARAS["gpt"]["grupo"].rotation_euler.z = GPT_YAW0
        cartas_en_mano(t, False)
        parpadeo = 0
        pose("gpt", sonrisa=1, ceja=-1 if 95 < f < 130 else 0)
        pose("claude")
        o = CARTA[TIRA][1]; pos, yaw = lugar_mano("gpt", 0); poner(o, pos, yaw, boca_arriba=False)
        return
    # B) primera persona de Claude, cámara casi quieta (deriva mínima)
    loc = Vector((-1.12, 0.02, 1.36))
    mira = Vector((1.32, 0.03, 1.12))
    mirar(loc, mira, 30)
    CARAS["gpt"]["grupo"].rotation_euler.z = math.radians(-86)   # de frente a Claude
    cartas_en_mano(t, True)
    canta = T_CANTA[0] <= f < T_CANTA[1]
    habla = [a for a, b in T_HABLA if a <= f < b]
    boca = bool(habla) and ((f - habla[0]) // 3) % 3 != 2
    mir = 1 if f < T_TIRA[1] else 0
    pose("gpt", boca=boca, ceja=1 if canta else 0, sonrisa=0 if canta else 1, mirada=mir)
    pose("claude")
    o = CARTA[TIRA][1]
    if f < T_TIRA[0]:
        pos, yaw = lugar_mano("gpt", 0); poner(o, pos, yaw, boca_arriba=False)
        u = 0
    else:
        u = min(1, (f - T_TIRA[0]) / (T_TIRA[1] - T_TIRA[0]))
        ini, yaw_i = lugar_mano("gpt", 0)
        dest, yaw_d = lugar_jugada("gpt", 0)
        e = ease(u)
        o.location = ini.lerp(dest, e) + Vector((0, 0, 0.3 * math.sin(math.pi * u)))
        o.rotation_euler = (math.pi * (1 - e), 0, yaw_i + (yaw_d - yaw_i) * e + math.radians(200) * (1 - e))
    return ("B", round(u, 3), bool(canta), bool(boca), mir)   # cámara quieta: cuadros iguales se copian

import shutil
lista = [int(x) for x in SOLO.split(",")] if SOLO else range(DESDE, HASTA)
PASO_A = int(os.environ.get("PASO_A", "1"))   # 2 = en la toma A solo los pares (los impares se interpolan en el montaje)
if PASO_A > 1 and not SOLO:
    lista = [f for f in lista if f >= CORTE or f % PASO_A == 0 or f == CORTE - 1]
hechos = {}
for f in lista:
    out = os.path.join(SAL, f"f{f:04d}.png")
    clave = cuadro(f)
    if clave and clave in hechos:
        shutil.copy(hechos[clave], out); continue
    if clave:
        hechos[clave] = out
    if os.path.exists(out) and not SOLO:
        continue
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print("cuadro", f, flush=True)
