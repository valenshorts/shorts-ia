import sys,subprocess,json,os
from playwright.sync_api import sync_playwright
d=sys.argv.pop(1);O=json.load(open(d+'/ov.json'));RW=O['RW'];R=O.get('FPS',30);N=round(O['D']*R)
def fr(q):
    t=q/R
    for a,b,c,d in RW:
        if a<=t<b: u=(t-a)/(b-a);q=min(N-1,round((c+(d-c)*u)*R));break
    while q>0 and any(a<=q/R<b for a,b,*_ in RW): q-=1
    return q
m=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);g=b.new_page(viewport={"width":1080,"height":1920});g.on("pageerror",lambda e:print("ERR",e));g.goto("file:///home/claude/arqtest/ov7.html#"+d);g.wait_for_function("window.OK")
    if m=='full':
        a,z=int(sys.argv[2]),min(N,int(sys.argv[3]));ff=subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -framerate {R} -c:v mjpeg -i - -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p {d}/w{a}.tmp.mp4".split(),stdin=subprocess.PIPE)
        for q in range(a,z): g.evaluate(f"seek({q/R},'{d}/base/{fr(q):05d}.jpg')");ff.stdin.write(g.screenshot(type="jpeg",quality=94))
        ff.stdin.close();ff.wait();os.rename(f"{d}/w{a}.tmp.mp4",f"{d}/w{a}.mp4")
    else:
        os.makedirs(d+'/cs',exist_ok=True);[os.remove(d+'/cs/'+f) for f in os.listdir(d+'/cs')]
        for i,x in enumerate(sys.argv[2:]): t,s=x.split('@');g.evaluate(f"seek({t},{json.dumps(s) if s else 'null'})");g.screenshot(path=f"{d}/cs/{i:02d}.jpg",type="jpeg",quality=90)
    b.close()
