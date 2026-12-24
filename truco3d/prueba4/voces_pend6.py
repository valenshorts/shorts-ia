"""24/12: voces nuevas por el conector de ElevenLabs (promo 50%), grabadas afuera del workflow.
  python3 voces_pend6.py lista   -> escribe voces_pendientes.json (solo lo que no está grabado con la misma voz y texto)
  python3 voces_pend6.py armar   -> toma los audios de CARPETA_AUD y las ya grabadas y arma demo/truco/$CARPETA_VOCES/voces"""
import json, os, re, subprocess, sys, unicodedata
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "demo", "truco")
CAR = os.environ.get("CARPETA_VOCES", "a6e_partido")
VIEJAS = ("a6c_partido", "a6b_partido")
SAL = "/mnt/project-files/truco/a6/voces_pendientes.json"
AUD = "/mnt/project-files/truco/a6/voces_a6e"
VOZ = {"gpt": ("QK4xDwo9ESPHA4JNUpX3", "Tomas - Argentina & Uruguaya"), "gemini": ("p7AwDmKvTdoHTBuueGvP", "Malena - Warm, Dynamic and Confident"),
       "deepseek": ("kulszILr6ees0ArU8miO", None), "qwen": ("9rvdnhrYoXoUt4igKpBw", "Mariana - Intimate and Assertive"),
       "mistral": ("KqSsYz0buWgkvSbaGn1n", None), "narrador": (None, "Agustín - Relaxed, Warm and Approachable"),
       "claude": (None, "Javier - Deep, Confident and Measured")}
lineas = json.load(open(f"{R}/{CAR}/lineas.json"))
hechas = {}
for d in VIEJAS:
    for l in json.load(open(f"{R}/{d}/lineas.json")):
        hechas.setdefault((l["quien"], l["texto"]), (d, l["i"]))
# 24/12 (Valentín): ningún "real envido" viejo se reusa
hechas = {k: v for k, v in hechas.items() if "real envido" not in k[1].lower()}

def slug(t):
    t = unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")[:40]

if __name__ == "__main__" and sys.argv[1] == "lista":
    out, ya = [], set()
    for l in lineas:
        k = (l["quien"], l["texto"])
        if k in hechas or k in ya:
            continue
        ya.add(k)
        vid, nom = VOZ[l["quien"]]
        out.append(dict(archivo=f"{l['quien']}__{slug(l['texto'])}.mp3", quien=l["quien"], texto=l["texto"], voice_id=vid, voz=nom,
                        modelo="eleven_v3" if "eal envido!" in l["texto"] or "Soplá" in l["texto"] else "eleven_v4",
                        ajustes=dict(stability=0.5, similarity_boost=0.75), formato="mp3_44100_128", letras=len(l["texto"])))
    assert len({x["archivo"] for x in out}) == len(out)
    json.dump(dict(total_letras=sum(x["letras"] for x in out), lineas_nuevas=len(out), dejar_audios_en=AUD,
                   tiempos="al lado de cada mp3, mismo nombre con .json: la alineación por letra (characters, character_start_times_seconds, character_end_times_seconds) tal cual la devuelve ElevenLabs",
                   notas=["una línea por pedido, sin juntar textos", "Claude y el narrador: buscar la voz de la librería por ese nombre exacto (la clave no dejó sumarlas, se usaron directo). Nunca la voz Valentin."],
                   lineas=out), open(SAL, "w"), ensure_ascii=False, indent=1)
    print(len(out), "líneas nuevas,", sum(x["letras"] for x in out), "letras")
