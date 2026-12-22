"""Puente para que un jugador de duelo.py juegue desde OTRA sesión de Claude, usando el repo como mensajero (gh api).

  mesa:     python3 silla_remota.py puente <clave> <rama_mesa> <rama_jugador> <partida>
  jugador:  python3 silla_remota.py ver   <rama_mesa> <rama_jugador> <partida>
            python3 silla_remota.py jugar <rama_mesa> <rama_jugador> <partida> <turno> "<jugada>" "<frase>" "<pensamiento>"

Por el repo solo viaja lo que ve ESE jugador (vivo/ve.json) y lo que contesta (vivo/juega.json).
"""
import base64, http.client, json, re, subprocess, sys, time

REPO = "valenshorts/shorts-ia"
VE, JUEGA = "truco3d/ia/vivo/ve.json", "truco3d/ia/vivo/juega.json"


def gh(*a, cuerpo=None):
    return subprocess.run(["gh", "api", *a] + (["--input", "-"] if cuerpo else []), capture_output=True, text=True,
                          input=json.dumps(cuerpo) if cuerpo else None)


def leer(rama, ruta):
    r = gh(f"repos/{REPO}/contents/{ruta}?ref={rama}")
    if r.returncode:
        if "404" not in r.stderr + r.stdout:
            print("aviso, lectura:", r.stderr.strip()[:200], file=sys.stderr, flush=True)
        return None, None
    d = json.loads(r.stdout)
    return json.loads(base64.b64decode(d["content"])), d["sha"]


def escribir(rama, ruta, dato, msg):
    for i in range(6):
        sha = leer(rama, ruta)[1]
        c = dict(message=msg, branch=rama, content=base64.b64encode(json.dumps(dato, ensure_ascii=False, indent=1).encode()).decode())
        r = gh("-X", "PUT", f"repos/{REPO}/contents/{ruta}", cuerpo=dict(c, sha=sha) if sha else c)
        if r.returncode == 0:
            return
        if "Branch" in r.stdout and "not found" in r.stdout:
            base = json.loads(gh(f"repos/{REPO}/git/ref/heads/main").stdout)["object"]["sha"]
            gh("-X", "POST", f"repos/{REPO}/git/refs", cuerpo=dict(ref=f"refs/heads/{rama}", sha=base))
        time.sleep(2 * (i + 1))
    raise SystemExit("no pude escribir: " + (r.stdout + r.stderr)[:400])


def mesa(**d):
    c = http.client.HTTPConnection("127.0.0.1", 8765, timeout=120)
    c.request("POST", "/", json.dumps(d).encode())
    return c.getresponse().read().decode()


def puente(clave, rama_mesa, rama_jug, partida):
    n, t = 0, mesa(clave=clave)
    while True:
        if t.startswith("TODAV"):
            t = mesa(clave=clave)
            continue
        n += 1
        fin = t.startswith("FIN")
        escribir(rama_mesa, VE, dict(partida=partida, n=n, texto=t), f"Truco en vivo: vista {n}")
        if fin:
            print("fin", flush=True)
            return
        while True:
            d = leer(rama_jug, JUEGA)[0]
            if d and d["partida"] == partida and d["n"] == n:
                break
            time.sleep(3)
        print(f"turno {n} contestado", flush=True)
        t = mesa(clave=clave, turno=int(re.search(r"TURNO (\d+)", t)[1]), jugada=d["jugada"], frase=d["frase"], pensamiento=d["pensamiento"])


def ver(rama_mesa, rama_jug, partida, despues_de=0):
    limite = time.time() + 95
    while time.time() < limite:
        d = leer(rama_mesa, VE)[0]
        if d and d["partida"] == partida and d["n"] > despues_de:
            h = leer(rama_jug, JUEGA)[0] or {}
            if d["texto"].startswith("FIN") or h.get("partida") != partida or h["n"] < d["n"]:
                print(d["texto"])
                return
        time.sleep(3)
    print("TODAVÍA NO TE TOCA. Volvé a correr el comando `ver`.")


def jugar(rama_mesa, rama_jug, partida, turno, jugada, frase, pensamiento):
    d = leer(rama_mesa, VE)[0]
    if f"TURNO {turno}\n" not in d["texto"]:
        print("RECHAZADA: ese no es el turno actual. Corré `ver`.")
        return
    legales = [l[2:] for l in d["texto"].split("Jugadas legales")[-1].splitlines() if l.startswith("- ")]
    if jugada not in legales:
        print("RECHAZADA: copiá la jugada exacta de la lista:\n" + "\n".join(legales))
        return
    escribir(rama_jug, JUEGA, dict(partida=partida, n=d["n"], jugada=jugada, frase=frase, pensamiento=pensamiento),
             f"Truco en vivo: jugada {d['n']}")
    ver(rama_mesa, rama_jug, partida, d["n"])


if __name__ == "__main__":
    {"puente": puente, "ver": ver, "jugar": jugar}[sys.argv[1]](*sys.argv[2:])
