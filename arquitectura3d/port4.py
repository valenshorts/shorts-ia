import os
from playwright.sync_api import sync_playwright
os.makedirs('publicar',exist_ok=True)
L=[('4_portada_escalera','v4/base/00115.jpg','La escalera que te comió el living','Y las tres formas de correrla del medio'),('4b','v4/base/00360.jpg','La escalera que te comió el living','Y las tres formas de correrla del medio')]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);g=b.new_page(viewport={"width":1080,"height":1920});g.goto("file:///home/claude/arqtest/port.html")
    for n,s,h,t in L: g.evaluate("a=>set(...a)",[s,h,t]);g.wait_for_timeout(300);g.screenshot(path=f"publicar/{n}.jpg",type="jpeg",quality=94)
    b.close()
