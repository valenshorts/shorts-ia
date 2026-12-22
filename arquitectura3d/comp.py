import sys,subprocess,json,os
from playwright.sync_api import sync_playwright
O=json.load(open('ov.json'));RW=O['RW'];N=round(O['D']*30)
def fr(q):
    t=q/30
    for a,b,c,d in RW:
        if a<=t<b: u=(t-a)/(b-a);q=min(N-1,round((c+(d-c)*u)*30));break
    while q>0 and any(a<=q/30<b for a,b,*_ in RW): q-=1
    return q
m=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);g=b.new_page(viewport={"width":1080,"height":1920});g.on("pageerror",lambda e:print("ERR",e));g.goto("file:///home/claude/arqtest/ov.html");g.wait_for_function("window.OK")
    if m=='full':
        a,z=int(sys.argv[2]),min(N,int(sys.argv[3]));ff=subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 14 -preset veryfast -pix_fmt yuv420p w{a}.tmp.mp4".split(),stdin=subprocess.PIPE)
        for q in range(a,z): g.evaluate(f"seek({q/30},'base/{fr(q)+1:05d}.jpg')");ff.stdin.write(g.screenshot(type="jpeg",quality=94))
        ff.stdin.close();ff.wait();os.rename(f"w{a}.tmp.mp4",f"w{a}.mp4")
    else:
        os.makedirs('cs',exist_ok=True);[os.remove('cs/'+f) for f in os.listdir('cs')]
        for i,x in enumerate(sys.argv[2:]): t,s=x.split('@');g.evaluate(f"seek({t},{json.dumps(s) if s else 'null'})");g.screenshot(path=f"cs/{i:02d}.jpg",type="jpeg",quality=90)
    b.close()
