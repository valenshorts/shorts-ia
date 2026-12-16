"""PDF "mano por mano" de un partido real (truco3d/partidos/<nombre>.json + .log), para mandarle a Valentín.

  python3 truco3d/ia/pdf_partido.py gemini1 salida.pdf

Marca las jugadas que hizo el árbitro porque la IA rival no respondió (tres intentos fallidos en el log).
"""
import html, json, re, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
PARTIDOS = AQUI.parent / "partidos"
PALO = {"e": "espada", "b": "basto", "o": "oro", "c": "copa"}
NOMBRE = {"claude": "Claude", "gpt": "Gemini"}


def carta(c):
    n, p = c[:-1], c[-1]
    return f"{ {'1': 'ancho', '7': 'siete'}.get(n, n) if (n, p) in (('1', 'e'), ('1', 'b'), ('7', 'e'), ('7', 'o')) else n} de {PALO[p]}"


def jugadas_arbitro(log):
    """Por mano, la lista de jugadas de Gemini (en orden) con True si las hizo el árbitro."""
    res, mano, fallo3 = {}, 0, False
    for linea in log.splitlines():
        m = re.match(r"--- mano (\d+)", linea)
        if m:
            mano, fallo3 = int(m.group(1)), False
            res[mano] = []
        elif "intento 3 falló" in linea:
            fallo3 = True
        elif linea.strip().startswith("Gemini") and "→" in linea:
            res.setdefault(mano, []).append(fallo3)
            fallo3 = False
    return res


def main(nombre, salida):
    d = json.loads((PARTIDOS / f"{nombre}.json").read_text(encoding="utf-8"))
    log = (PARTIDOS / f"{nombre}.log").read_text(encoding="utf-8")
    arb = jugadas_arbitro(log)
    e = html.escape
    total_arb = sum(sum(v) for v in arb.values())
    total_gem = sum(len(v) for v in arb.values())
    fin = d["final"]
    cuerpo = []
    for m in d["manos"]:
        n = m["n"]
        marcas = iter(arb.get(n, []))
        filas = []
        for ev in m["eventos"]:
            q, t = ev["quien"], ev["tipo"]
            quien = NOMBRE[q]
            if t == "baza":
                filas.append(f'<div class="baza">Baza {ev["n"]}: la gana {NOMBRE[ev["gana"]] if ev.get("gana") in NOMBRE else "parda"}</div>')
                continue
            if t == "puntos":
                filas.append(f'<div class="pts">+{ev["suma"]} {quien} ({e(ev.get("por", ""))})</div>')
                continue
            if t == "tirar":
                acc = f'tira el <b>{e(ev["nombre"])}</b>'
            elif t == "canto":
                acc = f'<b>¡{e(ev["canto"].capitalize())}!</b>'
            elif t == "quiero":
                acc = "<b>quiero</b>"
            elif t == "no_quiero":
                acc = "<b>no quiero</b>"
            elif t == "mazo":
                acc = "<b>se va al mazo</b>"
            elif t == "tanto":
                acc = f'tiene <b>{ev["tanto"]}</b>'
            elif t == "son_buenas":
                acc = "son buenas"
            else:
                acc = e(t)
            es_arb = False
            if q == "gpt" and t not in ("tanto", "son_buenas"):
                es_arb = next(marcas, False)
            tag = '<span class="arb">la jugó el árbitro (Gemini no respondió)</span>' if es_arb else ""
            frase = f'<div class="frase">«{e(ev["frase"])}»</div>' if ev.get("frase") and t not in ("tanto", "son_buenas") else ""
            pens = f'<div class="pens">💭 {e(ev["pensamiento"])}</div>' if ev.get("pensamiento") else ""
            filas.append(f'<div class="ev {q}"><span class="who">{quien}</span> {acc} {tag}{frase}{pens}</div>')
        cl = ", ".join(carta(c) for c in m["cartas"]["claude"])
        gm = ", ".join(carta(c) for c in m["cartas"]["gpt"])
        cuerpo.append(f"""
<section>
 <h2>Mano {n} <small>· es mano {NOMBRE[m['mano']]}</small></h2>
 <div class="cartas"><div><b>Claude:</b> {e(cl)} <i>(envido {m['envido']['claude']})</i></div>
 <div><b>Gemini:</b> {e(gm)} <i>(envido {m['envido']['gpt']})</i></div></div>
 {''.join(filas)}
</section>""")
    doc = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 14mm 13mm; }}
body {{ font-family: 'DejaVu Sans', sans-serif; font-size: 10.5pt; color: #1b1b1b; }}
h1 {{ font-size: 21pt; margin: 0 0 2mm; }}
.res {{ font-size: 13pt; margin-bottom: 3mm; }}
.aviso {{ background: #fff4d6; border-left: 4px solid #e0a100; padding: 3mm 4mm; margin: 3mm 0 5mm; }}
section {{ break-inside: avoid; border-top: 2px solid #333; padding-top: 2mm; margin-top: 4mm; }}
h2 {{ font-size: 13.5pt; margin: 0 0 1.5mm; }} h2 small {{ font-weight: normal; color: #666; }}
.cartas {{ background: #f1f1f1; padding: 2mm 3mm; margin-bottom: 2mm; }}
.ev {{ margin: 1.3mm 0 1.3mm 0; padding-left: 3mm; border-left: 3px solid #ccc; }}
.ev.claude {{ border-color: #d97757; }} .ev.gpt {{ border-color: #4f7df0; }}
.who {{ font-weight: bold; }}
.frase {{ font-style: italic; }} .pens {{ color: #555; font-size: 9.5pt; }}
.arb {{ background: #ffe0e0; color: #a00; font-size: 8.5pt; padding: 0 1.5mm; border-radius: 2px; }}
.baza {{ color: #2a7a2a; font-weight: bold; margin: 1mm 0; }} .pts {{ color: #8a3; font-weight: bold; }}
</style></head><body>
<h1>Partido real: Claude vs Gemini</h1>
<div class="res"><b>Ganó {NOMBRE[d['ganador']] if d.get('ganador') in NOMBRE else d.get('ganador')}: Claude {fin['claude']} · Gemini {fin['gpt']}</b> (a {d['a']}, {len(d['manos'])} manos).
Nadie guionó nada: cada IA decidió sola. Gemini = {e(d['modelos']['gpt'])} por la API gratis de Google.</div>
<div class="aviso"><b>Ojo:</b> la capa gratis de Google se quedó sin cupo varias veces. Cuando Gemini no contestaba tres veces,
el árbitro jugaba por él (su carta más baja o "no quiero"). Pasó en {total_arb} de sus {total_gem} jugadas; están marcadas en rojo.
Varios de esos "no quiero" le dieron puntos a Claude, así que este resultado no es una victoria limpia.</div>
{''.join(cuerpo)}
</body></html>"""
    tmp = Path("/tmp") / f"{nombre}_pdf.html"
    tmp.write_text(doc, encoding="utf-8")
    import subprocess   # el Playwright que hay es el de Node
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
          "await p.goto(process.argv[1]);await p.pdf({path:process.argv[2],format:'A4',printBackground:true});await b.close();})()")
    subprocess.run(["node", "-e", js, tmp.as_uri(), str(salida)], check=True)
    print(salida, f"(árbitro {total_arb}/{total_gem})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
