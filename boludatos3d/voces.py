"""Voces de los videos de boludatos3d con el workflow voces_truco.yml (una línea por pedido).
Uso: python3 boludatos3d/voces.py <base> [<base> …]  → deja las voces en /home/claude/b3d_trabajo/<base>/voces/"""
import json, os, shutil, subprocess, sys, time
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def sh(*c):
    print("$", " ".join(c), flush=True); subprocess.run(c, check=True, cwd=REPO)
def ultimo():
    r = subprocess.run(["gh", "run", "list", "-w", "voces_truco.yml", "-L", "1", "--json", "databaseId,status,conclusion"],
                       cwd=REPO, capture_output=True, text=True).stdout
    j = json.loads(r or "[]"); return j[0] if j else {}
for base in sys.argv[1:]:
    carpeta = f"demo/b3d/{base}"
    antes = ultimo().get("databaseId")
    sh("gh", "api", "-X", "POST", "repos/valenshorts/shorts-ia/actions/workflows/voces_truco.yml/dispatches",
       "-f", "ref=main", "-f", f"inputs[carpeta]={carpeta}", "-f", f"inputs[voz_gpt]={json.load(open(f'{REPO}/boludatos3d/guiones/{base}.json')).get('voz_gpt', 'argentina')}",
       "-f", f"inputs[estabilidad]={json.load(open(f'{REPO}/boludatos3d/guiones/{base}.json')).get('estabilidad', 0.5)}")
    for _ in range(120):
        time.sleep(10)
        u = ultimo()
        if u.get("databaseId") != antes and u.get("status") == "completed":
            if u["conclusion"] != "success":
                sys.exit(f"falló: gh run view {u['databaseId']} --log-failed")
            break
    sh("git", "pull", "-q", "--rebase", "--autostash")
    dst = f"/home/claude/b3d_trabajo/{base}/voces"
    shutil.rmtree(dst, ignore_errors=True); shutil.copytree(f"{REPO}/{carpeta}/voces", dst)
    print(base, "voces listas", flush=True)
