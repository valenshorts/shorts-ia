"""Piezas 3D de las miniaturas (fondo transparente).
  python3 mini3d.py copa <salida.png>                 la copa sobre una mesa de madera, con su propia luz
  python3 mini3d.py cara <id> <giro> <gesto> <salida.png>   un personaje mirando para el lado de la copa, con luz dorada de ese lado"""
import math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, f"{AQUI}/../duo"]; os.environ.update(LUGAR="salon"); os.environ.pop("MUNDIAL", None)
from base import *; import mesa, salon, personajes, gorros
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; F = w.node_tree.nodes["Background"].inputs
def luz(loc, a, e, t, c, forma=None):
    l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = t; l.color = c
    if forma: l.shape = "RECTANGLE"; l.size_y = forma
    o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.visible_glossy = sys.argv[1] == "copa"; o.location = loc; o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def cam(loc, a, lente): c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); c.location = loc; c.rotation_euler = (Vector(a) - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lente; sc.camera = c
r = sc.render; r.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("MUESTRAS", 32)); sc.cycles.use_denoising = True; r.film_transparent = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; r.image_settings.color_mode = "RGBA"
if sys.argv[1] == "copa":
    import lugares; F[0].default_value = (0.10, 0.13, 0.24, 1); F[1].default_value = 0.8; sal = sys.argv[2]; T = 0.78; t = lugares.madera("tabla", (0.105, 0.048, 0.020), (0.235, 0.115, 0.048), (0.37, 0.205, 0.092), (0.55, 7, 5), 0.66, 0.25, 9)
    for i in range(6): mesa.caja(f"t{i}", (6.0, 0.232, 0.06), (0, -0.60 + i * 0.24, T - 0.03), t, 0.008)
    salon.copa(0, 0); g = bpy.data.objects["copa"]; g.scale = (1.06,) * 3; g.location = (float(os.environ.get("X", 0)), 0.0, T - 1.14 * 1.06)
    for x in g.children: x.hide_render = x.name.startswith("pedestal")
    X = float(os.environ.get("X", 0))
    luz((X, -0.6, 4.2), (X, 0, 1.2), 170, 0.35, (1, .90, .66)); luz((X - 2.3, -1.5, 1.7), (X, 0, 1.3), 130, 0.35, (1, .95, .85), 2.4); luz((X + 2.3, -1.2, 1.7), (X, 0, 1.3), 100, 0.35, (1, .88, .62), 2.4); luz((X - 1.5, 1.8, 2.2), (X, 0, 1.3), 60, 0.6, (.45, .65, 1)); luz((X + 1.5, 1.8, 2.2), (X, 0, 1.3), 60, 0.6, (.45, .65, 1)); luz((X, -3.4, 1.5), (X, 0, 1.3), 60, 1.8, (1, .93, .78))
    r.resolution_x, r.resolution_y = 1920, 1080; cam((0, -3.7, 1.66), (0, 0, 1.17), 50); r.filepath = sal
else:
    k, giro, gesto, sal = sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]; F[0].default_value = (0.35, 0.45, 0.75, 1); F[1].default_value = 0.22
    personajes.EXTRA.update({q: getattr(gorros, q) for q in gorros.FICHAS if hasattr(gorros, q)}); from equipos import IAS; c, a, t, g = gorros.FICHAS[k]; personajes.FICHAS[k] = dict(color=c, aro=a, nombre=IAS[k]["nombre"], tam=t, gorro=g); P = personajes.Personaje(k, (0, 0, 0), 0)
    G = dict(serio=dict(frunce=.9, boca=(0, 1, 0, 0), ceja=-.1), pillo=dict(frunce=.8, boca=(0, 1, .4, 0), ceja=0), asombro=dict(sorpresa=1, boca=(0, 1, 0, 0), ceja=.6), risa=dict(frunce=.4, boca=(0, 1, .7, 0), ceja=.2))[gesto]
    P.posar(dict(G, yaw=giro, mira=(giro * 1.6, 0), izq=((0.215, -0.335, 0.822), "mesa", (-0.1, 0, -0.1)), der=((-0.215, -0.335, 0.822), "mesa", (-0.1, 0, 0.1)), incl=2)); s = 1 if giro >= 0 else -1
    luz((s * 1.9, -1.5, 1.7), (0, 0, 1.25), 26, 0.9, (1, .86, .6)); luz((-s * 1.8, -2.2, 2.2), (0, 0, 1.2), 20, 1.4, (.75, .85, 1)); luz((-s * 1.3, 1.6, 2.2), (0, 0, 1.3), 60, 0.7, (.4, .62, 1)); luz((0, -3, 1.5), (0, 0, 1.2), 14, 1.5, (1, 1, 1))
    r.resolution_x = r.resolution_y = 900; cam((0, -3.2, 1.33), (0, 0, 1.235), 82); r.filepath = sal
bpy.ops.render.render(write_still=True)
