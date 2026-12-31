"""El dossier de las cinco sedes en PDF, con planos sacados de las mismas medidas que usa el 3D y las imágenes.
  python3 dossier_pdf.py <carpeta con F_<sede>_<cámara>.jpg> salida.pdf"""
import math, os, sys
import sedes as Q, numpy as np
from reportlab.lib import colors as C
from reportlab.lib.styles import ParagraphStyle as S
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph as P, Spacer, Table, TableStyle, Image, KeepTogether, PageBreak, Flowable
from reportlab.pdfbase import pdfmetrics; from reportlab.pdfbase.ttfonts import TTFont
FO, SAL = sys.argv[1:3]; pdfmetrics.registerFont(TTFont("VT", Q.LETRA)); D0 = "/usr/share/fonts/truetype/dejavu/"
F1, F2 = ("Helvetica", "Helvetica-Bold")
if os.path.exists(D0 + "DejaVuSans.ttf") and os.path.exists(D0 + "DejaVuSans-Bold.ttf"): pdfmetrics.registerFont(TTFont("DJ", D0 + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DJB", D0 + "DejaVuSans-Bold.ttf")); pdfmetrics.registerFontFamily("DJ", normal="DJ", bold="DJB"); F1, F2 = "DJ", "DJB"
NO, DO, CE, GR = C.HexColor("#0A1430"), C.HexColor("#C9971C"), C.HexColor("#5AA9E6"), C.HexColor("#5C6577"); AN, AL, M = 430, 760, 30; UT = AN - 2 * M
h1 = S("h1", fontName="VT", fontSize=34, leading=34, textColor=NO); h2 = S("h2", fontName="VT", fontSize=23, leading=25, textColor=NO, spaceBefore=12, spaceAfter=4); t = S("t", fontName=F1, fontSize=9.6, leading=14, spaceAfter=6); ch = S("ch", parent=t, fontSize=8.6, leading=12, spaceAfter=0); chb = S("chb", parent=ch, fontName=F2); pie = S("pie", parent=ch, textColor=GR, spaceAfter=8, spaceBefore=3); co = S("co", parent=t, fontSize=11.5, leading=16, textColor=NO)


def emblema(c, x, y, R, col):
    c.setStrokeColor(col); c.setFillColor(col); c.setLineWidth(R * 0.07); c.setLineCap(1)
    for k in range(6):
        a = math.radians(60 * k + 90); cx, cy, r, g = x + 0.70 * R * math.cos(a), y + 0.70 * R * math.sin(a), 0.265 * R, a + math.pi / 4; q = [(cx + r * math.cos(g + math.pi / 2 * i), cy + r * math.sin(g + math.pi / 2 * i)) for i in range(4)]
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2)): c.line(*q[i], *q[j])
    c.circle(x, y, 0.17 * R, stroke=0, fill=1)


class Portada(Flowable):
    def wrap(self, w, h): return UT, 262
    def draw(self):
        c = self.canv; c.setFillColor(NO); c.rect(-M, 0, AN, 262 + M, stroke=0, fill=1); emblema(c, UT / 2, 185, 56, C.HexColor("#FFD65A")); c.setFillColor(C.HexColor("#FFD65A")); c.setFont("VT", 50); c.drawCentredString(UT / 2, 78, "MUNDIAL DE TRUCO"); c.setFillColor(C.white); c.setFont("VT", 24); c.drawCentredString(UT / 2, 48, "DOSSIER DE SEDES"); c.setFont("VT", 15); c.drawCentredString(UT / 2, 24, "EDICIÓN CON PLANOS E IMÁGENES, 31/12/2026")


