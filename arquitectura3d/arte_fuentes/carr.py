import cv2,numpy as np
from playwright.sync_api import sync_playwright
W,H=1080,1350
def lin(p):
    n=cv2.imread(p+'_n.png',-1)[...,:3].astype('f')/65535;d=cv2.imread(p+'_d.png',-1).astype('f')/65535;dep=d[...,2]*80
    def df(a):
        x=np.zeros(a.shape[:2],'f')
        for s in((0,1),(1,0)):
            e=np.abs(a-np.roll(a,s,(0,1)));x=np.maximum(x,e.sum(2) if e.ndim==3 else e)
        return x
    raw=np.maximum(np.maximum(np.clip((df(n)-.10)/.2,0,1),np.clip((df(dep)/np.maximum(dep,1)-.012)/.02,0,1)),(df(d[...,1])>.002).astype('f'));raw[0]=0;raw[:,0]=0
    fol=np.clip((cv2.blur((raw>.5).astype('f'),(49,49))-.13)/.07,0,1);fol=cv2.GaussianBlur(fol,(0,0),9)
    e=cv2.dilate(raw,np.ones((5,5),'uint8'))*np.clip(1.35-dep/70,.3,1)*(1-.75*fol);e=cv2.resize(e,(W,H),interpolation=cv2.INTER_AREA)
    return e
def azul(e):
    g=np.zeros((H,W),'f');g[:,::54]=.09;g[::54]=.09;a=np.clip(np.maximum(e,g),0,1)[...,None];return np.array([74,44,24],'f')*(1-a)+np.array([250,240,226],'f')*a
def par(p,x0,y0,out,corre=0,zoom=1,cx=.5,cy=.5):
    f=cv2.imread(p+'.jpg').astype('f');e=lin(p)
    if zoom!=1 or corre:
        M=np.float32([[zoom,0,W/2-zoom*cx*W],[0,zoom,H/2-zoom*cy*H+corre]]);f=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);e=cv2.warpAffine(e,M,(W,H))
    Y=np.arange(H)[:,None];e*=np.clip((Y-y0+90)/150,0,1) if y0 else 1
    r=np.where(((np.arange(W)[None]<x0)|(Y<y0))[...,None],azul(e),f)
    r[y0:,x0-3:x0+3]=255
    if y0: r[y0-3:y0+3,x0-3:]=255
    cv2.imwrite(out,np.clip(r,0,255).astype('uint8'),[1,97])
par('s2',540,515,'k1.jpg');par('s5',540,735,'k3.jpg',corre=455,zoom=.98);par('c1',540,470,'k5.jpg',corre=20,zoom=1.3,cx=.338,cy=.56)
cv2.imwrite('k0.jpg',azul(np.zeros((H,W),'f')).astype('uint8'),[1,97])
B='''<meta charset=utf8><style>@font-face{font-family:IS;src:url(../isans.woff2);font-weight:400 700}@font-face{font-family:IT;src:url(../iserif.woff2);font-style:italic}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;color:#fff;font-family:IS;background-size:cover}h1{font:italic 132px/.93 IT;letter-spacing:-3.5px;text-wrap:balance}h2{font:italic 112px/.95 IT;letter-spacing:-3px;text-wrap:balance}p{font-size:42px;line-height:1.3;font-weight:500;color:#e6eef7}
.t{position:absolute;left:76px;right:76px}</style>'''
P={}
P[1]=('k1.jpg','<div class=t style="top:92px"><h1>Tu cliente no ve la casa en el plano</h1><p style="margin-top:26px">En un video de 45 segundos, sí.</p></div>')
fr=[('v3/base/01009.jpg','El problema','El sol de la tarde se mete en el living.'),('v3/base/00762.jpg','El motivo','La casa mira para el lado equivocado.'),('v3/base/01257.jpg','La solución','Se gira la planta y se disfruta el jardín.')]
P[2]=('k0.jpg','<div class=t style="top:92px"><h2>Cada video explica una decisión</h2></div><div style="position:absolute;left:76px;right:76px;top:400px;display:flex;gap:24px">'+''.join(f'<div style="flex:1"><div style="height:600px;border-radius:14px;background:url(../{a}) center/cover;border:3px solid #fff"></div><div style="font-weight:700;font-size:42px;margin-top:32px;color:#f7cd96">{b}</div><p style="font-size:36px;margin-top:12px">{c}</p></div>' for a,b,c in fr)+'</div>')
P[3]=('k3.jpg','<div class=t style="top:92px"><h2>Para qué sirve</h2>'+''.join(f'<div style="margin-top:{m}px"><div style="font-weight:700;font-size:44px;color:#f7cd96">{a}</div><p style="font-size:39px;margin-top:6px">{b}</p></div>' for m,a,b in[(44,'En la reunión','El cliente entiende por qué el proyecto es así.'),(34,'En las redes del estudio','Mostrás cómo pensás, no solo cómo queda.'),(34,'En la venta','Se cuenta una casa que todavía no existe.')])+'</div>')
P[4]=('k0.jpg','<div class=t style="top:92px"><h2>Cómo trabajamos</h2>'+''.join(f'<div style="display:flex;gap:40px;margin-top:{84 if i==1 else 88}px;align-items:flex-start"><div style="font:italic 190px/.75 IT;color:#f7cd96;width:120px;text-align:center">{i}</div><div style="flex:1"><div style="font-weight:700;font-size:52px">{a}</div><p style="font-size:43px;margin-top:10px">{b}</p></div></div>' for i,a,b in[(1,'Nos contás la decisión','Con el plano, un render o un audio.'),(2,'Te mandamos el guion','Nada se anima hasta que lo aprobás.'),(3,'Lo hacemos en 3D','Con personajes, voz y subtítulos.'),(4,'Recibís el video','Vertical y con tu marca.')])+'</div>')
P[5]=('k5.jpg','<div class=t style="top:92px"><h2>¿Qué decisión te cuesta explicar?</h2><p style="margin-top:28px">Contanos por mensaje. @antesdelladrillo</p></div>')
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]);pg=b.new_page(viewport={"width":W,"height":H})
    for i,(bg,h) in P.items():
        open('k.html','w').write(B+f'<body style="background-image:url({bg})">{h}');pg.goto("file:///home/claude/arqtest/arte/k.html");pg.wait_for_timeout(700);pg.screenshot(path=f"carrusel_{i}.jpg",type="jpeg",quality=94)
    b.close()
cv2.imwrite('kt.jpg',np.hstack([cv2.resize(cv2.imread(f'carrusel_{i}.jpg'),(432,540),interpolation=3) for i in range(1,6)]))
