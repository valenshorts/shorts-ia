import json,lzma,time,sys
d=sys.argv[1]
from fps import fps
R=fps(d)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"]);g=b.new_page(viewport={"width":720,"height":1280})
    g.on("pageerror",lambda e:print("ERR",e));g.goto("file:///home/claude/arqtest/"+d+"/index.html");g.wait_for_function("window.OK");t0=time.time()
    sc=json.loads(g.evaluate("EXP.init()"));g.evaluate("seek(1)");sc=json.loads(g.evaluate("EXP.init()"));meta=g.evaluate("META()");N=round(meta["DUR"]*R);meta["FPS"]=R;F=[]
    for a in range(0,N,60): F+=g.evaluate(f"Array.from({{length:{min(60,N-a)}}},(_,i)=>EXP.frame(TT(({a}+i)/{R})))")
    b.close()
print(len(sc['O']),len(sc['G']),len(sc['M']),time.time()-t0,'cambios/cuadro',sum(len(f['c']) for f in F)/N)
raw=json.dumps({'sc':sc,'meta':meta,'F':F},separators=(',',':')).encode();print(len(raw)/1e6)
open(d+'/esc.xz','wb').write(lzma.compress(raw,preset=3))
