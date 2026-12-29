"""Video de un partido completo: una mano por guion (truco3d/guiones/<partido>/mNN.json) y al final un mp4 largo.

Uso (desde la raíz del repo):
  python3 truco3d/partido_video.py <partido> voces     # TODAS las líneas en una sola corrida del workflow, y se reparten
  python3 truco3d/partido_video.py <partido> render    # renderiza mano por mano (primeros planos compartidos en <partido>_cu)
  python3 truco3d/partido_video.py <partido> montaje   # un mp4 por mano (cada uno sirve como Short) + el largo
  python3 truco3d/partido_video.py <partido> miniatura [ID] ["LÍNEA 1" "LÍNEA 2"]   # miniatura del largo para la cola
                                     # del canal (canal/miniaturas/<ID>.jpg; subir.py la carga sola). Va también en "todo".
  python3 truco3d/partido_video.py <partido> todo
Trabaja en /home/claude/truco3d_trabajo/<base de cada mano>/ y deja el largo en /home/claude/truco3d_trabajo/<partido>_completo.mp4.
"""
import glob, json, os, shutil, subprocess, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PART, PASO = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "todo")
GUIONES = sorted(glob.glob(f"{REPO}/truco3d/guiones/{PART}/m*.json"))
TRB = os.environ.get("TRUCO_TRABAJO", "/home/claude/truco3d_trabajo")
CU = f"{TRB}/{PART}_cu"
os.makedirs(CU, exist_ok=True)

def sh(*c, **kw):
    print("$", " ".join(map(str, c)), flush=True)
    return subprocess.run(list(map(str, c)), check=True, **kw)

def voces():
    # 15/12: antes de gastar voces, el puntaje tiene que cerrar (falta envido, marcadores dichos, pensamientos)
    sh(sys.executable, f"{REPO}/truco3d/revisar_puntos.py", f"{REPO}/truco3d/guiones/{PART}")
    sh("git", "-C", REPO, "pull", "-q", "--rebase", "--autostash")       # primero traer lo nuevo, después escribir
    carpeta = f"demo/truco/{PART}"
    os.makedirs(f"{REPO}/{carpeta}", exist_ok=True)
    lineas = []
    G0 = json.load(open(GUIONES[0]))
    for gi, g in enumerate(GUIONES, 1):
        G = json.load(open(g))
        # clave = mano*1000 + i; los pensamientos con voz van en i+300 (antes de la línea) e i+600 (después)
        for i, e in enumerate(G["eventos"]):
            i = e.get("idx", i)      # 16/12: clave fija (ver santi_plan)
            if "texto" in e:
                lineas.append({"i": gi * 1000 + i, "quien": e["quien"], "texto": e["texto"]})
            if G.get("formato") == "h":
                for off, k in ((300, "pensamiento_antes"), (600, "pensamiento")):
                    if e.get(k):
                        lineas.append({"i": gi * 1000 + off + i, "quien": e["quien"], "texto": e[k][0].upper() + e[k][1:]})
    json.dump(lineas, open(f"{REPO}/{carpeta}/lineas.json", "w"), ensure_ascii=False, indent=1)
    print(f"{len(lineas)} líneas, {sum(len(l['texto']) for l in lineas)} caracteres")
    sh("git", "-C", REPO, "add", f"{carpeta}/lineas.json")
    subprocess.run(["git", "-C", REPO, "commit", "-qm", f"Truco 3D: líneas de {PART}"])
    sh("git", "-C", REPO, "-c", "push.negotiate=true", "push", "-q", "origin", "main")
    antes = subprocess.run(["gh", "run", "list", "-w", "voces_truco.yml", "-L", "1", "--json", "databaseId", "-q", ".[0].databaseId"],
                           cwd=REPO, capture_output=True, text=True).stdout.strip()
    time.sleep(3)
    sh("gh", "api", "-X", "POST", "repos/valenshorts/shorts-ia/actions/workflows/voces_truco.yml/dispatches",
       "-f", "ref=main", "-f", f"inputs[carpeta]={carpeta}", "-f", "inputs[voz_gpt]=argentina",
       "-f", f"inputs[voz_narrador]={G0.get('voz_narrador', '')}",
       "-f", f"inputs[estabilidad]={json.load(open(GUIONES[0])).get('estabilidad', 0.35)}", cwd=REPO)
    for _ in range(150):
        time.sleep(10)
        j = json.loads(subprocess.run(["gh", "run", "list", "-w", "voces_truco.yml", "-L", "1", "--json", "databaseId,status,conclusion"],
                                      cwd=REPO, capture_output=True, text=True).stdout or "[]")
        if j and str(j[0]["databaseId"]) != antes and j[0]["status"] == "completed":
            if j[0]["conclusion"] != "success":
                sys.exit(f"falló el workflow de voces: gh run view {j[0]['databaseId']} --log-failed")
            break
    else:
        sys.exit("el workflow de voces no terminó en 25 min")
    sh("git", "-C", REPO, "pull", "-q", "--rebase", "--autostash")
    repartir()

def repartir():
    """Reparte las voces ya generadas (demo/truco/<partido>/voces) en la carpeta de trabajo de cada mano."""
    carpeta = f"demo/truco/{PART}"
    t = json.load(open(f"{REPO}/{carpeta}/voces/tiempos.json"))
    for gi, g in enumerate(GUIONES, 1):
        base = json.load(open(g))["base"]
        dst = f"{TRB}/{base}/voces"
        shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst)
        mio = {}
        for k, v in t.items():
            if int(k) // 1000 == gi:
                i = int(k) % 1000
                shutil.copy(f"{REPO}/{carpeta}/voces/{int(k):02d}.wav", f"{dst}/{i:02d}.wav")
                mio[str(i)] = v
        json.dump(mio, open(f"{dst}/tiempos.json", "w"), ensure_ascii=False)
        print(f"{base}: {len(mio)} voces")

def render():
    env = dict(os.environ, CU_DIR=CU)
    for g in GUIONES:
        sh(sys.executable, f"{REPO}/truco3d/hacer.py", g, "render", env=env)

def montaje():
    final = os.environ.get("CALIDAD", "final") == "final"
    partes = []
    for g in GUIONES:
        base = json.load(open(g))["base"]
        sh(sys.executable, f"{REPO}/truco3d/hacer.py", g, "final" if final else "prueba")
        partes.append(f"{TRB}/{base}/{base}{'' if final else '_prueba'}.mp4")
    lista = f"{TRB}/{PART}_lista.txt"
    open(lista, "w").write("".join(f"file '{p}'\n" for p in partes))
    salida = f"{TRB}/{PART}_completo{'' if final else '_prueba'}.mp4"
    sh("ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", "-movflags", "+faststart", salida)
    print("LARGO:", salida)

if PASO in ("voces", "todo"):
    voces()
if PASO == "repartir":
    repartir()
if PASO in ("render", "todo"):
    render()
if PASO in ("montaje", "todo"):
    montaje()
if PASO in ("miniatura", "todo"):
    sys.path.insert(0, f"{REPO}/truco3d/canal/marca")
    from largo import para_cola
    ult = json.load(open(GUIONES[-1]))
    vid = sys.argv[3] if len(sys.argv) > 3 else PART.upper()
    l1 = sys.argv[4] if len(sys.argv) > 4 else f"A {ult.get('a_cuantos', 30)} PUNTOS"
    l2 = sys.argv[5] if len(sys.argv) > 5 else "¿QUIÉN GANA?"
    print("miniatura:", para_cola(vid, GUIONES[-1], l1, l2))
