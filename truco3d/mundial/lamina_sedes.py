"""La lámina con las cinco sedes juntas, en la letra de los subtítulos.  python3 lamina_sedes.py <carpeta con F_<sede>_general.jpg> salida.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
import os
AQUI = os.path.dirname(os.path.abspath(__file__)); D = [("club", "FECHA 2", "CLUB EL SIETE BRAVO", "OCHO MESAS"), ("plaza", "FECHA 3", "PLAZA DEL PUEBLO", "OCHO MESAS"), ("teatro", "CUARTOS", "TEATRO EL DORADO", "CUATRO MESAS"), ("estadio", "SEMIS", "ESTADIO CUBIERTO", "DOS MESAS"), ("cancha", "FINAL", "LA CANCHA", "UNA MESA")]
FO, SAL, LETRA = sys.argv[1:4]; W, G = 1600, 36; F = lambda t: ImageFont.truetype(LETRA, t); NO, DO, BL, CE = (10, 20, 48), (255, 214, 90), (255, 255, 255), (150, 190, 235)
w = (W - 3 * G) // 2; h = w * 9 // 16; wf = W - 2 * G; hf = wf * 9 // 16; P = 92; H = 190 + 2 * (h + P + G) + hf + P + G
im = Image.new("RGB", (W, H), NO); d = ImageDraw.Draw(im); d.text((W / 2, 78), "MUNDIAL DE TRUCO", font=F(112), fill=DO, anchor="mm"); d.text((W / 2, 150), "LAS CINCO SEDES", font=F(52), fill=BL, anchor="mm")
for i, (k, et, nom, me) in enumerate(D):
    a, b = (w, h) if i < 4 else (wf, hf); x = G + (i % 2) * (w + G) if i < 4 else G; y = 190 + (i // 2) * (h + P + G); f = Image.open(f"{FO}/F_{k}_general.jpg").convert("RGB"); im.paste(f.resize((a, b), Image.LANCZOS), (x, y)); d.rectangle((x - 2, y - 2, x + a + 1, y + b + 1), outline=DO, width=3)
    d.text((x, y + b + 12), et, font=F(48), fill=DO); q = d.textlength(et + " ", font=F(48)); d.text((x + q, y + b + 12), nom, font=F(48), fill=BL); d.text((x, y + b + 54), me, font=F(36), fill=CE)
im.save(SAL, quality=92); print(im.size)
