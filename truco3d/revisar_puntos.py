"""Revisa el puntaje de un partido guionado ANTES de grabar voces o renderizar (Valentín, 15/12).

Uso (desde la raíz del repo):
  python3 truco3d/revisar_puntos.py truco3d/guiones/<partido>        # todas las manos (m01.json, m02.json, …)
  python3 truco3d/revisar_puntos.py truco3d/guiones/<partido>/m08.json

Qué controla, mano por mano:
- Cuánto vale cada FALTA ENVIDO con el marcador de ese momento (reglamento: lo que le falta al que va ganando para
  llegar al final; a 30 y en las malas, el partido). Ej.: a 15, 12-7 → la falta vale 3 (si la gana el de 7: 10-12).
- Que los puntos anotados después de la falta (quiero / no quiero) sean los que corresponden.
- Que los pensamientos y frases alrededor de la falta no digan pavadas: "quedo arriba", "me pongo adelante",
  "gano el partido", "se terminó", "la falta vale N" se comparan con la cuenta real.
- Que los marcadores dichos en voz alta ("Doce a siete", "Trece a ocho") coincidan con el anotador.
- Que nadie pase del final salvo con truco (el truco ganado vale entero aunque pase de 15).
Sale con código 1 si encuentra un ERROR (para frenar el pipeline).
"""
import glob, json, os, re, sys, unicodedata

NUM = {"cero": 0, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
       "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciseis": 16,
       "diecisiete": 17, "dieciocho": 18, "diecinueve": 19, "veinte": 20, "veintiuno": 21, "veintiuna": 21,
       "veintidos": 22, "veintitres": 23, "veinticuatro": 24, "veinticinco": 25, "veintiseis": 26, "veintisiete": 27,
       "veintiocho": 28, "veintinueve": 29, "treinta": 30}
OTRO = {"claude": "gpt", "gpt": "claude"}


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def falta_vale(puntos, a):
    """Reglamento: lo que le falta al que va ganando; a 30 y con el líder en las malas (<15), el partido."""
    lider = max(puntos.values())
    if a == 30 and lider < 15:
        return a
    return a - lider


def marcador_dicho(texto):
    """'Doce a siete' → (12, 7). Solo frases que son un marcador (número 'a' número)."""
    m = re.search(r"\b([a-z]+)\s+a\s+([a-z]+)\b", norm(texto))
    if m and m.group(1) in NUM and m.group(2) in NUM:
        return NUM[m.group(1)], NUM[m.group(2)]
    return None


ARRIBA = re.compile(r"(quedo|me pongo|me paso|paso|quedar|ponerme|pasarlo|lo paso)\s*(arriba|adelante|al frente)|"
                    r"lo paso\b|le paso adelante")
GANA = re.compile(r"gano el partido|ganar el partido|se termino|lo gano|la gano y gano|es mio el partido|\bquince!?$")
VALE = re.compile(r"la falta vale ([a-z0-9]+)")


