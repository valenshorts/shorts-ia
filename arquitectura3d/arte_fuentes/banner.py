import cv2,numpy as np
from playwright.sync_api import sync_playwright
W,H=2560,1440;DX,DY=150,62
f=cv2.imread('ban.jpg').astype('f')
n=cv2.imread('banL_n.png',-1)[...,:3].astype('f')/65535;d=cv2.imread('banL_d.png',-1).astype('f')/65535;dep=d[...,2]*80
def df(a,k=1):
    x=np.zeros(a.shape[:2],'f')
    for s in((0,k),(k,0)):
        e=np.abs(a-np.roll(a,s,(0,1)));x=np.maximum(x,e.sum(2) if e.ndim==3 else e)
    return x
en=np.clip((df(n)-.10)/.2,0,1);ed=np.clip((df(dep)/np.maximum(dep,1)-.012)/.02,0,1);ei=(df(d[...,1])>.002).astype('f')
raw=np.maximum(np.maximum(en,ed),ei);raw[0]=0;raw[:,0]=0
den=cv2.blur((raw>.5).astype('f'),(49,49));fol=np.clip((den-.12)/.07,0,1);fol=cv2.GaussianBlur(fol,(0,0),9)
e=cv2.dilate(raw,np.ones((4,4),'uint8'))*np.clip(1.3-dep/70,.30,1)*(1-.80*fol)
e=cv2.resize(e,(W,H),interpolation=cv2.INTER_AREA)
def sh(a,rep):
    M=np.float32([[1,0,DX],[0,1,DY]]);return cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REPLICATE if rep else cv2.BORDER_CONSTANT)
f[:3]=cv2.GaussianBlur(f[:3].mean(0,keepdims=True),(0,0),120).repeat(3,0);f=sh(f,1);f[:140]=cv2.GaussianBlur(f[:260],(0,0),26)[:140];e=sh(e,0)
hs=cv2.cvtColor(np.clip(f,0,255).astype('uint8'),cv2.COLOR_BGR2HSV).astype('f');hs[...,1]=np.clip(hs[...,1]*1.18,0,255);hs[...,2]=np.clip(hs[...,2]*1.05,0,255);f=cv2.cvtColor(hs.astype('uint8'),cv2.COLOR_HSV2BGR).astype('f')
X=np.arange(W)[None].astype('f');Y=np.arange(H)[:,None].astype('f')
e*=np.clip((X-60)/320,0,1)
apagar=np.clip((1120-X)/160,0,1)*np.clip(1-(np.abs(Y-720)-190)/120,0,1);e*=1-.80*apagar
g=np.zeros((H,W),'f');g[:,10::64]=.09;g[16::64]=.09;g[:,11::64]=.05;g[17::64]=.05
a=np.clip(np.maximum(e,g),0,1)[...,None];bg=np.zeros((H,W,3),'f')+np.array([74,44,24],'f');l=bg*(1-a)+np.array([250,240,226],'f')*a
def armar(x0,out,q=93):
    r=np.where(X[...,None]<x0,l,f);r[:,x0-3:x0+3]=255;cv2.imwrite(out,np.clip(r,0,255).astype('uint8'),[1,q]);return r
armar(1300,'ban0.jpg',97)
html='''<meta charset=utf8><style>@font-face{font-family:IS;src:url(../isans.woff2);font-weight:400 700}@font-face{font-family:IT;src:url(../iserif.woff2);font-style:italic}
body{margin:0;width:2560px;height:1440px;overflow:hidden;position:relative;background:url(ban0.jpg)}#t{position:absolute;left:522px;top:508px;height:424px;display:flex;flex-direction:column;justify-content:center;color:#fff}
#h{font:italic 146px/.9 IT;letter-spacing:-4px}#s{font:500 36px/1.3 IS;margin-top:28px;color:#e6eef7}</style><div id=t><div id=h>Antes del<br>ladrillo</div><div id=s>Videos 3D que explican<br>proyectos de arquitectura</div></div>'''
open('ban.html','w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);pg=b.new_page(viewport={"width":W,"height":H});pg.goto("file:///home/claude/arqtest/arte/ban.html");pg.wait_for_timeout(1200);pg.screenshot(path="banner_youtube.jpg",type="jpeg",quality=93);b.close()
r=cv2.imread('banner_youtube.jpg');a=cv2.resize(r,(1600,900),interpolation=3);s=cv2.resize(r[508:932],(1600,265),interpolation=3);m=cv2.resize(r[508:932,507:2053],(1600,438),interpolation=3);cv2.imwrite('bt.jpg',np.vstack([a,np.full((14,1600,3),255,'uint8'),s,np.full((14,1600,3),255,'uint8'),m]))