# lo que muestra cada plano: (x0, x1, y0, y1) en metros, mesas, copa, control (x, y, giro), fiscales, cámaras de TV y fondo
PL = {
    "club": dict(v=(-9.9, 9.9, -8.8, 11.3), mesas=Q.OCHO, copa=(0, 9.65), control=(7.0, 9.25, 0), fis=[(-6.45, 2.3), (6.45, 2.3)], tv=[(-3.9, 7.1), (3.9, 7.1)]),
    "plaza": dict(v=(-14.5, 14.5, -10, 18), mesas=Q.RONDA, copa=(0, 3.15), control=(4.35, 8.75, 0), fis=[(-2.75, 3.4), (2.75, 3.4)], tv=[]),
    "teatro": dict(v=(-11, 11, -8, 24.2), mesas=Q.ARCO, copa=(0, 4.06), control=(-6.2, 3.1, 0.75), fis=[(-1.35, 3.95), (1.35, 3.95)], tv=[(6.55, 2.5)]),
    "estadio": dict(v=(-15, 15, -15, 15), mesas=[(-2.2, 0), (2.2, 0)], copa=(0, 1.7), control=(0, 4.7, 0), fis=[(-4.25, 1.5), (4.25, 1.5)], tv=[]),
    "cancha": dict(v=(-13, 13, -12.5, 10.5), mesas=[(0, 0)], copa=(2.0, 0.9), control=(-10.2, 5.2, 1.0), fis=[(-2.1, 1.7)], tv=[]),
}


