"""Hace un video de truco 3D de punta a punta (Claude vs ChatGPT u otros). Ver truco3d/README.md.

Uso (desde la raíz del repo):
  python3 truco3d/hacer.py truco3d/guiones/<base>.json voces     # sube lineas.json, lanza el workflow, espera y baja los wav
  python3 truco3d/hacer.py truco3d/guiones/<base>.json render    # instala bpy si falta y renderiza (saltea lo ya hecho)
  python3 truco3d/hacer.py truco3d/guiones/<base>.json prueba    # montaje rápido + hoja de control (control/hoja.jpg)
  python3 truco3d/hacer.py truco3d/guiones/<base>.json final     # montaje en calidad del canal (CRF 16 slow)
  python3 truco3d/hacer.py truco3d/guiones/<base>.json todo      # voces + render + prueba
Trabaja en /home/claude/truco3d_trabajo/<base>/ (renders, voces, control, mp4).
"""
import json, os, subprocess, sys, time, glob, shutil

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = os.path.join(REPO, "truco3d")
GUION = os.path.abspath(sys.argv[1])
PASO = sys.argv[2] if len(sys.argv) > 2 else "todo"
G = json.load(open(GUION))
BASE = G["base"]
SANTI = G.get("estilo_video") == "santi"      # 15/12: primera persona, cámara quieta (santi_plan.py)
TR = f"{os.environ.get('TRUCO_TRABAJO', '/home/claude/truco3d_trabajo')}/{BASE}"
REND, VOC = f"{TR}/renders", f"{TR}/voces"
os.makedirs(REND, exist_ok=True)

def sh(*c, **kw):
    print("$", " ".join(map(str, c)), flush=True)
    return subprocess.run(list(map(str, c)), check=True, **kw)

