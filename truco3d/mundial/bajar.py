"""Baja las tandas grabadas con el conector y comprueba que cada una tenga el texto justo y la voz de su personaje (voz_de_cada_uno.json).
  python3 bajar.py guion_epN <carpeta de salida> <respuesta de creative_get_flow_run_status>.json [...]"""
import json, os, sys, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); EP, SAL, *RES = sys.argv[1:]; os.makedirs(SAL, exist_ok=True)
T = json.load(open(f"{AQUI}/voces_{EP}.json")); V = json.load(open(f"{AQUI}/voz_de_cada_uno.json")); M = {}
for r in RES:
    for m in (m for m in json.load(open(r))["media"] if m.get("words")): M.setdefault((m["voice"]["voice_id"], " ".join(m["prompt"].split())), []).append(m)
mal = 0
for k, v in T.items():
    c = M.get((V[v["voz"]], " ".join(v["texto"].split())))
    if not c: mal += 1; print("FALTA o tiene otra voz:", k); continue
    if not os.path.exists(f"{SAL}/{k}.mp3"): open(f"{SAL}/{k}.mp3", "wb").write(urllib.request.urlopen(c[0]["url"], timeout=60).read())
    json.dump(dict(words=c[0]["words"], voz=c[0]["voice"], id=c[0]["generation_id"]), open(f"{SAL}/{k}.json", "w"), ensure_ascii=False); print("OK", k, c[0]["voice"]["name"], c[0]["duration_secs"], "s")
sys.exit(bool(mal))