class Plano(Flowable):
    def __init__(self, k, ancho=UT): self.k, self.d = k, PL[k]; x0, x1, y0, y1 = self.d["v"]; self.e = min(ancho / (x1 - x0), 300 / (y1 - y0)); self.w, self.h = ancho, self.e * (y1 - y0)
    def wrap(self, w, h): return self.w, self.h + 4
    def draw(self):
        c, d, e = self.canv, self.d, self.e; x0, x1, y0, y1 = d["v"]; ox = (self.w - e * (x1 - x0)) / 2; X = lambda x: ox + (x - x0) * e; Y = lambda y: (y - y0) * e; H = C.HexColor
        def caja(x, y, w, h, f, b=None, g=0): c.saveState(); c.translate(X(x), Y(y)); c.rotate(math.degrees(g)); c.setFillColor(f); c.setStrokeColor(b or f); c.setLineWidth(0.7); c.rect(-w * e / 2, -h * e / 2, w * e, h * e, stroke=1 if b else 0, fill=1); c.restoreState()
        def circ(x, y, r, f=None, b=None, lw=0.8): c.setLineWidth(lw); c.setFillColor(f or C.white); c.setStrokeColor(b or C.black); c.circle(X(x), Y(y), r * e, stroke=1 if b else 0, fill=1 if f else 0)
        def rot(x, y, s, tam=9, col=NO, g=0): c.saveState(); c.translate(X(x), Y(y)); c.rotate(g); c.setFillColor(col); c.setFont("VT", tam); c.drawCentredString(0, -tam * 0.28, s); c.restoreState()
        c.saveState(); p = c.beginPath(); p.rect(ox, 0, e * (x1 - x0), self.h); c.clipPath(p, stroke=0); GE = H("#D5DAE3"); k = self.k
        if k == "club":
            caja(0, 1.25, 19.2, 19.5, H("#F3E3CC"), NO); c.setStrokeColor(H("#C9A77E")); c.setLineWidth(0.8); c.rect(X(-6.7), Y(-7.5), 13.4 * e, 16.2 * e); c.line(X(-6.7), Y(2.2), X(6.7), Y(2.2)); circ(0, 2.2, 1.8, None, H("#C9A77E"))
            for s in (-1, 1): [caja(s * (7.55 + 0.68 * f), 2.4, 0.5, 11.4, GE) for f in range(3)]; rot(s * 8.25, 2.4, "PÚBLICO", 11, GR, 90)
            caja(0, 9.9, 8.3, 2.2, H("#B23A48"), NO); rot(-2.6, 9.9, "ESCENARIO", 11, C.white); caja(-6.95, 9.65, 3, 0.65, H("#C98F4E")); rot(-6.95, 10.45, "BUFFET", 10)
        if k == "plaza":
            caja(0, 4, 40, 40, H("#E4E2DD")); a = np.linspace(math.radians(-60), math.radians(240), 60)
            for f, q in enumerate((1.075, 1.15, 1.225)): c.setStrokeColor(GE if f % 2 else H("#C3CAD6")); c.setLineWidth(0.55 * e); [c.line(X(8.35 * q * math.cos(u)), Y(3.4 + 7.95 * q * math.sin(u)), X(8.35 * q * math.cos(v)), Y(3.4 + 7.95 * q * math.sin(v))) for u, v in zip(a, a[1:]) if not 82 < math.degrees(u) < 97]
            for i in range(16): b = math.radians(11.25 + 22.5 * i); px, py = 10.9 * math.cos(b), 3.4 + 10.4 * math.sin(b); c.setStrokeColor(H("#E0A92E")); c.setLineWidth(0.6); c.setDash(2, 2); c.line(X(0), Y(4.05), X(px), Y(py)); c.setDash(); circ(px, py, 0.13, NO)
            for g, n in ((7, "EMPANADAS"), (46, "CHORIPÁN"), (119, "T. FRITAS"), (166, "CHORIPÁN")): px, py = 13.4 * math.cos(math.radians(g)), 3.4 + 12.4 * math.sin(math.radians(g)); caja(px, py, 3, 1.4, H("#F0B7A8"), NO, math.atan2(-(px * 0.55), py + 8)); rot(px, py, n, 7.5)
            circ(0, 3.4, 1.72, H("#C9C2B4"), NO); caja(0, 13.6, 8.2, 0.5, NO); rot(0, 14.6, "ARCO DE ENTRADA", 10); rot(0, 16.8, "IGLESIA AL FONDO", 10, GR); rot(-9.3, -3.1, "PÚBLICO DE PARADA", 10, GR, -40)
        if k == "teatro":
            caja(0, -1.4, 17.4, 12.8, H("#D9B48C"), NO); L = 14 + math.pi * 9; pts = [Q.herradura(min(L - 1e-6, L * i / 80)) for i in range(81)]; c.setFillColor(H("#F1DADA")); p = c.beginPath(); p.moveTo(X(pts[0][0]), Y(5)); [p.lineTo(X(x), Y(y)) for x, y, _ in pts]; p.lineTo(X(pts[-1][0]), Y(5)); p.close(); c.drawPath(p, stroke=0, fill=1)
            for r, col, lw in ((0.0, H("#C9971C"), 1.6), (1.9, H("#7A1F2B"), 1.6)): c.setStrokeColor(col); c.setLineWidth(lw); [c.line(X(a[0] + a[2][0] * r), Y(a[1] + a[2][1] * r), X(b[0] + b[2][0] * r), Y(b[1] + b[2][1] * r)) for a, b in zip(pts, pts[1:])]
            for f in range(12): y = 7.2 + f; m = 7.6 if y < 13 else math.sqrt(max(0.1, 64 - (y - 13) ** 2)) - 0.3; [caja(s * (0.75 + m) / 2, y, m - 0.75, 0.42, GE) for s in (-1, 1) if m > 1.75]
            rot(0, 13, "PLATEA", 15, GR); rot(0, 22.95, "TRES PISOS DE PALCOS", 10, H("#7A1F2B")); circ(0, 12, 0.01); caja(0, -3.6, 17.2, 0.16, H("#B23A48")); rot(-6.2, -4.3, "TELÓN QUE SE ABRE", 9.5, H("#B23A48"))
        if k == "estadio":
            caja(0, 0, 40, 40, GE); circ(0, 0, 13.55, H("#2A3145"), NO); circ(0, 0, 7.5, H("#39435E"), CE, 1.6); circ(0, 0, 6.5, H("#1B2338"), CE, 1.6); circ(0, 1.7, 1.5, None, DO, 1.2); c.setDash(3, 2); c.setStrokeColor(C.white); c.setLineWidth(0.8); c.rect(X(-2.25), Y(-1.25), 4.5 * e, 4.5 * e); c.setDash(); rot(-5, -10.2, "PISO NEGRO", 10, C.white); rot(0, 14.2, "TRIBUNA EN LOS CUATRO COSTADOS", 11); rot(3.75, 3.6, "CUBO DE PANTALLAS", 9, C.white)
        if k == "cancha":
            for i in range(-4, 5): caja(i * 5.25 / 2 + (0), 0, 2.625, 40, H("#CFE6C6") if i % 2 else H("#BBDAB0"))
            circ(0, 0, 9.15, None, C.white, 1.8); c.setStrokeColor(C.white); c.setLineWidth(1.8); c.line(X(0), Y(-20), X(0), Y(20)); circ(0, 0, 4.2, H("#D7DBE2"), DO, 1.2); circ(0, 0, 3.6, H("#F0F2F5"), DO, 1.2); circ(0, 0, 3.4, H("#A9CDEE")); circ(0, 0, 2.72, H("#F0F2F5"))
            for a0, a1 in ((4, 44.5), (59, 81), (94, 172)): c.setStrokeColor(NO); c.setLineWidth(1.4 * e); c.setLineCap(0); u = np.radians(np.linspace(a0, a1, 30)); [c.line(X(6.25 * math.cos(a)), Y(6.25 * math.sin(a)), X(6.25 * math.cos(b)), Y(6.25 * math.sin(b))) for a, b in zip(u, u[1:])]
            for i in range(14): a = math.radians((10, 19.5, 29, 38.5, 65, 75, 100, 109.4, 118.8, 128.2, 137.6, 147, 156.4, 165.8)[i]); circ(6.2 * math.cos(a), 6.2 * math.sin(a), 0.32, H("#FFD65A"))
            rot(0, 8.2, "LOS 14 ELIMINADOS", 11); rot(9.0, -9.5, "TRIBUNAS ALREDEDOR", 10, GR)
        al = dict(club=(-7.6, 8.65), plaza=(-8.5, 13.6), teatro=(-5.8, 3.45), estadio=(-6.3, 0.1), cancha=(-34, -4.3))[k]; caja(0, sum(al) / 2, 1.0, al[1] - al[0], NO, DO)
        if k == "plaza": circ(0, 3.4, 1.72, H("#C9C2B4"), NO)
        pa = dict(club="#2E7D4F", plaza="#2F5FA8", teatro="#B0304A", estadio="#3D6FD1", cancha="#4E97D9")[k]
        for i, (x, y) in enumerate(d["mesas"]):
            for s in (-1, 1): circ(x + s * 0.80, y, 0.33, H("#E8893A"), NO, 0.5)
            caja(x, y, 0.94, 1.28, H(pa), NO); rot(x, y, str(i + 1) if len(d["mesas"]) > 1 else "", 9.5 if e > 13 else 8.5, C.white)
        circ(*d["copa"], 0.46, H("#FFD65A"), NO, 0.9); x, y, g = d["control"]; caja(x, y, 3.0, 0.7, NO, DO, g); rot(x, y, "CONTROL", 7.5 if e > 12 else 6.5, C.white, math.degrees(g))
        for x, y in d["fis"]: circ(x, y, 0.27, NO, C.white, 0.6)
        for x, y in d["tv"]: caja(x, y, 0.55, 0.55, H("#D7263D"), C.white)
        T_ = np.linspace(0, 10, 81); pt = [Q.recorrido(k, float(a))[0] for a in T_]; c.setStrokeColor(H("#D7263D")); c.setLineWidth(1.5); c.setDash(4, 2.5); [c.line(X(a[0]), Y(a[1]), X(b[0]), Y(b[1])) for a, b in zip(pt, pt[1:])]; c.setDash(); mk = [q for q in Q.MARCAS[k]]
        for n, a in enumerate(mk): x, y = Q.recorrido(k, a)[0][:2]; y = max(y, y0 + 0.55); c.setFillColor(H("#D7263D")); c.circle(X(x), Y(y), 6.2, stroke=0, fill=1); c.setFillColor(C.white); c.setFont("VT", 12); c.drawCentredString(X(x), Y(y) - 3.6, str(n + 1))
        c.restoreState()


