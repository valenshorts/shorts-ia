import os
from playwright.sync_api import sync_playwright
os.makedirs('publicar',exist_ok=True)
L=[('1_portada_ventanal','v3/base/00130.jpg','El ventanal al oeste','Por qué el living se cocina a las seis de la tarde'),('2_portada_pasillo','v1/base/01400.jpg','El pasillo que no usa nadie','45 m² de terreno para que pase el gato'),('3_portada_9_errores','base/00901.jpg','9 errores','al diseñar tu casa, y cómo se corrigen')]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);g=b.new_page(viewport={"width":1080,"height":1920});g.goto("file:///home/claude/arqtest/port.html")
    for n,s,h,t in L: g.evaluate("a=>set(...a)",[s,h,t]);g.wait_for_timeout(300);g.screenshot(path=f"publicar/{n}.jpg",type="jpeg",quality=94)
    b.close()
