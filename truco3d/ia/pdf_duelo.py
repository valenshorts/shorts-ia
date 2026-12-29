"""PDF "mano por mano" de un partido de duelo.py, en página angosta para leerlo en el celular.

  python3 truco3d/ia/pdf_duelo.py <nombre> <salida.pdf> ["bajada opcional"]
"""
import base64, html, io, json, subprocess, sys
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).resolve().parent
e = html.escape


def main(nombre, salida, bajada=""):
    d = json.loads((AQUI.parent / "partidos" / f"{nombre}.json").read_text(encoding="utf-8"))
    N, fin = d["nombres"], d["final"]
    def img(c):
        im = Image.open(AQUI.parent / "cartas" / f"{c}.png").convert("RGBA")
        fondo = Image.new("RGB", im.size, "white")
        fondo.paste(im, mask=im.getchannel("A"))
        fondo.thumbnail((220, 340))
        b = io.BytesIO()
        fondo.save(b, "JPEG", quality=85)
        return f'<img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}">'
    filas, secciones, antes = [], [], {"claude": 0, "gpt": 0}
    for m in d["manos"]:
        ev_html = []
        for ev in m["eventos"]:
            q, t = ev["quien"], ev["tipo"]
            if t == "baza":
                g = ev["gana"]
                ev_html.append(f'<div class="baza">Baza {ev["n"]}: {"parda" if g == "parda" else "la gana " + N[g]}</div>')
                continue
            if t == "puntos":
                ev_html.append(f'<div class="pts">+{ev["suma"]} {N[q]} ({e(ev["por"])})</div>')
                continue
            if t == "envido_primero":
                continue
            acc = {"tirar": lambda: f'tira el <b>{e(ev["nombre"])}</b>', "canto": lambda: f'<b class="canto">¡{e(ev["canto"].capitalize())}!</b>',
                   "quiero": lambda: "<b>quiere</b>", "no_quiero": lambda: "<b>no quiere</b>", "mazo": lambda: "<b>se va al mazo</b>",
                   "tanto": lambda: f'canta <b>{ev["tanto"]}</b>', "son_buenas": lambda: "son buenas",
                   "muestra": lambda: f'{ev["tanto"]} en mesa: <span class="mini">{"".join(img(c) for c in ev["cartas"])}</span>'}[t]()
            frase = f'<div class="frase">«{e(ev["frase"])}»</div>' if ev.get("frase") and t not in ("tanto", "son_buenas") else ""
            pens = f'<div class="pens">Piensa: {e(ev["pensamiento"])}</div>' if ev.get("pensamiento") else ""
            ev_html.append(f'<div class="ev {q}"><span class="who">{N[q]}</span> {acc}{frase}{pens}</div>')
        mar = m["marcador"]
        dif = " y ".join(f"+{mar[q] - antes[q]} {N[q]}" for q in N if mar[q] > antes[q])
        antes = mar
        filas.append(f'<tr><td>{m["n"]}</td><td>{dif}</td><td>{e(m["motivo"])}</td><td><b>{mar["claude"]}-{mar["gpt"]}</b></td></tr>')
        manos = "".join(f'<div class="lado {q}"><b>{N[q]}</b> · envido {m["envido"][q]}<div class="cs">{"".join(img(c) for c in m["cartas"][q])}</div></div>'
                        for q in N)
        secciones.append(f'<section><h2>Mano {m["n"]} <small>es mano {N[m["mano"]]}</small></h2><div class="cartas">{manos}</div>'
                         f'{"".join(ev_html)}<div class="marc">{N["claude"]} {mar["claude"]} · {N["gpt"]} {mar["gpt"]}</div></section>')
    doc = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>
@page {{ size: 120mm 262mm; margin: 9mm 8mm; }}
body {{ font-family: 'DejaVu Sans', sans-serif; font-size: 10pt; line-height: 1.4; color: #1b1b1b; margin: 0; }}
h1 {{ font-size: 19pt; line-height: 1.15; margin: 0 0 3mm; }} .res {{ font-size: 13pt; font-weight: bold; margin-bottom: 2mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 8.5pt; margin-top: 4mm; }} td, th {{ text-align: left; padding: 1.3mm 1mm; border-bottom: 1px solid #ddd; }}
section {{ break-before: page; }} h2 {{ font-size: 15pt; margin: 0 0 2mm; break-after: avoid; }} h2 small {{ font-weight: normal; font-size: 10pt; color: #666; }}
.cartas {{ display: flex; gap: 4mm; margin-bottom: 3mm; }} .lado {{ flex: 1; font-size: 9pt; }} .cs {{ display: flex; gap: 1mm; margin-top: 1mm; }}
.cs img {{ width: 15mm; }} .mini img {{ width: 8mm; vertical-align: middle; margin-right: 1mm; }}
.ev {{ margin: 2mm 0; padding-left: 3mm; border-left: 3px solid; break-inside: avoid; }}
.claude {{ border-color: #d97757; }} .gpt {{ border-color: #3f6fd8; }} .ev.claude .who, .lado.claude b {{ color: #b9532f; }} .ev.gpt .who, .lado.gpt b {{ color: #2f59b8; }}
.who {{ font-weight: bold; }} .frase {{ font-style: italic; }} .pens {{ color: #555; font-size: 8.8pt; }}
.baza {{ color: #2a7a2a; font-weight: bold; margin: 2mm 0; }} .pts {{ font-weight: bold; margin: 1mm 0; }}
.marc {{ margin-top: 3mm; padding: 2mm 3mm; background: #f1f1f1; font-weight: bold; }}
</style></head><body><h1>{N["claude"]} vs {N["gpt"]}</h1>
<div class="res">Ganó {N[d["ganador"]]}: {N["claude"]} {fin["claude"]} · {N["gpt"]} {fin["gpt"]}</div>
<div>A {d["a"]} puntos, {len(d["manos"])} manos, cartas al azar. Cada uno decidió solo, viendo nada más que sus cartas y la mesa.
{e(bajada)}</div>
<table><tr><th>Mano</th><th>Puntos</th><th>Cómo terminó</th><th>{N["claude"].replace("Opus ", "")} - {N["gpt"].replace("Opus ", "")}</th></tr>{"".join(filas)}</table>
{"".join(secciones)}</body></html>"""
    tmp = Path("/tmp") / f"{nombre}_pdf.html"
    tmp.write_text(doc, encoding="utf-8")
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
          "await p.goto(process.argv[1]);await p.pdf({path:process.argv[2],preferCSSPageSize:true,printBackground:true});await b.close();})()")
    subprocess.run(["node", "-e", js, tmp.as_uri(), str(salida)], check=True)
    print(salida)


if __name__ == "__main__":
    main(*sys.argv[1:4])
