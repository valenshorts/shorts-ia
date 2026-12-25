#!/usr/bin/env python3
"""Solo lee: vistas, alcance, me gusta y comentarios de los Reels de Proyecto Truco. No renueva ni guarda tokens."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from instagram import API, DONE, http, token

done = json.loads(DONE.read_text(encoding="utf-8"))
tok = token({"_token_renovado": "9999-12-31"})   # fecha futura: nunca renueva desde acá
if not tok:
    sys.exit("sin token de Instagram")


def pedir(ruta):
    try:
        return http(f"{API}/{ruta}&access_token={tok}")
    except Exception as e:
        return {"error": str(e).replace(tok, "***")}


def leer(k):
    i = done[k]["ig_id"]
    m = pedir(f"{i}?fields=like_count,comments_count,permalink,timestamp")
    s = pedir(f"{i}/insights?metric=views,reach,saved,shares,ig_reels_avg_watch_time")
    s = {x["name"]: x["values"][0]["value"] for x in s["data"]} if "data" in s else s
    return k, m, s


print("CUENTA", json.dumps(pedir("me?fields=username,followers_count,media_count")))
with ThreadPoolExecutor(6) as ex:
    for k, m, s in ex.map(leer, [k for k in done if not k.startswith("_")]):
        print(k, json.dumps({**m, **s}, ensure_ascii=False))
