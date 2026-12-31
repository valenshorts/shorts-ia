"""Voces ya grabadas en videos anteriores: se reusan gratis si es el mismo personaje y el mismo texto.
  python3 banco.py indice                    rehace banco.json (quién -> texto -> archivo en la rama de los videos de a 6)
  python3 banco.py buscar <quién> <palabra>  busca una frase
  python3 banco.py voces <clip> [...]        pone en demo/truco/mundial/<clip>/voces lo que ya está grabado y dice qué falta"""
import json, os, re, subprocess as sp, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(AQUI)); sys.path.append(AQUI)
RAMA = "origin/truco-a6-yanquis"; CARPETAS = ("a6e_partido", "a6c_partido", "a6b_partido", "a6_partido", "prueba9_partido", "prueba8_partido", "prueba7_partido", "prueba6_partido")
NUEVAS = [f"{REPO}/demo/truco/mundial/voces_ep{n}" for n in range(1, 9)]          # lo grabado para el Mundial (cortar.py), un episodio por carpeta
git = lambda *a: sp.run(["git", "-C", REPO, *a], capture_output=True, check=True).stdout


def nuevas():
    """{voz: {texto: [archivo entero, tiempos]}} de todos los episodios del Mundial."""
    N = {}
    for d in NUEVAS:
        if os.path.exists(f"{d}/indice.json"): [N.setdefault(q, {}).setdefault(t, [f"{d}/{x[0]}", x[1]]) for q, v in json.load(open(f"{d}/indice.json")).items() for t, x in v.items()]
    return N


def todo():
    """Todo lo que ya está grabado y se puede reusar gratis."""
    B = json.load(open(f"{AQUI}/banco.json")); [B.setdefault(q, {}).setdefault(t, x) for q, v in nuevas().items() for t, x in v.items()]; return B


def indice():
    D = {}
    for c in CARPETAS:
        L = json.loads(git("show", f"{RAMA}:demo/truco/{c}/lineas.json")); T = json.loads(git("show", f"{RAMA}:demo/truco/{c}/voces/tiempos.json"))
        for l in L:
            if str(l["i"]) in T and l["quien"] != "narrador" and not (l["quien"] == "claude" and c.startswith("prueba")):          # en los prueba*, Claude hablaba con la voz clonada de Valentín (31/12)
                D.setdefault(l["quien"], {}).setdefault(l["texto"], [f"{c}/voces/{l['i']:02d}.wav", T[str(l["i"])]])
    json.dump(D, open(f"{AQUI}/banco.json", "w"), ensure_ascii=False); print({q: len(v) for q, v in D.items()})


def mudo(f):
    """1,2 segundos de silencio: el que ganó el envido muestra las cartas sin decir nada."""
    import wave
    with wave.open(f, "wb") as W: W.setnchannels(1); W.setsampwidth(2); W.setframerate(48000); W.writeframes(bytes(2 * 57600))


def voces(cl):
    import clip
    D = clip.guion()[cl]; P = json.load(open(f"{AQUI}/partidos/{D['p']}.json")); B = json.load(open(f"{AQUI}/banco.json")); real = {"claude": P["uno"], "gpt": P["dos"]}; d = f"{REPO}/demo/truco/mundial/{cl}"
    sp.run([sys.executable, "-B", f"{AQUI}/../prueba4/guion_duelo.py"], check=True, capture_output=True, env=dict(os.environ, PARTIDO="m_" + cl, CARPETA_VOCES=f"mundial/{cl}")); L = json.load(open(f"{d}/lineas.json")); os.makedirs(f"{d}/voces", exist_ok=True); T, falta = {}, []; N = nuevas()
    for l in L:
        q = real.get(l["quien"], "narrador"); a = D.get("audio", {}).get(l["texto"], l["texto"]); x = B.get(q, {}).get(a); y = N.get("relator" if q == "narrador" else q, {}).get(a)
        if not l["texto"]: mudo(f"{d}/voces/{l['i']:02d}.wav"); T[l["i"]] = dict(quien=l["quien"], dur=1.2, palabras=[]); continue
        if y: open(f"{d}/voces/{l['i']:02d}.wav", "wb").write(open(y[0], "rb").read()); T[l["i"]] = dict(y[1], quien=l["quien"])
        elif x: open(f"{d}/voces/{l['i']:02d}.wav", "wb").write(git("show", f"{RAMA}:demo/truco/{x[0]}")); T[l["i"]] = dict(x[1], quien=l["quien"])
        else: falta.append((q, l["texto"]))
    json.dump(T, open(f"{d}/voces/tiempos.json", "w"), ensure_ascii=False, indent=1); return falta


if __name__ == "__main__":
    if sys.argv[1] == "indice": indice()
    elif sys.argv[1] == "buscar": B = json.load(open(f"{AQUI}/banco.json")); [print(t) for t in B.get(sys.argv[2], {}) if re.search(sys.argv[3], t, re.I)]
    else:
        for cl in sys.argv[2:]:
            f = voces(cl); print(cl, "faltan", len(f), "textos,", sum(len(t) for _, t in f), "letras"); [print("   ", q, "|", t) for q, t in f]
