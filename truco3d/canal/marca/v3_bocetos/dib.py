import math,random
from PIL import Image,ImageDraw,ImageFont
from fontTools.ttLib import TTFont
F='/tmp/k/f/fontsource-%s-6.0.0/package/files/%s-latin-%s-normal.woff2'
t=TTFont(F%('press-start-2p','press-start-2p','400')); t.flavor=None; t.save('/tmp/k/ps.ttf')
# ---------- PIXEL
NEG=(24,16,32)
def cara(d,cx,cy,col,som,gorro,gui):
    r=11
    def disc(r,c,ox=0,oy=0): 
        for y in range(-r,r+1):
            for x in range(-r,r+1):
                if x*x+y*y<=r*r+r*.6: d.point((cx+x+ox,cy+y+oy),c)
    disc(13,NEG); disc(12,(250,240,220)); disc(10,som); 
    for y in range(-10,11):
        for x in range(-10,11):
            if x*x+y*y<=106 and (x+2)**2+(y+2)**2<=106: d.point((cx+x,cy+y),col)
    s=1 if gui else -1
    # ojo abierto
    ex=cx-5*s; d.rectangle((ex-2,cy-4,ex+2,cy+1),fill=(255,255,255)); d.rectangle((ex+(0 if gui else -2),cy-2,ex+(2 if gui else 0),cy),fill=NEG)
    ex=cx+5*s
    if gui: d.line((ex-2,cy-1,ex+2,cy-1),fill=NEG); d.point((ex-3,cy),NEG); d.point((ex+3,cy),NEG)
    else: d.rectangle((ex-2,cy-2,ex+2,cy+1),fill=(255,255,255)); d.rectangle((ex-2,cy-2,ex,cy),fill=NEG); d.line((ex-3,cy-3,ex+3,cy-3),fill=NEG)
    if gui: d.line((cx-3,cy+5,cx+3,cy+5),fill=NEG); d.point((cx+4,cy+4),NEG); d.point((cx+5,cy+3),NEG); d.line((cx-7,cy-7,cx-3,cy-7),fill=NEG)
    else: d.line((cx-3,cy+5,cx+4,cy+5),fill=NEG); d.line((cx+3,cy-6,cx+7,cy-6),fill=NEG)
    if gorro=='rancho':
        d.rectangle((cx-15,cy-11,cx+15,cy-8),fill=NEG); d.rectangle((cx-14,cy-10,cx+14,cy-9),fill=(242,208,120)); d.rectangle((cx-9,cy-19,cx+9,cy-10),fill=NEG)
        d.rectangle((cx-8,cy-18,cx+8,cy-13),fill=(250,224,150)); d.rectangle((cx+4,cy-18,cx+8,cy-13),fill=(226,184,96)); d.rectangle((cx-8,cy-12,cx+8,cy-11),fill=(200,40,50)); d.line((cx-14,cy-9,cx+14,cy-9),fill=(206,160,80))
    else:
        d.ellipse((cx-15,cy-17,cx+13,cy-7),fill=NEG); d.ellipse((cx-14,cy-16,cx+12,cy-9),fill=(60,66,110)); d.line((cx-9,cy-14,cx,cy-14),fill=(96,104,160)); d.rectangle((cx-2,cy-19,cx,cy-16),fill=NEG)
def espada(d,x,y,L=20):
    d.rectangle((x-1,y,x+1,y+4),fill=(210,40,50)); d.point((x,y+1),(255,205,60)); d.point((x,y+3),(255,205,60)); d.rectangle((x-1,y-2,x+1,y-1),fill=(255,205,60))
    d.rectangle((x-4,y+5,x+4,y+6),fill=(255,205,60)); d.rectangle((x-1,y+7,x+1,y+L),fill=(110,170,235)); d.line((x-1,y+7,x-1,y+L),fill=(190,225,255)); d.point((x,y+L+1),(110,170,235))
def naipe(d,x,y,w,h,L):
    d.rectangle((x+1,y,x+w-1,y+h),fill=NEG); d.rectangle((x,y+1,x+w,y+h-1),fill=NEG); d.rectangle((x+1,y+1,x+w-1,y+h-1),fill=(252,246,230)); d.rectangle((x+2,y+3,x+2,y+6),fill=NEG); espada(d,x+w//2+1,y+5,L)
p=Image.new('RGB',(48,48),(36,30,84)); d=ImageDraw.Draw(p)
for y in range(48): 
    for x in range(48):
        if (x//6+y//6)%2: p.putpixel((x,y),(44,38,100))
cara(d,20,27,(245,120,50),(205,80,30),'rancho',True); naipe(d,29,18,14,25,15); d.rectangle((26,37,33,41),fill=NEG); d.rectangle((27,38,32,40),fill=(255,255,255))
p.resize((816,816),0).crop((8,8,808,808)).save('px_p.png')
W,H=320,53; b=Image.new('RGB',(W,H)); d=ImageDraw.Draw(b)
cs=[(36,30,84),(70,42,110),(122,56,124),(190,78,112),(240,126,90),(255,184,104)]
for y in range(H):
    for x in range(W):
        v=y/40*5; i=min(int(v),4); f=v-i; m=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]][y%4][x%4]/16
        d.point((x,y),cs[min(5,i+(1 if f>m else 0))])