def img(ruta, pt=None, w=UT):
    if not os.path.exists(ruta): return []
    from PIL import Image as I
    a = I.open(ruta); r = f"/tmp/d_{os.path.basename(ruta)}"; a.resize((1200, 1200 * a.height // a.width), I.LANCZOS).save(r, quality=86); return [Image(r, w, w * a.height / a.width)] + ([P(pt, pie)] if pt else [Spacer(1, 6)])


def tabla(F, w, cab=True):
    f = [[P(str(x), chb if (cab and i == 0) or (not cab and j == 0) else ch) for j, x in enumerate(r)] for i, r in enumerate(F)]; T_ = Table(f, colWidths=w, repeatRows=1 if cab else 0); T_.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.5, C.HexColor("#D5DAE3")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)] + ([("BACKGROUND", (0, 0), (-1, 0), C.HexColor("#E8EEF7"))] if cab else []))); return T_


from dossier_texto import *
o = [Portada(), Spacer(1, 14), P(LEMA, co), P("El camino", h2), tabla(CAMINO, [50, 86, 42, 68, 74, 50]), Spacer(1, 6), P(CAMINO_T, t), PageBreak(), P("Identidad oficial", h2)] + [P(x, t) for x in IDENTIDAD] + [P("Protocolo de mesa", h2), tabla(PROTOCOLO, [88, UT - 88]), PageBreak()]
for i, (k, nom, etapa, conc, F, cam, dist, mom, fotos) in enumerate(SEDES):
    o += [P(f"Sede {i + 1}. {nom}", h1), P(etapa, S("e", parent=ch, textColor=DO, fontName=F2, spaceBefore=4, spaceAfter=6))] + img(f"{FO}/F_{k}_general.jpg") + [P(conc, co), P("El plano", h2), Plano(k), P(LEYENDA + PLANO_T.get(k, ""), pie), PageBreak(), P("Cómo es", h2), tabla(F, [70, UT - 70], False), P("Recorrido de la cámara", h2)] + [P(f"<b>{n + 1}.</b> {x}", t) for n, x in enumerate(cam)]
    G = 10; f_ = [img(f"{FO}/F_{k}_{c_}.jpg", pt, (UT - G) / 2 if len(fotos) > 1 else UT * 0.62) for c_, pt in fotos]; T2 = Table([f_], colWidths=[UT / 2 + G / 2, UT / 2 - G / 2] if len(f_) > 1 else [UT], hAlign="LEFT"); T2.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")] + [(z, (0, 0), (-1, -1), 0) for z in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")])); o += [Spacer(1, 4), T2, Spacer(1, 4)]
    o += [P(f"<b>Qué la distingue:</b> {dist}", t), P(f"<b>El momento:</b> {mom}", t), PageBreak()]
o += [P("Reglas para las cinco", h2)] + [P("• " + x, t) for x in REGLAS]
def pieh(c, d):
    if d.page > 1: c.setFont("VT", 11); c.setFillColor(GR); c.drawString(M, 14, "MUNDIAL DE TRUCO: DOSSIER DE SEDES"); c.drawRightString(AN - M, 14, str(d.page))
D = BaseDocTemplate(SAL, pagesize=(AN, AL), leftMargin=M, rightMargin=M, topMargin=M, bottomMargin=M, title="Mundial de Truco: dossier de sedes"); D.addPageTemplates([PageTemplate("p", [Frame(M, M, UT, AL - 2 * M, 0, 0, 0, 0)], onPage=pieh)]); D.build(o)
