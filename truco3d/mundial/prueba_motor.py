"""Prueba de una sede en el motor de los partidos, con sus dos capas pegadas como en el episodio:
  SEDE=club MUNDIAL=f2_D1 IZQUIERDA=gemini RIVAL=qwen ANCHO=960 python3 prueba_motor.py alta,claude,hombro_gpt salida_%s.jpg [t]"""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, f"{AQUI}/../duo"]; os.environ["LUGAR"] = "salon"
import escena1v1 as E, mesa, salon
from animar import Actor
from PIL import Image
cams, sal = sys.argv[1].split(","), sys.argv[2]; t = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
pl = type("Plan", (), dict(MANO={"claude": ["3e", "7o"], "gpt": ["1e", "2b"]}, EN_MESA=[("claude", 0, "12c"), ("gpt", 0, "5o")], TIRADAS=[], GOLPES=[], TOMAS=[(0, "general", "dorada")], ACTORES={k: Actor(k, 3 + i, 9) for i, k in enumerate(("claude", "gpt"))}))
for capa in (True, False):
    t0 = time.time(); S = E.Escena(pl, "dorada", capa)
    if capa: salon.posar_gente(t)
    print("fondo" if capa else "jugadores", "armado", round(time.time() - t0, 1), flush=True)
    for c in cams: pl.TOMAS = [(0, c, "dorada")]; S.poner(t); mesa.camara(c); t0 = time.time(); S.render(f"/tmp/pm_{c}_{int(capa)}.png"); print("  ", c, "render", round(time.time() - t0, 1), flush=True)
for c in cams: f = Image.open(f"/tmp/pm_{c}_1.png").convert("RGB"); a = Image.open(f"/tmp/pm_{c}_0.png").convert("RGBA"); f.paste(a, (0, 0), a); f.save(sal % c, quality=93)
