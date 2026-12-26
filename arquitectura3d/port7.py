# port7.py CARPETA SALIDA.jpg : portada con lo que diga PORT=(cuadro, titulo, bajada) en conf.py
import sys
from playwright.sync_api import sync_playwright
d,out=sys.argv[1:3];sys.path.insert(0,d);import conf
q,h,t=conf.PORT
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);g=b.new_page(viewport={"width":1080,"height":1920});g.goto("file:///home/claude/arqtest/port.html")
    g.evaluate("a=>set(...a)",[f'{d}/base/{q:05d}.jpg',h,t]);g.wait_for_timeout(300);g.screenshot(path=out,type="jpeg",quality=94);b.close()
