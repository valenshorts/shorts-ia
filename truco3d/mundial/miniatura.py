"""Miniatura del episodio: la copa y los 16 en el salón, sin texto (como las otras del canal).
  python3 miniatura.py copa <carpeta> | armar <carpeta con lamina.py render> salida.jpg"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(AQUI); sys.path[:0] = [AQUI, f"{K}/duo"]
if sys.argv[1] == "copa":
    os.environ.update(LUGAR="salon"); os.environ.pop("MUNDIAL", None); import bpy, salon; from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); salon.copa(0, 0); sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.52, 0.80, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    for loc, e, t, c in (((-2.2, -2.6, 3.4), 150, 0.9, (1, .95, .85)), ((2.6, -1.6, 2.2), 110, 0.5, (1, .9, .7)), ((0, 2.0, 3.0), 160, 1.0, (.5, .7, 1)), ((0, -3, .8), 40, 2.0, (1, 1, 1))): l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = t; l.color = c; o = bpy.data.objects.new("l", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 1.7)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location = (0, -4.2, 1.55); cam.rotation_euler = (Vector((0, 0, 1.66)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 112; sc.camera = cam
    r = sc.render; r.engine = "CYCLES"; r.resolution_x = r.resolution_y = 1100; sc.cycles.samples = 64; sc.cycles.use_denoising = True; r.film_transparent = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.5; r.image_settings.color_mode = "RGBA"; r.filepath = f"{sys.argv[2]}/copa.png"; bpy.ops.render.render(write_still=True)
else:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    S, W, H = sys.argv[2], 1920, 1080; f = Image.open(f"{S}/fondo.jpg").convert("RGB").resize((W, H), Image.LANCZOS); f = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(7))).enhance(0.62).convert("RGBA")
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((420, 40, 1500, 1000), fill=150); g = g.filter(ImageFilter.GaussianBlur(150)); f.paste((255, 196, 84, 255), (0, 0), g.point(lambda v: int(v * 0.62)))
    def pon(n, x, y, t, lz=1.0):
        a = Image.open(f"{S}/{n}.png").convert("RGBA").resize((t, t), Image.LANCZOS); al = a.split()[3]
        if lz != 1: a = ImageEnhance.Brightness(a).enhance(lz); a.putalpha(al)
        s = Image.new("RGBA", (W, H), (6, 10, 22, 0)); m = Image.new("L", (W, H), 0); m.paste(al, (int(x - t / 2), int(y))); s.putalpha(m.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.65))); f.alpha_composite(s); c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c.paste(a, (int(x - t / 2), int(y))); f.alpha_composite(c)
    atras = ["falcon", "alexa", "luzia", "siri", "kimi", "latam", "perplexity", "copilot"]; medio = ["deepseek", "meta", "mistral", "qwen"]; frente = ["claude", "grok", "gemini", "gpt"]
    for n, x in zip(atras, (110, 300, 490, 670, 1250, 1430, 1620, 1810)): pon(n, x, 130, 370, 0.82)
    for n, x in zip(medio, (118, 556, 1364, 1802)): pon(n, x, 370, 560, 0.93)
    pon("copa", 960, 150, 880)
    for n, x in zip(frente, (330, 690, 1230, 1590)): pon(n, x, 500 if x in (330, 1590) else 610, 700 if x in (330, 1590) else 560)
    f.convert("RGB").save(sys.argv[3], quality=93); f.convert("RGB").resize((320, 180), Image.LANCZOS).save(sys.argv[3] + ".chica.jpg")
