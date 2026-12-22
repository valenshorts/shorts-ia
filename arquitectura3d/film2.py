import sys,subprocess,os,time
from playwright.sync_api import sync_playwright
m=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--allow-file-access-from-files"])
    g=b.new_page(viewport={"width":720,"height":1280},device_scale_factor=1 if m!="full" else 1.5)
    g.on("console",lambda x:print(x.text[:200])); g.on("pageerror",lambda e:print("ERR",e))
    g.goto("file:///home/claude/arqtest/index2.html"); g.wait_for_function("window.OK",timeout=60000)
    if m=="full":
        a,z=int(sys.argv[2]),int(sys.argv[3]); ff=subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -framerate 30 -c:v mjpeg -i - -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p p{a}.mp4".split(),stdin=subprocess.PIPE)
        for i in range(a,z): g.evaluate(f"seek({i/30})"); ff.stdin.write(g.screenshot(type="jpeg",quality=95))
        ff.stdin.close(); ff.wait()
    else:
        os.makedirs("s",exist_ok=True); t0=time.time(); ts=[float(x) for x in sys.argv[2:]]
        for i,t in enumerate(ts): g.evaluate(f"seek({t})"); g.screenshot(path=f"s/{i:02d}.jpg",type="jpeg",quality=88)
        print("s/cuadro",(time.time()-t0)/len(ts))
        subprocess.run("ffmpeg -v error -y -start_number 0 -i s/%02d.jpg -vf scale=240:-1,tile=8x4 -frames:v 1 hoja.jpg",shell=True)
    b.close()