def voces():
    sh("git", "-C", REPO, "pull", "-q", "--rebase", "--autostash")       # primero traer lo nuevo, después escribir
    carpeta = f"demo/truco/{BASE}"
    os.makedirs(f"{REPO}/{carpeta}", exist_ok=True)
    lineas = [{"i": i, "quien": e["quien"], "texto": e["texto"]} for i, e in enumerate(G["eventos"]) if "texto" in e]
    json.dump(lineas, open(f"{REPO}/{carpeta}/lineas.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(lineas)} líneas, {sum(len(l['texto']) for l in lineas)} caracteres (~créditos de ElevenLabs)")
    sh("git", "-C", REPO, "add", f"{carpeta}/lineas.json")
    subprocess.run(["git", "-C", REPO, "commit", "-qm", f"Truco 3D: líneas de {BASE}"])
    sh("git", "-C", REPO, "-c", "push.negotiate=true", "push", "-q", "origin", "main")
    antes = subprocess.run(["gh", "run", "list", "-w", "voces_truco.yml", "-L", "1", "--json", "databaseId", "-q", ".[0].databaseId"],
                           cwd=REPO, capture_output=True, text=True).stdout.strip()
    time.sleep(3)
    sh("gh", "api", "-X", "POST", "repos/valenshorts/shorts-ia/actions/workflows/voces_truco.yml/dispatches",
       "-f", "ref=main", "-f", f"inputs[carpeta]={carpeta}", "-f", f"inputs[voz_gpt]={G.get('voz_gpt', 'nPczCjzI2devNBz1zQrb')}",
       "-f", f"inputs[estabilidad]={G.get('estabilidad', 0.5)}", cwd=REPO)
    for _ in range(90):
        time.sleep(10)
        r = subprocess.run(["gh", "run", "list", "-w", "voces_truco.yml", "-L", "1", "--json", "databaseId,status,conclusion"],
                           cwd=REPO, capture_output=True, text=True).stdout
        j = json.loads(r or "[]")
        if j and str(j[0]["databaseId"]) != antes and j[0]["status"] == "completed":
            if j[0]["conclusion"] != "success":
                sys.exit(f"el workflow de voces falló: gh run view {j[0]['databaseId']} --log-failed")
            break
    else:
        sys.exit("el workflow de voces no terminó en 15 min")
    sh("git", "-C", REPO, "pull", "-q", "--rebase", "--autostash")
    shutil.rmtree(VOC, ignore_errors=True)
    shutil.copytree(f"{REPO}/{carpeta}/voces", VOC)
    t = json.load(open(f"{VOC}/tiempos.json"))
    print(f"voces listas: {len(t)} líneas, {sum(v['dur'] for v in t.values()):.1f} s de diálogo")

def render():
    try:
        import bpy  # noqa
    except ImportError:
        sh(sys.executable, "-m", "pip", "install", "-q", "bpy", "--break-system-packages")
    sh(sys.executable, f"{K}/{'trabajos_santi.py' if SANTI else 'trabajos.py'}", GUION, REND, TR)
    env = dict(os.environ, GUION=GUION)
    resol = (("trab_alta.json", ("960", "540", "14")), ("trab_baja.json", ("768", "432", "7"))) if G.get("formato") == "h" else \
            (("trab_alta.json", ("540", "960", "14")), ("trab_baja.json", ("432", "768", "7")))
    if G.get("render"):        # p. ej. {"alta": [1920, 1080, 32], "baja": [1920, 1080, 12]}: render nativo 1080
        resol = (("trab_alta.json", tuple(map(str, G["render"]["alta"]))), ("trab_baja.json", tuple(map(str, G["render"]["baja"]))))
    if os.environ.get("TRUCO_RES"):   # prueba rápida: "480,270,4"
        r = tuple(os.environ["TRUCO_RES"].split(","))
        resol = (("trab_alta.json", r), ("trab_baja.json", r))
    for nombre, res in resol:
        tr = [x for x in json.load(open(f"{TR}/{nombre}")) if not os.path.exists(x["out"])]
        if os.environ.get("SHARD"):       # "k/n": este job renderiza solo uno de cada n cuadros (render repartido)
            k, n = map(int, os.environ["SHARD"].split("/"))
            tr = tr[k::n]
        if not tr:
            continue
        json.dump(tr, open(f"{TR}/_pend.json", "w"))
        print(f"renderizando {len(tr)} ({nombre})…", flush=True)
        sh(sys.executable, f"{K}/escena.py", f"{TR}/_pend.json", f"{K}/cartas", *res, env=env,
           stdout=open(f"{TR}/render.log", "a"), stderr=subprocess.STDOUT)
    if os.environ.get("CU_DIR"):          # partido: traer los planos compartidos a la carpeta de esta mano
        for f in glob.glob(os.environ["CU_DIR"] + "/*.png"):
            dst = os.path.join(REND, os.path.basename(f))
            if not os.path.exists(dst):
                os.symlink(f, dst)
    print("renders:", len(glob.glob(f"{REND}/*.png")))

def montar(final):
    env = dict(os.environ, GUION=GUION, TRABAJO=TR, RENDERS=REND, CARTAS=f"{K}/cartas",
               PRESET="slow" if final else "veryfast", CRF="16" if final else "20")
    salida = f"{TR}/{BASE}{'' if final else '_prueba'}.mp4"
    shutil.rmtree(f"{TR}/control", ignore_errors=True)
    script = "montaje_santi.py" if SANTI else "montaje_h.py" if G.get("formato") == "h" else "montaje.py"
    sh(sys.executable, f"{K}/{script}", salida, VOC if os.path.exists(f"{VOC}/tiempos.json") else "", env=env)
    from PIL import Image
    fs = sorted(glob.glob(f"{TR}/control/*.jpg"))
    tw, th = (320, 180) if G.get("formato") == "h" else (180, 320)
    ims = [Image.open(f).resize((tw, th)) for f in fs]
    cols = 6 if G.get("formato") == "h" else 10
    hoja = Image.new("RGB", (tw * cols, th * ((len(ims) + cols - 1) // cols)))
    for i, im in enumerate(ims):
        hoja.paste(im, ((i % cols) * tw, (i // cols) * th))
    hoja.save(f"{TR}/control/hoja.jpg")
    print("video:", salida, "· hoja:", f"{TR}/control/hoja.jpg")

if PASO in ("voces", "todo"):
    voces()
if PASO in ("render", "todo"):
    render()
if PASO in ("prueba", "todo"):
    montar(False)
if PASO == "final":
    montar(True)
