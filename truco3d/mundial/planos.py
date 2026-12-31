"""Planos generales del salón con las ocho mesas (presentación y cierre).  python3 planos.py <carpeta> i/n | cuadro <nombre> <t> salida.png
Cada plano: nombre -> (segundos, cámara al empezar, cámara al terminar) con cámara = (posición, a dónde mira, lente)."""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, f"{AQUI}/../duo"]; os.environ.update(LUGAR="salon"); os.environ.pop("MUNDIAL", None)
PLANOS = {
    "entrada": (5.0, ((0, -7.7, 5.3), (0, 3.6, 0.9), 24), ((0, -5.4, 2.5), (0, 3.2, 1.25), 27)),
    "grupo_A": (2.2, ((-4.95, -2.35, 1.95), (-4.30, 3.0, 1.0), 33), ((-4.60, -2.30, 1.90), (-4.30, 3.0, 1.0), 34)),
    "grupo_B": (2.2, ((0.35, 0.85, 1.95), (-0.95, 5.2, 1.02), 27), ((0.05, 0.85, 1.90), (-0.95, 5.2, 1.02), 28)),
    "grupo_C": (2.2, ((1.30, -3.6, 1.90), (0.80, 1.9, 1.02), 33), ((0.95, -3.6, 1.85), (0.80, 1.9, 1.02), 34)),
    "grupo_D": (2.2, ((4.95, -2.35, 1.95), (4.30, 3.0, 1.0), 33), ((4.60, -2.30, 1.90), (4.30, 3.0, 1.0), 34)),
}
FPS = 30
for _k, _d in (x.split(":") for x in os.environ.get("DURAN", "").split()): PLANOS[_k] = (float(_d),) + PLANOS[_k][1:]          # con el relato grabado, cada plano dura lo que tarda en decirlo
ABRE = {"grupo_A": dict(claude=72, gpt=22), "grupo_B": dict(claude=22, gpt=72), "grupo_C": dict(claude=24, gpt=66), "grupo_D": dict(claude=22, gpt=72)}          # para dónde abren la cara: que ninguno quede de canto


def camara(n, t):
    import bpy
    from mathutils import Vector
    from animar import suave
    d, a, b = PLANOS[n]; u = t / d if n != "entrada" else suave(min(1, t / d * 0.93 + 0.02)); p, q = Vector(a[0]).lerp(Vector(b[0]), u), Vector(a[1]).lerp(Vector(b[1]), u); c = bpy.data.objects.get("plano")
    if not c: c = bpy.data.objects.new("plano", bpy.data.cameras.new("plano")); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c
    c.location = p; c.rotation_euler = (q - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = a[2] + (b[2] - a[2]) * u


def armar():
    import bpy, salon, personajes          # noqa: el orden importa
    bpy.ops.wm.read_factory_settings(use_empty=True); salon.salon(); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; W = int(os.environ.get("ANCHO", 1280)); r.resolution_x, r.resolution_y = W, W * 9 // 16
    c = sc.cycles; c.samples = int(os.environ.get("MUESTRAS", 14)); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.seed = 7; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.38; r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94; return salon


def main():
    if sys.argv[1] == "cuadro":
        import bpy
        S = armar()
        for n, t, s in zip(*[iter(sys.argv[2:])] * 3): S.posar_gente(float(t) % 4, ABRE.get(n, 40)); camara(n, float(t)); bpy.context.scene.render.filepath = s; bpy.ops.render.render(write_still=True)
        return
    sal = sys.argv[1]; i, n = map(int, sys.argv[2].split("/")); os.makedirs(sal, exist_ok=True); L = [(k, f) for k, v in PLANOS.items() for f in range(round(v[0] * FPS))]; L = L[i * len(L) // n:(i + 1) * len(L) // n]
    if not L: return
    import bpy
    S = armar(); t0 = time.time()
    for k, f in L: t = f / FPS; S.posar_gente(t % 4, ABRE.get(k, 40)); camara(k, t); bpy.context.scene.render.filepath = f"{sal}/{k}_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
    print(len(L), "cuadros en", round(time.time() - t0))


if __name__ == "__main__": main()
