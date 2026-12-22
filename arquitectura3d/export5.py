import json,lzma,time,pickle
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]);g=b.new_page(viewport={"width":720,"height":1280})
    g.on("pageerror",lambda e:print("ERR",e));g.goto("file:///home/claude/arqtest/index5.html");g.wait_for_function("window.OK");t0=time.time()
    sc=json.loads(g.evaluate("EXP.init()"));meta=g.evaluate("META()");N=round(3310);F=[]
    for a in range(0,N,60): F+=g.evaluate(f"Array.from({{length:{min(60,N-a)}}},(_,i)=>EXP.frame(TT(({a}+i)/30)))")
    b.close()
print(len(sc['O']),len(sc['G']),len(sc['M']),time.time()-t0,'cambios/cuadro',sum(len(f['c']) for f in F)/N)
raw=json.dumps({'sc':sc,'meta':meta,'F':F},separators=(',',':')).encode();print(len(raw)/1e6)
open('esc5.xz','wb').write(lzma.compress(raw,preset=3))