random.seed(3)
for _ in range(26): d.point((random.randrange(W),random.randrange(14)),(255,240,210))
for x in range(W):
    a=int(9+4*math.sin(x/23)+2*math.sin(x/9)); d.line((x,H-a,x,H),fill=(74,34,84)); a=int(5+2*math.sin(x/15+2)); d.line((x,H-a,x,H),fill=(40,20,54))
# molino y ombú
mx=292; [d.line((mx-s*5,H-6,mx-s,16),fill=NEG) or d.line((mx+s*5,H-6,mx+s,16),fill=NEG) for s in (1,)]
for y in (24,32,40): d.line((mx-4,y,mx+4,y),fill=NEG)
for i in range(12): a=i*math.pi/6; d.line((mx+2*math.cos(a),14+2*math.sin(a),mx+9*math.cos(a),14+9*math.sin(a)),fill=NEG)
for q in ((14,26,44,40),(22,20,40,36),(6,30,24,42)): d.ellipse(q,fill=NEG)
d.rectangle((25,38,29,H),fill=NEG)
cara(d,95,34,(245,120,50),(205,80,30),'rancho',True); cara(d,226,34,(60,200,120),(30,150,90),'boina',False)
d.fontmode='1'
def tx(s,y,t,c,o):
    f=ImageFont.truetype('/tmp/k/ps.ttf',t); w=d.textlength(s,font=f); x=int(160-w/2+t/16)
    for i in range(-o,o+1):
        for j in range(-o,o+2): d.text((x+i,y+j),s,font=f,fill=NEG)
    d.text((x,y),s,font=f,fill=c)
tx('PROYECTO',9,8,(255,214,80),1); tx('TRUCO',22,16,(255,250,235),2)
b.resize((2560,424),0).save('px_b.png')
# ---------- FILETEADO (SVG)
def trazo(P,anc,col):
    """Hoja: contorno afinado sobre una curva, con sombra, cuerpo, luz y filete."""
    n=len(P); A,B,C1,C2=[],[],[],[]
    for i,(x,y) in enumerate(P):
        x0,y0=P[max(i-1,0)]; x1,y1=P[min(i+1,n-1)]; l=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/l,(x1-x0)/l; w=anc(i/(n-1))
        A.append((x+nx*w,y+ny*w)); B.append((x-nx*w,y-ny*w)); C1.append((x+nx*w*.1,y+ny*w*.1)); C2.append((x+nx*w*.55,y+ny*w*.55))
    pt=lambda q:' '.join(f'{a:.1f},{b:.1f}' for a,b in q); osc,med,cla=col
    return (f'<polygon points="{pt(A+B[::-1])}" fill="{med}" stroke="#0b0908" stroke-width="5" stroke-linejoin="round"/>'
            f'<polygon points="{pt(C1+B[::-1])}" fill="{osc}"/><polyline points="{pt(C2[2:int(n*.8)])}" fill="none" stroke="{cla}" stroke-width="4" stroke-linecap="round"/>')
AM=('#c9731a','#f6b52c','#fff3b8'); RO=('#8d1219','#d8262f','#ffb3a6'); VE=('#0d5a3b','#1f9a5f','#b4f0c0'); CE=('#1f6ea8','#5fb9e6','#e6f8ff')
def voluta(R,v,col,g=22,largo=0):
    P=[]; N=70
    for i in range(N+1):
        t=i/N; a=v*2*math.pi*t; r=R*(1-t)**.85+R*.10; P.append((r*math.cos(a)-R*1.1,r*math.sin(a)))
    if largo: P=[(P[0][0]-largo*.15*math.sin(k/14*3.14),P[0][1]-largo*(1-k/14)) for k in range(14)]+P
    fin=P[-1]; return trazo(P,lambda t:g*math.sin(math.pi*min(1,t*1.15+.02))**.7*(1-t*.45) if t<.86 else g*.35,col)+f'<circle cx="{fin[0]:.1f}" cy="{fin[1]:.1f}" r="{g*.62}" fill="{col[1]}" stroke="#0b0908" stroke-width="4"/><circle cx="{fin[0]-g*.18:.1f}" cy="{fin[1]-g*.2:.1f}" r="{g*.2}" fill="{col[2]}"/>'
