"""Puente para que un jugador de duelo.py juegue desde OTRA sesión de Claude, usando el repo como mensajero (lee con gh api, escribe con git push).

  mesa:     python3 silla_remota.py puente <clave> <rama_mesa> <rama_jugador> <partida>
            python3 silla_remota.py esperar <rama_jugador> <partida>      # hasta que la silla diga "listo" (con su modelo)
            python3 silla_remota.py buscar <partida> [segundos]           # busca la silla en TODAS las ramas claude/ y dice cuál usó
  silla:    python3 silla_remota.py listo <rama_jugador> <partida> <modelo>
  jugador:  python3 silla_remota.py ver   <rama_mesa> <rama_jugador> <partida>
            python3 silla_remota.py jugar <rama_mesa> <rama_jugador> <partida> <turno> "<jugada>" "<frase>" "<pensamiento>"

Por el repo solo viaja lo que ve ESE jugador (vivo/ve.json) y lo que contesta (vivo/juega.json).
"""
import base64, http.client, json, os, re, subprocess, sys, time
from pathlib import Path

REPO = "valenshorts/shorts-ia"
CLON = subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "--show-toplevel"], capture_output=True,
                      text=True).stdout.strip()          # solo para copiarle la dirección del remoto
BUZON = Path(os.environ.get("BUZON", "/tmp/truco_buzon"))
VE, JUEGA = "truco3d/ia/vivo/ve.json", "truco3d/ia/vivo/juega.json"


def gh(*a):
    return subprocess.run(["gh", "api", *a], capture_output=True, text=True)


def leer(rama, ruta):
    r = gh(f"repos/{REPO}/contents/{ruta}?ref={rama}")
    if r.returncode:
        if "404" not in r.stderr + r.stdout:
            print("aviso, lectura:", r.stderr.strip()[:200], file=sys.stderr, flush=True)
        return None, None
    d = json.loads(r.stdout)
    return json.loads(base64.b64decode(d["content"])), d["sha"]


def git(*a, entrada=None, env=None):
    r = subprocess.run(["git", "-C", str(BUZON), *a], capture_output=True, text=True, input=entrada,
                       env=dict(os.environ, **env) if env else None)
    if r.returncode:
        raise RuntimeError(f"git {a[0]}: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def traer(rama):
    """Deja en refs/buzon la punta de la rama (o de main si la rama todavía no existe)."""
    for r in (rama, "main"):
        try:
            git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", f"+refs/heads/{r}:refs/buzon")
            return
        except RuntimeError as e:
            if "couldn't find remote ref" not in str(e):
                raise
    raise SystemExit("no encontré la rama ni main")


def escribir(rama, ruta, dato, msg):
    """Commit de un solo archivo y push a la rama, desde un repo mínimo aparte (no toca la carpeta de trabajo)."""
    if not (BUZON / ".git").exists():
        # clon con toda la historia pero sin archivos; --missing-ok evita que write-tree los baje uno por uno
        url = subprocess.run(["git", "-C", CLON, "remote", "get-url", "origin"], capture_output=True, text=True, check=True).stdout.strip()
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--single-branch", "--branch", "main",
                        url, str(BUZON)], check=True)
        traer(rama)
    quien = {f"GIT_{x}_{y}": v for x in ("AUTHOR", "COMMITTER") for y, v in (("NAME", "Claude"), ("EMAIL", "noreply@anthropic.com"))}
    error = None
    for i in range(6):
        try:
            if i:
                traer(rama)
            blob = git("hash-object", "-w", "--stdin", entrada=json.dumps(dato, ensure_ascii=False, indent=1))
            git("read-tree", "refs/buzon")
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},{ruta}")
            c = git("commit-tree", git("write-tree", "--missing-ok"), "-p", "refs/buzon", "-m", msg, env=quien)
            git("push", "-q", "origin", f"{c}:refs/heads/{rama}")
            git("update-ref", "refs/buzon", c)
            return
        except RuntimeError as e:
            error = e
            time.sleep(2 * (i + 1))
    raise SystemExit(f"no pude escribir: {error}")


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
    from duelo import frase_mal
    legales = [l[2:] for l in d["texto"].split("Jugadas legales")[-1].splitlines() if l.startswith("- ")]
    if jugada not in legales:
        print("RECHAZADA: copiá la jugada exacta de la lista:\n" + "\n".join(legales))
        return
    mal = frase_mal(jugada, frase, pensamiento)
    if mal:
        print(f"FRASE RECHAZADA: {mal}. La jugada vale: mandala de nuevo con otra frase.")
        return
    escribir(rama_jug, JUEGA, dict(partida=partida, n=d["n"], jugada=jugada, frase=frase, pensamiento=pensamiento),
             f"Truco en vivo: jugada {d['n']}")
    ver(rama_mesa, rama_jug, partida, d["n"])


def listo(rama_jug, partida, modelo):
    escribir(rama_jug, JUEGA, dict(partida=partida, n=0, modelo=modelo), f"Truco en vivo: silla lista ({modelo})")
    print("Silla lista. Ahora corré `ver` y esperá el primer turno.")


def esperar(rama_jug, partida):
    limite = time.time() + 540
    while time.time() < limite:
        d = leer(rama_jug, JUEGA)[0]
        if d and d["partida"] == partida:
            print("LISTA", json.dumps(d, ensure_ascii=False))
            return
        time.sleep(6)
    print("todavía no")


def buscar(partida, segundos=0):
    """La sesión de la silla puede no poder subir a claude/silla-sonnet-56 y usar su propia rama: se miran todas."""
    limite = time.time() + float(segundos)
    while True:
        t = subprocess.run(["git", "-C", CLON, "ls-remote", "--heads", "origin", "claude/*"], capture_output=True, text=True)
        if t.returncode:
            raise SystemExit("no pude listar las ramas: " + t.stderr.strip()[-300:])
        ramas = [l.split("refs/heads/")[1] for l in t.stdout.splitlines() if "refs/heads/" in l]
        for r in ramas:
            d = leer(r, JUEGA)[0]
            if d and d.get("partida") == partida and d.get("n") == 0:
                print("LISTA" if d.get("modelo") == "claude-sonnet-5-6" else "MODELO EQUIVOCADO", r, json.dumps(d, ensure_ascii=False))
                return
        if time.time() >= limite:
            print("todavía no;", len(ramas), "ramas claude/ miradas")
            return
        time.sleep(8)


if __name__ == "__main__":
    {"buscar": buscar, "puente": puente, "ver": ver, "jugar": jugar, "listo": listo, "esperar": esperar}[sys.argv[1]](*sys.argv[2:])
