"""Botellas con marca en 3D (Valentín 16/12: "Fernet y Coca con la marca, un render 3D, como Santi").
Botellas torneadas (perfil girado) con etiquetas de textura (truco3d/marcas/*.png, las hace hacer_etiquetas.py).
La etiqueta tiene el frente en u=0,25 y u=0,75: queda mirando a +x y -x, las dos cámaras en primera persona."""
import math, os
import bpy, bmesh

MARCAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marcas")
OFFSET = -math.pi / 2          # u=0,25 -> ángulo 0 (+x)


def _obj(nombre, bm, m):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    for pl in me.polygons:
        pl.use_smooth = True
    return o


def torneado(nombre, perfil, m, loc, n=48):
    """perfil = [(radio, z), …] de abajo hacia arriba; se cierra abajo y arriba."""
    bm = bmesh.new()
    anillos = []
    for r, z in perfil:
        anillos.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z))
                        for i in range(n)])
    for a, b in zip(anillos, anillos[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(list(reversed(anillos[0])))
    bm.faces.new(anillos[-1])
    o = _obj(nombre, bm, m)
    o.location = loc
    return o


def banda(nombre, r, z0, z1, m, loc, n=64):
    """Cilindro abierto con UV de 0 a 1 en toda la vuelta (para etiquetas)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    ab = [bm.verts.new((r * math.cos(2 * math.pi * i / n + OFFSET), r * math.sin(2 * math.pi * i / n + OFFSET), z0))
          for i in range(n + 1)]
    ar = [bm.verts.new((v.co.x, v.co.y, z1)) for v in ab]
    for i in range(n):
        f = bm.faces.new((ab[i], ab[i + 1], ar[i + 1], ar[i]))
        for lp, (u, v) in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))):
            lp[uv].uv = (u, v)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    o = _obj(nombre, bm, m)
    o.location = loc
    return o


def mat_etiqueta(nombre, png, alfa=False):
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(MARCAS, png))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    if alfa:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.35
    return m


def fernet_branca(mat, loc):
    x, y, z = loc
    vidrio = mat("vidrio_fernet_branca", (0.015, 0.05, 0.02), 0.06)
    perfil = [(0.0, 0.0), (0.044, 0.0), (0.048, 0.008), (0.048, 0.235), (0.046, 0.255), (0.038, 0.28),
              (0.026, 0.3), (0.0175, 0.318), (0.016, 0.335), (0.016, 0.4), (0.0185, 0.405), (0.0185, 0.415),
              (0.0, 0.415)]
    torneado("fernet_branca", perfil, vidrio, loc)
    banda("fernet_etiqueta", 0.0487, 0.065, 0.18, mat_etiqueta("et_fernet", "fernet_etiqueta.png", True), loc)
    banda("fernet_cuello", 0.0168, 0.345, 0.375, mat_etiqueta("et_fernet_cuello", "fernet_cuello.png"), loc)
    tapa = mat("tapa_fernet_branca", (0.03, 0.03, 0.03), 0.3, metal=0.4)
    torneado("fernet_tapa", [(0, 0.405), (0.0195, 0.405), (0.0195, 0.44), (0.0, 0.44)], tapa, (x, y, z))


def coca_cola(mat, loc):
    x, y, z = loc
    cola = mat("coca_pet", (0.05, 0.012, 0.006), 0.04)
    perfil = [(0.0, 0.0), (0.05, 0.0), (0.056, 0.012), (0.056, 0.09), (0.053, 0.1), (0.056, 0.11),
              (0.056, 0.235), (0.053, 0.245), (0.056, 0.255), (0.055, 0.27), (0.045, 0.31), (0.03, 0.345),
              (0.019, 0.37), (0.017, 0.385), (0.0, 0.385)]
    torneado("coca_cola", perfil, cola, loc)
    banda("coca_etiqueta", 0.0566, 0.14, 0.215, mat_etiqueta("et_coca", "coca_etiqueta.png"), loc)
    tapa = mat("tapa_coca", (0.75, 0.02, 0.03), 0.35)
    torneado("coca_tapa", [(0, 0.383), (0.0205, 0.383), (0.0205, 0.41), (0.0, 0.41)], tapa, (x, y, z))
