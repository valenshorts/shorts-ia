"""El salón con las mesas jugando, para el fondo de la miniatura.  ANCHO=1920 MUESTRAS=32 python3 mini_salon.py salida.jpg"""
import os, sys
SAL = sys.argv[1]; sys.argv = ["planos.py", "nada"]
import planos, bpy
os.environ["MUNDIAL"] = "f1_A1"          # sin la mesa de Claude: él está adelante
c = tuple(float(v) for v in os.environ.get("CAM", "0,-2.2,2.75,0,5.0,0.80,21.5").split(",")); planos.PLANOS["mini"] = (1.0, (c[:3], c[3:6], c[6]), (c[:3], c[3:6], c[6]))
import salon
if os.environ.get("SILUETA"):          # las mesas, las sillas y los jugadores, en negro liso
    vieja = salon.mesa_llena
    def nueva(*a):
        antes = set(bpy.data.objects); vieja(*a); n = bpy.data.materials.get("negro") or bpy.data.materials.new("negro"); n.use_nodes = True; b = n.node_tree.nodes["Principled BSDF"].inputs; b["Base Color"].default_value = (0, 0, 0, 1); b["Roughness"].default_value = 1; b["Specular IOR Level"].default_value = 0
        for o in set(bpy.data.objects) - antes:
            if getattr(o.data, "materials", None) is not None:
                o.data.materials.clear(); o.data.materials.append(n)
                if hasattr(o.data, "polygons"): o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    salon.mesa_llena = nueva
S = planos.armar(); S.posar_gente(1.3, 40); planos.camara("mini", 0); bpy.data.objects["copa"].location.z = -9
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith(("pantalla", "marco_p", "ban")): o.hide_render = True          # sin texto atrás
bpy.context.scene.render.filepath = SAL; bpy.ops.render.render(write_still=True)
