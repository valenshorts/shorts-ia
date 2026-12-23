# hoja.py CARPETA t1 t2 ... : cuadros rapidos en three.js para mirar encuadres
import sys
from playwright.sync_api import sync_playwright
d=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]);g=b.new_page(viewport={"width":720,"height":1280});g.on("pageerror",lambda e:print("ERR",e));g.on("console",lambda m:print("C",m.text[:200]) if m.type=='error' else None)
    g.goto(f"file:///home/claude/arqtest/{d}/index.html");g.wait_for_function("window.OK",timeout=60000);T=[float(x) for x in sys.argv[2:]] or g.evaluate("META&&0||[]")
    for i,t in enumerate(T): g.evaluate(f"seek({t})");g.screenshot(path=f"/tmp/h{i:02d}.jpg",type="jpeg",quality=85)
    print(g.evaluate("window.DUR"));b.close()
