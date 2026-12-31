"""Lámina con los 16 personajes.  python3 lamina.py render <carpeta> [ids]   |   python3 lamina.py armar <carpeta> salida.png"""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(AQUI); sys.path[:0] = [AQUI, f"{K}/duo"]
from equipos import IAS
modo, sal = sys.argv[1:3]
if modo == "render":
    from base import *
    import personajes, gorros
    personajes.EXTRA.update({k: getattr(gorros, k) for k in gorros.FICHAS if hasattr(gorros, k)})
    os.makedirs(sal, exist_ok=True)
    for i, k in enumerate(sys.argv[3].split(",") if len(sys.argv) > 3 else IAS):
        bpy.ops.wm.read_factory_settings(use_empty=True); c, a, t, g = gorros.FICHAS[k]; personajes.FICHAS[k] = dict(color=c, aro=a, nombre=IAS[k]["nombre"], tam=t, gorro=g)
        P = personajes.Personaje(k, (0, 0, 0), 0); CP = dict(claude=(.9, 0), gpt=(.8, .4), gemini=(.7, .4), grok=(.8, .4), mistral=(1, 0), meta=(.5, .7), qwen=(.8, 0), deepseek=(0, 0), falcon=(1, 0), alexa=(.6, 0), luzia=(.3, .4), siri=(0, 0), kimi=(.7, .4), latam=(.8, .7), perplexity=(.8, 0), copilot=(.9, .4))
        fr, so = CP[k] if os.environ.get("CARA") == "pelea" else (0, .3)          # pelea: ceños y sonrisas de costado, para la miniatura
        P.posar(dict(frunce=fr, sorpresa=float(os.environ.get("CARA") == "pelea" and k in ("deepseek", "siri")), boca=(0, 1, so, 0), ceja=0.35 - 0.5 * fr, yaw=-6 if i % 2 else 6, izq=((0.215, -0.335, 0.822), "mesa", (-0.1, 0, -0.1)), der=((-0.215, -0.335, 0.822), "mesa", (-0.1, 0, 0.1)), incl=2))
        for loc, e, tam in (((-1.6, -2.4, 2.6), 42, 1.4), ((2.0, -1.8, 1.6), 12, 2.0), ((0.4, 1.8, 2.6), 70, 1.0)):
            l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = tam; o = bpy.data.objects.new("l", l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 1.2)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc = bpy.context.scene; w = bpy.data.worlds.new("w"); sc.world = w; w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.57, 0.62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.24
        cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location = (0, -3.2, 1.33); cam.rotation_euler = (Vector((0, 0, 1.235)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 88; sc.camera = cam
        r = sc.render; r.engine = "CYCLES"; r.resolution_x = r.resolution_y = int(os.environ.get("ANCHO", 640)); sc.cycles.samples = int(os.environ.get("MUESTRAS", 40)); sc.cycles.use_denoising = True; r.film_transparent = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 0.25
        r.image_settings.color_mode = "RGBA"; r.filepath = f"{sal}/{k}.png"; bpy.ops.render.render(write_still=True)

if modo == "armar":
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    F = lambda t: ImageFont.truetype(f"{K}/canal/marca/fuentes/ArchivoBlack.ttf", t); S = lambda t: ImageFont.truetype(os.environ.get("FINA", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), t)
    M = json.load(open(f"{AQUI}/mundial.json")); CG = dict(A=(255, 196, 61), B=(88, 196, 255), C=(255, 112, 112), D=(126, 222, 128)); W, C, MX = 1800, 400, 60; H = 250 + 4 * 560 + 40
    im = Image.new("RGB", (W, H), (13, 20, 32)); d = ImageDraw.Draw(im); d.text((W / 2, 78), "MUNDIAL DE TRUCO DE IAs", fill=(255, 255, 255), font=F(84), anchor="mm"); d.text((W / 2, 162), "LOS 16 JUGADORES", fill=(255, 214, 90), font=F(44), anchor="mm")
    for gi, (g, ks) in enumerate(M["grupos"].items()):
        y = 220 + gi * 560; d.rounded_rectangle((MX - 25, y, W - MX + 25, y + 540), 28, fill=(24, 35, 54)); d.rounded_rectangle((MX - 25, y, MX + 235, y + 58), 28, fill=CG[g]); d.text((MX + 105, y + 29), f"GRUPO {g}", fill=(13, 20, 32), font=F(34), anchor="mm")
        for i, k in enumerate(ks):
            x = MX + 10 + i * 418; a = Image.open(f"{sal}/{k}.png").convert("RGBA").resize((C, C), Image.LANCZOS); im.paste(a, (x, y + 28), a); d.rectangle((x, y + 420, x + C, y + 430), fill=(24, 35, 54))
            d.text((x + C / 2, y + 458), IAS[k]["nombre"], fill=(255, 255, 255), font=F(38), anchor="mm"); d.text((x + C / 2, y + 503), IAS[k]["alias"], fill=CG[g], font=F(25), anchor="mm")
    im.save(sys.argv[3], quality=93)