def hoja(L,c,col,g=20):
    P=[(L*t,-c*math.sin(math.pi*t*.9)*(1-t*.25)) for t in [i/30 for i in range(31)]]; return trazo(P,lambda t:g*math.sin(math.pi*t**.65)+.3,col)
def flor(r,col=RO,cen=AM):
    s=''
    for i in range(6): s+=f'<g transform="rotate({i*60})"><ellipse cx="0" cy="{-r*.62}" rx="{r*.36}" ry="{r*.44}" fill="{col[1]}" stroke="#0b0908" stroke-width="4"/><ellipse cx="{-r*.08}" cy="{-r*.72}" rx="{r*.1}" ry="{r*.2}" fill="{col[2]}"/></g>'
    return s+f'<circle r="{r*.3}" fill="{cen[1]}" stroke="#0b0908" stroke-width="4"/><circle cx="{-r*.08}" cy="{-r*.08}" r="{r*.09}" fill="{cen[2]}"/>'
g=lambda s,x,y,r=0,k=1,f=1:f'<g transform="translate({x} {y}) rotate({r}) scale({k*f} {k})">{s}</g>'
def ramo():   # rama que crece hacia +x
    s=g(hoja(210,60,VE),20,10,-8)+g(hoja(190,-60,VE),20,10,14)+g(hoja(150,40,CE,15),70,0,-38)+g(hoja(150,-40,CE,15),70,10,42)
    s+=g(voluta(74,1.35,AM),250,-6,200)+g(voluta(58,1.3,RO,18),250,20,150,1)+g(hoja(150,30,AM,14),250,0,4)+g(voluta(40,1.25,VE,14),400,0,190)
    return s+g(flor(46),20,8)+g(flor(26,CE),205,62)+g(flor(26,CE),205,-60)
def espada_svg(c1='#dff1fb',c2='#6db4dc',c3='#2b6d9c'):
    return (f'<path d="M-21 -120 L-21 250 L0 300 L21 250 L21 -120Z" fill="{c1}" stroke="#0b0908" stroke-width="6"/><path d="M0 -120 L0 300 L21 250 L21 -120Z" fill="{c2}"/><path d="M0 -110 V240" stroke="{c3}" stroke-width="5"/>'
     f'<path d="M-105 -150 Q-60 -118 0 -124 Q60 -118 105 -150 Q112 -118 60 -100 Q0 -88 -60 -100 Q-112 -118 -105 -150Z" fill="{AM[1]}" stroke="#0b0908" stroke-width="6"/><circle cx="-108" cy="-140" r="17" fill="{AM[1]}" stroke="#0b0908" stroke-width="5"/><circle cx="108" cy="-140" r="17" fill="{AM[1]}" stroke="#0b0908" stroke-width="5"/>'
     f'<rect x="-15" y="-226" width="30" height="104" rx="8" fill="{RO[1]}" stroke="#0b0908" stroke-width="6"/><path d="M-13 -200 L13 -214 M-13 -176 L13 -190 M-13 -152 L13 -166" stroke="{AM[1]}" stroke-width="8"/><circle cy="-242" r="23" fill="{AM[1]}" stroke="#0b0908" stroke-width="6"/><circle cx="-7" cy="-249" r="6" fill="{AM[2]}"/><circle cy="-120" r="17" fill="{RO[1]}" stroke="#0b0908" stroke-width="5"/>')
face=lambda n,p,w:f"@font-face{{font-family:'{n}';src:url('file://{F%(p,p,w)}')}}"
CSS='<style>'+face('Rk','rakkas','400')+face('An','anton','400')+face('Ab','archivo-black','400')+face('Pf','playfair-display','900')+face('Mo','montserrat','800')+face('M5','montserrat','500')+'body{margin:0}</style>'
def html(n,w,h,s): open(f'/tmp/k/{n}.html','w').write(f'<meta charset=utf8>{CSS}<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{s}</svg>')
s='<rect width="800" height="800" fill="#12100f"/><circle cx="400" cy="400" r="378" fill="#7a0f16"/><circle cx="400" cy="400" r="378" fill="none" stroke="#f6b52c" stroke-width="12"/><circle cx="400" cy="400" r="358" fill="none" stroke="#fff3b8" stroke-width="3"/>'
for f in (1,-1):
    s+=g(g(voluta(92,1.4,AM,27),0,0,200)+g(hoja(170,50,VE,22),-150,30,-60)+g(hoja(150,-50,VE,22),-150,30,50),400+f*260,400-30,-70 if f==1 else -70,1.0,f)
    s+=g(voluta(70,1.35,CE,21),400+f*215,610,40,1.1,f)
    s+=g(flor(62),400+f*165,420)
