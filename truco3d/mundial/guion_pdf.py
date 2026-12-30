"""El guion y la ficha del episodio en PDF, para que Valentín lo lea.  EPISODIO=guion_ep1 python3 guion_pdf.py salida.pdf"""
import importlib, json, os, sys; os.environ.setdefault("EPISODIO", "guion_ep1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import clip; from equipos import IAS
from reportlab.lib.pagesizes import A5
from reportlab.lib import colors as C
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.platypus import SimpleDocTemplate, Paragraph as P, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak
from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont
D0 = "/usr/share/fonts/truetype/dejavu/"; F1, F2 = "Helvetica", "Helvetica-Bold"
G = importlib.import_module(os.environ["EPISODIO"]); M = json.load(open(f"{AQUI}/mundial.json")); CG = {k: C.Color(*[x / 255 * 0.82 for x in v]) for k, v in clip.CG.items()}
h1, h2, t, r, ch = S("a", fontName=F2, fontSize=20, leading=24, spaceAfter=4), S("b", fontName=F2, fontSize=12.5, leading=16, spaceBefore=10, spaceAfter=4), S("c", fontName=F1, fontSize=10.5, leading=14.5), S("d", fontName=F2, fontSize=10.5, leading=14.5, textColor=C.HexColor("#B3261E"), leftIndent=8, spaceBefore=1, spaceAfter=1), S("e", fontName=F1, fontSize=9, leading=12, textColor=C.HexColor("#555555"))
o = [P("Mundial de truco de IAs", h1), P("Episodio 1: la primera fecha entera", h2), P("Ocho partidos a 30 al mismo tiempo, en un solo salón. Se ven 18 manos: cómo arranca cada partido, lo que lo cambia y cómo termina. Los partidos los jugó nuestro programa, sin cartas armadas.", t), P("Los grupos", h2)]
for g, L in M["grupos"].items():
    f = [[P(f"<b>{g}</b>", S("x", fontName=F2, fontSize=20, textColor=C.white, alignment=1, leading=24))] + [[Image(f"{AQUI}/caras/{k}.png", 34, 34), P(f"<b>{IAS[k]['dice']}</b>", S("y", parent=ch, alignment=1, textColor=C.black)), P(IAS[k]["alias"].capitalize(), S("z", parent=ch, fontSize=7.5, leading=9, alignment=1))] for k in L]]
    T = Table(f, colWidths=[34] + [80] * 4); T.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), CG[g]), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BOX", (0, 0), (-1, -1), 0.8, CG[g]), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)])); o += [T, Spacer(1, 5)]
o += [P("Ganar suma 3 y perder 0. Si empatan en puntos, desempata la diferencia de tantos y después el partido entre ellos. Pasan dos por grupo a cuartos, semifinal y final.", t), PageBreak(), P("El fixture", h2)]
f = [[P(f"<b>{x}</b>", ch) for x in ("", "Fecha 1 (episodio 1)", "Fecha 2", "Fecha 3")]]
for g in M["grupos"]: f.append([P(f"<b>{g}</b>", t)] + [P("<br/>".join(f"{IAS[p['uno']]['dice']} - {IAS[p['dos']]['dice']}" for p in M["partidos"] if p["grupo"] == g and p["fecha"] == n), ch) for n in (1, 2, 3)])
T = Table(f, colWidths=[38, 108, 108, 108]); T.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, C.HexColor("#CCCCCC")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])); o += [T, P("El guion", h2), P("En rojo va tu relato. El resto lo dicen los personajes.", ch)]
TIT = {"plano": "El salón", "tablero": "Los ocho contadores en pantalla", "tablas": "Las tablas de los grupos"}
for tp, x, e in G.ORDEN:
    if tp != "mano":
        b = [P(TIT[tp] + (f": grupo {e['grupo']}" if e.get("grupo") else ""), h2)] + [P(z, r) for z in e.get("relato", [])]
    else:
        D, Q, m, ini = clip._mano(x); g = clip.lineas("m_" + x); fin = m["marcador"]; n = {"claude": IAS[Q["uno"]]["dice"], "gpt": IAS[Q["dos"]]["dice"]}; ev = clip.crudo("m_" + x)["manos"][0]["eventos"]
        b = [P(f"{n['claude']} contra {n['gpt']}", h2), P(f"Mano {D['mano']}. Van {ini['A']} a {ini['B']} y quedan {fin['A']} a {fin['B']}.", ch)]
        if (1, -1) in g.RELATO: b.append(P(g.RELATO[(1, -1)], r))
        for i, z in enumerate(ev):
            tx = g.X.get((1, i), (None, None))[1]
            if tx: b.append(P(f"<b>{n[z['quien']]}:</b> {tx}", t))
            if (1, i) in g.RELATO: b.append(P(g.RELATO[(1, i)], r))
    o.append(KeepTogether(b))
SimpleDocTemplate(sys.argv[1], pagesize=A5, leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=30, title="Mundial de truco de IAs: guion del episodio 1").build(o)