def revisar(ruta):
    G = json.load(open(ruta))
    a = G.get("a_cuantos", 15)
    pts = dict(G.get("puntos_inicio", {"claude": 0, "gpt": 0}))
    errores, avisos, info = [], [], []
    nombre = os.path.basename(ruta)
    falta = None          # {"quien":…, "vale":…, "puntos": marcador al cantarla, "i": índice}
    hubo_truco = False
    for i, e in enumerate(G.get("eventos", [])):
        q = e.get("quien")
        if q not in OTRO:
            continue
        textos = [e.get("pensamiento_antes", ""), e.get("texto", ""), e.get("pensamiento", "")]
        canto = (e.get("canto") or "").upper()
        if canto in ("TRUCO", "RETRUCO", "VALE CUATRO") or "truco" in norm(e.get("texto", "")):
            hubo_truco = True
        # marcador dicho en voz alta
        md = marcador_dicho(e.get("texto", ""))
        if md and sorted(md) != sorted(pts.values()):
            errores.append(f"{nombre} #{i} {q} dice «{e['texto']}» pero el anotador va "
                           f"Claude {pts['claude']} - GPT {pts['gpt']}")
        if canto == "FALTA ENVIDO":
            v = falta_vale(pts, a)
            falta = {"quien": q, "vale": v, "puntos": dict(pts), "i": i}
            otro = OTRO[q]
            si_gana = pts[q] + v
            info.append(f"{nombre} #{i}: {q.upper()} canta FALTA ENVIDO con Claude {pts['claude']} - GPT {pts['gpt']} "
                        f"→ vale {v}. Si la gana {q}: {min(a, si_gana)} a {pts[otro]}"
                        f"{' (GANA EL PARTIDO)' if si_gana >= a else ''}. Si la gana {otro}: "
                        f"{min(a, pts[otro] + v)} a {pts[q]}{' (GANA EL PARTIDO)' if pts[otro] + v >= a else ''}.")
        if falta and i - falta["i"] <= 2:
            fq, fv, fp = falta["quien"], falta["vale"], falta["puntos"]
            for t in textos:
                tn = norm(t)
                if not tn:
                    continue
                # quién habla y qué pasaría si ESTE gana la falta
                mio, suyo = fp[q], fp[OTRO[q]]
                if ARRIBA.search(tn) and not (mio + fv > suyo):
                    errores.append(f"{nombre} #{i} {q} piensa/dice «{t}»: con la falta ({fv}) quedaría "
                                   f"{mio + fv} a {suyo}, NO queda arriba.")
                if GANA.search(tn) and q == fq and not (mio + fv >= a) and "no" not in tn.split()[:2]:
                    errores.append(f"{nombre} #{i} {q} piensa/dice «{t}»: la falta vale {fv}, con eso llega a "
                                   f"{mio + fv}, no gana el partido (a {a}).")
                m = VALE.search(tn)
                if m:
                    n = NUM.get(m.group(1), int(m.group(1)) if m.group(1).isdigit() else None)
                    if n is not None and n != fv:
                        errores.append(f"{nombre} #{i} «{t}»: la falta vale {fv}, no {n}.")
        # puntos
        if e.get("puntos"):
            if falta and i - falta["i"] <= 3 and "truco" not in norm(e.get("texto", "")):
                ganados = sum(e["puntos"].values())
                tn = norm(e.get("texto", ""))
                if tn.startswith("no") or "no quiero" in tn:
                    pass        # no querido: 1 o lo querido antes; no se controla acá
                elif ganados not in (falta["vale"], a - pts[list(e["puntos"])[0]]):
                    avisos.append(f"{nombre} #{i}: después de la falta se anotan {e['puntos']}, "
                                  f"pero la falta valía {falta['vale']}.")
            for k, v in e["puntos"].items():
                pts[k] += v
            for k in pts:
                if pts[k] > a:
                    if hubo_truco:
                        pass                # 16/12: truco ganado vale entero aunque pase de 15 (16 a 14)
                    else:
                        errores.append(f"{nombre} #{i}: {k} queda en {pts[k]}, pasa de {a} sin truco.")
                        pts[k] = a
    return pts, errores, avisos, info


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    ruta = sys.argv[1]
    archivos = sorted(glob.glob(os.path.join(ruta, "m[0-9]*.json"))) if os.path.isdir(ruta) else [ruta]
    hay_error = False
    previo = None
    for f in archivos:
        G = json.load(open(f))
        if not G.get("eventos") or "puntos_inicio" not in G:
            continue
        if previo and previo != G["puntos_inicio"]:
            print(f"ERROR {os.path.basename(f)}: arranca {G['puntos_inicio']} pero la mano anterior terminó {previo}")
            hay_error = True
        pts, errs, avs, info = revisar(f)
        previo = pts
        for x in info:
            print("  " + x)
        for x in avs:
            print("AVISO " + x)
        for x in errs:
            print("ERROR " + x)
        hay_error |= bool(errs)
    print("ERRORES: corregir antes de grabar voces." if hay_error else "Puntaje OK.")
    sys.exit(1 if hay_error else 0)


if __name__ == "__main__":
    main()
