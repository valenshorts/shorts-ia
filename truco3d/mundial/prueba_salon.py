"""Una imagen del salón: python3 prueba_salon.py <cámara|x,y,z,mx,my,mz,lente> salida.png [t]   (MUNDIAL, IZQUIERDA y RIVAL dicen quién juega adelante)"""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, f"{AQUI}/../duo"]; os.environ["LUGAR"] = "salon"
import bpy, escena1v1 as E, mesa, salon
from animar import Actor
from mathutils import Vector
cam, sal = sys.argv[1:3]; t = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
pl = type("Plan", (), dict(MANO={"claude": ["3e", "7o", "12c"], "gpt": ["1e", "2b", "5o"]}, EN_MESA=[], TIRADAS=[], GOLPES=[], TOMAS=[(0, cam if cam in mesa.CAMS else "general", "dorada")], ACTORES={k: Actor(k, 3 + i, 9) for i, k in enumerate(("claude", "gpt"))}))
t0 = time.time(); S = E.Escena(pl, "dorada", True); S.poner(t); salon.posar_gente(t)
for o in S.nuestros: o.visible_camera = True
if cam in mesa.CAMS: mesa.camara(cam)
else:
    v = [float(x) for x in cam.split(",")]; c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); bpy.context.scene.collection.objects.link(c); c.location = v[:3]; c.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat("-Z", "Y").to_euler(); c.data.lens = v[6]; bpy.context.scene.camera = c
print("armado", round(time.time() - t0, 1)); t0 = time.time(); S.render(sal); print("render", round(time.time() - t0, 1))
