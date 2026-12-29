"""Silla de Gemini en una mesa de duelo.py, por la capa gratis de Google AI Studio.

  python3 silla_gemini.py probar     lista los modelos y prueba una pregunta corta con cada candidato (MODELOS="a,b")
  python3 silla_gemini.py jugar      juega PARTIDA con MODELO hasta el final, leyendo RAMA_MESA y escribiendo en RAMA_SILLA

Nunca juega nadie por Gemini: si no hay cupo o la respuesta no sirve, se espera y se le vuelve a preguntar.
"""
import json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
URL = "https://generativelanguage.googleapis.com/v1beta"
CLAVE = os.environ["GEMINI_API_KEY"].strip()
CAMPOS = ("jugada", "frase", "pensamiento")
ESQUEMA = {"type": "OBJECT", "required": list(CAMPOS), "properties": {c: {"type": "STRING"} for c in CAMPOS}}


def api(ruta, datos=None):
    r = urllib.request.Request(f"{URL}/{ruta}", data=json.dumps(datos).encode() if datos else None,
                               headers={"x-goog-api-key": CLAVE, "Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=75).read())


def preguntar(modelo, sistema, texto):
    r = api(f"models/{modelo}:generateContent", {
        "systemInstruction": {"parts": [{"text": sistema}]}, "contents": [{"role": "user", "parts": [{"text": texto}]}],
        "generationConfig": {"responseMimeType": "application/json", "responseSchema": ESQUEMA, **({"thinkingConfig": {"thinkingLevel": os.environ["PIENSA"]}} if os.environ.get("PIENSA") else {})}})
    d = json.loads("".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"] if not p.get("thought")))
    return {c: str(d.get(c, "")).strip() for c in CAMPOS}


def error(e):
    return f"{e.code} {re.sub(r'\s+', ' ', e.read().decode(errors='replace'))[:1500]}" if isinstance(e, urllib.error.HTTPError) else repr(e)[:300]


def probar():
    hay = [m["name"].split("/")[-1] for m in api("models?pageSize=300")["models"] if "generateContent" in m.get("supportedGenerationMethods", [])]
    print("modelos:", ", ".join(hay))
    for m in os.environ["MODELOS"].split(","):
        if m not in hay: print("NO ESTÁ", m); continue
        try: t = time.time(); print("OK", m, preguntar(m, "Contestá en JSON.", 'jugada="tirar", frase="hola", pensamiento="nada"'), f"{time.time() - t:.1f} s")
        except Exception as e: print("FALLA", m, error(e))
        time.sleep(3)


def jugar():
    import silla_remota as S
    from duelo import frase_mal
    modelo, partida, mesa, silla = (os.environ[x] for x in ("MODELO", "PARTIDA", "RAMA_MESA", "RAMA_SILLA"))
    sistema = subprocess.run([sys.executable, str(AQUI / "duelo.py"), "--uno", os.environ["UNO"], "--dos", os.environ["DOS"], "reglas", "dos"],
                             capture_output=True, text=True, check=True).stdout
    sistema += '\n\nContestá SOLO un JSON con "jugada" (copiada EXACTA de la lista), "frase" (puede ir vacía) y "pensamiento".'
    hecho, historia = 0, []
    d = S.leer(silla, S.JUEGA)[0]
    if d and d.get("partida") == partida: hecho, historia = d["n"], d.get("historia", [])             # la corrida se cortó: sigue donde estaba
    else: S.listo(silla, partida, modelo)
    pausa = 5
    while True:
        v = S.leer(mesa, S.VE)[0]
        if not v or v["partida"] != partida or v["n"] <= hecho: time.sleep(3); continue
        if v["texto"].startswith("FIN"): print(v["texto"]); return
        legales = [l[2:] for l in v["texto"].split("Jugadas legales")[-1].splitlines() if l.startswith("- ")]
        base = "Lo que pasó antes en este partido, visto desde tu silla:\n" + "\n".join(historia[-12:]) + "\n\n" + v["texto"]
        aviso = ""
        while True:
            try: r = preguntar(modelo, sistema, base + aviso)
            except Exception as e:
                error2 = error(e); print("espera", pausa, error2, flush=True)
                if pausa == 80: S.escribir(silla, "truco3d/ia/vivo/silla_espera.json", dict(partida=partida, n=v["n"], error=error2), "Truco en vivo: Gemini sin cupo, espera")
                time.sleep(pausa)
                pausa = min(900, pausa * 2) if error2.startswith("429") else 8          # sin cupo se espera largo; saturado (503) o colgado, se insiste
                continue
            pausa = 5
            mal = "la jugada no es una de la lista, copiala exacta" if r["jugada"] not in legales else frase_mal(r["jugada"], r["frase"], r["pensamiento"])
            if not mal: break
            print("rechazada:", mal); aviso = f"\n\nTu respuesta anterior fue {json.dumps(r, ensure_ascii=False)} y la mesa la rechazó: {mal}. Mandala de nuevo."
            time.sleep(4)
        historia.append(f"- turno {v['n']}: jugaste «{r['jugada']}», dijiste «{r['frase']}»")
        S.escribir(silla, S.JUEGA, dict(partida=partida, n=v["n"], modelo=modelo, historia=historia, **r), f"Truco en vivo: jugada {v['n']}")
        hecho = v["n"]; print("turno", hecho, "contestado", flush=True)
        time.sleep(4)


if __name__ == "__main__": {"probar": probar, "jugar": jugar}[sys.argv[1]]()
