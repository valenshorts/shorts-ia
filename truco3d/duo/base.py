"""Ayudas de Blender para los partidos mano a mano nuevos (25/12): materiales, formas y curvas."""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree


def ent(n, nombre):
    for s in n.inputs:
        if s.identifier == nombre or s.name == nombre:
            return s
    raise KeyError(nombre)


def mat(nombre, color, rug=0.5, metal=0.0, emis=None, sss=0.0, trans=0.0, capa=0.0, tela=0.0, bump=None, alfa=1.0):
    """bump = (escala, fuerza): poros o trama finita, para que nada quede de plástico liso."""
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    ent(b, "Base Color").default_value = (*color, 1)
    ent(b, "Roughness").default_value = rug
    ent(b, "Metallic").default_value = metal
    if sss:
        ent(b, "Subsurface Weight").default_value = sss
        ent(b, "Subsurface Radius").default_value = (1.0, 0.35, 0.2)
        ent(b, "Subsurface Scale").default_value = 0.02
    if trans:
        ent(b, "Transmission Weight").default_value = trans
    if capa:
        ent(b, "Coat Weight").default_value = capa
        ent(b, "Coat Roughness").default_value = 0.08
    if tela:
        ent(b, "Sheen Weight").default_value = tela
    if emis:
        ent(b, "Emission Color").default_value = (*emis[0], 1)
        ent(b, "Emission Strength").default_value = emis[1]
    if alfa < 1:
        ent(b, "Alpha").default_value = alfa
    if bump:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        no = nt.nodes.new("ShaderNodeTexNoise"); ent(no, "Scale").default_value = bump[0]; ent(no, "Detail").default_value = 4
        bu = nt.nodes.new("ShaderNodeBump"); ent(bu, "Strength").default_value = bump[1]; ent(bu, "Distance").default_value = 0.004
        nt.links.new(tc.outputs["Object"], ent(no, "Vector"))
        nt.links.new(no.outputs["Fac"], ent(bu, "Height"))
        nt.links.new(bu.outputs["Normal"], ent(b, "Normal"))
    return m


def rampa(nt, pares):
    r = nt.nodes.new("ShaderNodeValToRGB")
    cr = r.color_ramp
    while len(cr.elements) < len(pares):
        cr.elements.new(0.5)
    for e, (p, c) in zip(cr.elements, pares):
        e.position, e.color = p, (*c, 1)
    return r


def malla(nombre, verts, caras, m=None, suave=True, padre=None):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, c)) for c in caras])
    me.validate(); me.update()
    if suave:
        me.shade_smooth()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(m)
    if padre:
        o.parent = padre
    return o


def vacio(nombre, loc=(0, 0, 0), padre=None):
    o = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if padre:
        o.parent = padre
    return o


def esfera_np(nu=48, nv=32):
    vs, fs = [(0, 0, 1)], []
    for j in range(1, nv):
        t = math.pi * j / nv
        for i in range(nu):
            p = 2 * math.pi * i / nu
            vs.append((math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)))
    vs.append((0, 0, -1))
    for i in range(nu):
        fs.append((0, 1 + i, 1 + (i + 1) % nu))
        fs.append((len(vs) - 1, len(vs) - 1 - nu + (i + 1) % nu, len(vs) - 1 - nu + i))
    for j in range(nv - 2):
        for i in range(nu):
            a, b = 1 + j * nu + i, 1 + j * nu + (i + 1) % nu
            fs.append((a, a + nu, b + nu, b))
    return np.array(vs, float), fs


def esfera(nombre, r, loc, m, esc=(1, 1, 1), padre=None, nu=32, nv=20):
    v, f = esfera_np(nu, nv)
    o = malla(nombre, v * r * np.array(esc), f, m, padre=padre)
    o.location = loc
    return o


def torno(nombre, perfil, m, esc=(1, 1), n=64, padre=None, fn=None, tapas=True):
    """Superficie de revolución: perfil = [(radio, z)]. fn(x, y, z, ang, i) puede deformar cada punto."""
    vs, fs = [], []
    for i, (r, z) in enumerate(perfil):
        for k in range(n):
            a = 2 * math.pi * k / n
            p = (r * math.cos(a) * esc[0], r * math.sin(a) * esc[1], z)
            vs.append(fn(*p, a, i) if fn else p)
    for i in range(len(perfil) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            fs.append((a, b, b + n, a + n))
    if tapas:
        fs.append(tuple(range(n))[::-1]); fs.append(tuple((len(perfil) - 1) * n + k for k in range(n)))
    return malla(nombre, vs, fs, m, padre=padre)


def capsula(p, q, r1, r2=None, n=14):
    """(verts, caras) de una cápsula entre p y q (para fundir con remalla)."""
    r2 = r1 if r2 is None else r2
    p, q = Vector(p), Vector(q)
    d = q - p; L = d.length or 1e-6
    R = d.to_track_quat("Z", "Y").to_matrix()
    vs, fs, anillos = [], [], []
    for z, r in [(-r1 * math.cos(t), r1 * math.sin(t)) for t in np.linspace(0.15, math.pi / 2, 5)] + \
                [(L + r2 * math.sin(t), r2 * math.cos(t)) for t in np.linspace(0, math.pi / 2 - 0.15, 5)]:
        anillos.append(len(vs))
        for k in range(n):
            a = 2 * math.pi * k / n
            vs.append(p + R @ Vector((r * math.cos(a), r * math.sin(a), z)))
    for a0, b0 in zip(anillos, anillos[1:]):
        for k in range(n):
            fs.append((a0 + k, a0 + (k + 1) % n, b0 + (k + 1) % n, b0 + k))
    fs.append(tuple(range(n))[::-1]); fs.append(tuple(anillos[-1] + k for k in range(n)))
    return vs, fs


def elipsoide(c, r, rot=None, nu=24, nv=16):
    v, f = esfera_np(nu, nv)
    v = v * np.array(r)
    if rot:
        R = np.array(Euler([math.radians(a) for a in rot]).to_matrix())
        v = v @ R.T
    return [tuple(x) for x in v + np.array(c)], f


def fundir(nombre, piezas, m, voxel=0.006, suavizar=6, padre=None):
    """Une varias piezas cerradas en una sola piel lisa (remalla por vóxeles y suavizado)."""
    vs, fs = [], []
    for v, f in piezas:
        n0 = len(vs)
        vs += [tuple(x) for x in v]; fs += [tuple(i + n0 for i in c) for c in f]
    o = malla(nombre + "_crudo", vs, fs)
    r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; r.use_smooth_shade = True
    s = o.modifiers.new("s", "SMOOTH"); s.factor = 0.5; s.iterations = suavizar
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    me.shade_smooth()
    me.materials.clear(); me.materials.append(m)
    x = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(x)
    if padre:
        x.parent = padre
    return x


def curva(nombre, puntos, radios, m, padre=None, res=4, tipo="NURBS"):
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = res; cu.use_fill_caps = True; cu.resolution_u = 8
    s = cu.splines.new(tipo)
    s.points.add(len(puntos) - 1)
    for p, c, r in zip(s.points, puntos, radios):
        p.co = (*c, 1); p.radius = r
    if tipo == "NURBS":
        s.use_endpoint_u = True; s.order_u = 3
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m)
    if padre:
        o.parent = padre
    return o


def mover_curva(o, puntos, radios=None):
    s = o.data.splines[0]
    for i, c in enumerate(puntos):
        s.points[i].co = (*c, 1)
        if radios:
            s.points[i].radius = radios[i]