s+=g(espada_svg(),400,375,0,1.42); html('fi_p',800,800,s)
def rot(t,y,fs,f='Rk',sp=2,x=1280):
    a=f'text-anchor="middle" font-family="{f}" font-size="{fs}" letter-spacing="{sp}"'
    return f'<text x="{x+9}" y="{y+10}" {a} fill="#000" stroke="#000" stroke-width="16" stroke-linejoin="round">{t}</text><text x="{x}" y="{y}" {a} fill="url(#o)" stroke="#5d1015" stroke-width="14" paint-order="stroke" stroke-linejoin="round">{t}</text><text x="{x-2}" y="{y-3}" {a} fill="none" stroke="#fff8d8" stroke-width="2.5">{t}</text>'
s='<defs><linearGradient id="o" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0a0"/><stop offset=".55" stop-color="#f6b52c"/><stop offset="1" stop-color="#d9701c"/></linearGradient></defs><rect width="2560" height="424" fill="#12100f"/><rect x="10" y="10" width="2540" height="404" fill="none" stroke="#f6b52c" stroke-width="5"/><rect x="20" y="20" width="2520" height="384" fill="none" stroke="#d8262f" stroke-width="3"/>'
s+=g(ramo(),1745,215,0,1.05)+g(ramo(),815,215,0,1.05,-1)+g(flor(60,CE),2370,212)+g(flor(60,CE),190,212)
s+=f'<text x="1280" y="96" text-anchor="middle" font-family="Pf" font-size="62" letter-spacing="16" fill="#5fb9e6" stroke="#0b0908">PROYECTO</text>'+rot('Truco',352,330); html('fi_b',2560,424,s)
# ---------- T-ESPADA
R_,C_,K_='#E5381E','#FFF4DF','#1A1412'
def T(k=1,c=C_,h=1): return f'<g transform="scale({k})" fill="{c}"><circle cx="0" cy="-262" r="30"/><rect x="-15" y="-235" width="30" height="62"/><path d="M-190 -178 Q-150 -150 0 -150 Q150 -150 190 -178 L190 -62 Q150 -92 48 -92 L48 -92 L48 {190*h} L0 {262*h} L-48 {190*h} L-48 -92 Q-150 -92 -190 -62Z"/></g><path transform="scale({k})" d="M0 -70 V{190*h}" stroke="{R_}" stroke-width="11" stroke-linecap="round"/>'
html('t_p',800,800,f'<rect width="800" height="800" fill="{R_}"/>'+g(T(1.12),400,408))
ico=lambda i:['<circle r="42" fill="none" stroke-width="9"/><circle r="15"  stroke="none"/>','<path d="M-34 -40 H34 Q34 8 0 14 Q-34 8 -34 -40Z M0 14 V40 M-24 42 H24" fill="none" stroke-width="9"/>','<path d="M0 -46 V26 M-22 26 H22 M0 26 V48" fill="none" stroke-width="10"/>','<path d="M-12 46 L-22 -26 Q-18 -48 0 -48 Q18 -48 22 -26 L12 46Z" fill="none" stroke-width="9"/>'][i%4]
s=f'<rect width="2560" height="424" fill="{R_}"/>'
for lado in (0,1):
    for i in range(4):
        for j in range(3): s+=f'<g transform="translate({(110+i*150+(75 if j%2 else 0)) if lado==0 else 2560-(110+i*150+(75 if j%2 else 0))} {62+j*150}) rotate({(-20,15,0)[j]})" stroke="#B92510" fill="#B92510">{ico(i+j*2)}</g>'
s+=g(T(.60,h=1.18),1005,205)+f'<text x="1130" y="338" font-family="An" font-size="292" letter-spacing="6" fill="{C_}">RUCO</text><text x="1134" y="66" font-family="Mo" font-size="50" letter-spacing="22" fill="{K_}">PROYECTO</text>'
html('t_b',2560,424,s)
# ---------- texto de la mesa
open('/tmp/k/m_t.html','w').write(f'<meta charset=utf8>{CSS}<div style="width:2560px;height:424px;background:radial-gradient(ellipse 34% 120% at 50% 50%,rgba(0,0,0,.72),transparent 85%),url(file:///tmp/k/m_b.png);background-size:100% 100%;text-align:center;color:#F6E9CF"><div style="padding-top:78px;font:500 38px M5;letter-spacing:26px;text-indent:26px">PROYECTO</div><div style="font:900 225px/1 Pf;letter-spacing:8px;margin-top:-6px;text-shadow:0 6px 24px #000">TRUCO</div></div>')
open('/tmp/k/m_p.html','w').write('<body style="margin:0"><div style="width:800px;height:800px;background:radial-gradient(circle,transparent 45%,rgba(0,0,0,.65)),url(file:///tmp/k/m_p.png)"></div>')
