import * as T from 'three';
const W=720,H_=1280,R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true}),$=i=>document.getElementById(i);
R.setPixelRatio(devicePixelRatio);R.setSize(W,H_);R.setClearColor(0,0);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;$('g').appendChild(R.domElement);
const S=new T.Scene(),cam=new T.PerspectiveCamera(40,W/H_,.1,500);
const C=h=>new T.Color(h),M=(c,o={})=>new T.MeshLambertMaterial({color:c,flatShading:true,...o}),B=(c,o={})=>new T.MeshBasicMaterial({color:c,...o});
const add=(p,g,m,x,y,z,sh=1)=>{const o=new T.Mesh(g,m.isMaterial||Array.isArray(m)?m:M(m));o.position.set(x,y,z);o.castShadow=!!sh;o.receiveShadow=true;p.add(o);return o};
const box=(p,w,h,d,x,y,z,m,sh)=>add(p,new T.BoxGeometry(w,h,d),m,x,y,z,sh),cyl=(p,a,b,h,n,x,y,z,m,sh)=>add(p,new T.CylinderGeometry(a,b,h,n),m,x,y,z,sh),ico=(p,r,x,y,z,m,d=0,sh)=>add(p,new T.IcosahedronGeometry(r,d),m,x,y,z,sh);
const G=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p.add(g);return g};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,b)=>cl((t-a)/(b-a)),E=x=>x*x*(3-2*x),L=(a,b,k)=>a+(b-a)*k,V=(x,y,z)=>new T.Vector3(x,y,z),mix=(a,b,k)=>C(a).lerp(C(b),k);
const back=x=>{x=cl(x);const c=1.7;return x<=0?0:1+(c+1)*(x-1)**3+c*(x-1)**2};
// caida con rebote (como maqueta): 1 -> 0
const drop=(t,a,d=.62)=>{let x=P(t,a,a+d);if(x<=0)return 1;const n=7.5625,e=2.75;let y;if(x<1/e)y=n*x*x;else if(x<2/e)y=n*(x-=1.5/e)*x+.75;else if(x<2.5/e)y=n*(x-=2.25/e)*x+.9375;else y=n*(x-=2.625/e)*x+.984375;return 1-y};
let sd=11;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const hemi=new T.HemisphereLight(0xffffff,0x8a9468,1);S.add(hemi);const sun=new T.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(3072,3072);Object.assign(sun.shadow.camera,{left:-24,right:24,top:24,bottom:-24,near:1,far:120});sun.shadow.bias=-.0005;sun.shadow.normalBias=.04;S.add(sun,sun.target);
const lamp=new T.PointLight(0xffa850,0,16,1.2);lamp.position.set(0,2.5,.6);S.add(lamp);
// texturas propias
const tex=(w,h,f,rx=1,ry=1)=>{const k=document.createElement('canvas');k.width=w;k.height=h;f(k.getContext('2d'),w,h);const t=new T.CanvasTexture(k);t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(rx,ry);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
const brickD=(q,w,h)=>{q.fillStyle='#c9ab92';q.fillRect(0,0,w,h);let s=5;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let j=0;j<8;j++)for(let i=-1;i<4;i++){q.fillStyle=['#a8452a','#9a3d25','#b34d2f','#8f3820'][Math.floor(r()*4)];q.fillRect(i*64+(j%2?32:0)+3,j*32+3,58,26)}};
const brick=(a,b)=>new T.MeshLambertMaterial({map:tex(256,256,brickD,a,b)});
const tileD=(q,w,h)=>{q.fillStyle='#d9d3c6';q.fillRect(0,0,w,h);q.strokeStyle='#b3ad9f';q.lineWidth=5;q.strokeRect(0,0,w,h)};const tiles=(a,b,c=0xffffff)=>new T.MeshLambertMaterial({color:c,map:tex(128,128,tileD,a,b)});
const woodD=(q,w,h)=>{q.fillStyle='#b5793f';q.fillRect(0,0,w,h);for(let i=0;i<4;i++){q.fillStyle=['#b27439','#bd8349','#a96c34','#b87c44'][i];q.fillRect(0,i*32,w,30)}q.fillStyle='#8a5627';for(let i=0;i<4;i++)q.fillRect((i*83)%w,i*32,3,30)};
// ===== tiempos por frase
const Sn=i=>window.SEN[i][0],En=i=>window.SEN[i][1],Wd=(i,k)=>window.WORDS[window.IDX[i]+k][0];
let PO=[0,0],HY=0,HZ=0;const inH=(x,z)=>Math.abs(x)<7&&Math.abs(z)<4;let FY=(x,z)=>{const lz=z+PO[1]-HZ;return inH(x+PO[0],lz)?HY+.16:Math.abs(x+PO[0])<3&&lz>=4&&lz<7.6?Math.max(.05,HY*(1-(lz-4)/9)+.05):0};
// ===== lote
const grass=M(0x7fa548),gd=add(S,new T.PlaneGeometry(500,500),grass,0,0,0,0);gd.rotation.x=-Math.PI/2;
const wc=M(0x7d776b),cap=M(0xd8cfb4),LX=9.5,LZ=14,mkF=(x,z,w,d)=>{const g=G(S,x,0,z);box(g,w,1.7,d,0,.85,0,wc);box(g,w+.12,.1,d+.12,0,1.75,0,cap,0);return g};
const fN=mkF(0,LZ,LX*2,.3),fS=mkF(0,-LZ,LX*2,.3),fE=mkF(-LX,0,.3,LZ*2),fW=mkF(LX,0,.3,LZ*2);
const NBs=[],nb=(x,z,w,d,c,r=0)=>{const g=G(S,x,0,z);g.rotation.y=r;box(g,w,3.2,d,0,1.6,0,c);box(g,w+.9,.35,d+.9,0,3.35,0,0x5f4636);for(const s of[-w*.24,w*.24])for(const f of[1,-1])box(g,1.7,1.2,.1,s,1.7,f*(d/2+.03),0x3a6d8a,0);NBs.push(g)};
nb(-7,-22,10,8,0xa39c8e);nb(8,-23,10,8,0xb5ab9a);nb(-8,23,10,8,0xb5ab9a);nb(7,24,10,8,0xa39c8e);for(const z of[-10,3,16]){nb(-17.5,z,9,9,z>0?0xb5ab9a:0xa39c8e,1.57);nb(17.5,z,9,9,z>0?0xa39c8e:0xb5ab9a,1.57)}
const lfm=[M(0x46702a),M(0x3c6324)],tree=(p,x,z,s)=>{const g=G(p,x,0,z);cyl(g,.16,.22,1.8,6,0,.9,0,0x5b3c22);const a=ico(g,1.15,0,2.6,0,lfm[0],1),b=ico(g,.8,.5,2,.3,lfm[1],1);a.scale.y=1.25;g.scale.setScalar(s);g.rotation.y=x;NBs.push(g)};
[[-11.4,-13,1.2],[11.5,-16,1.2],[-1,-17,1.3],[0,17,1.2],[11.4,9.5,1.1],[-11.4,10,1.2],[-11.5,-3,1.1]].forEach(a=>tree(S,...a));
// ===== casa por modulos (norte = +z, este = -x, oeste = +x)
const H=G(S),h=H,wall=M(0xd9cfbd),wt=M(0xf4eee0),BW=2.7,Y0=.12,ink=M(0x17191d),wood=(a,b)=>new T.MeshLambertMaterial({map:tex(128,128,woodD,a,b)}),glass=new T.MeshLambertMaterial({color:0x7fc4dc,transparent:true,opacity:.24,depthWrite:false});
const wl=(p,w,d,x,z,hh=BW,y0=Y0,m=wall)=>{const o=box(p,w,hh,d,x,y0+hh/2,z,m);if(y0+hh>BW)box(p,w+.02,.06,d+.02,x,y0+hh+.03,z,wt,0);return o};
// ventana en pared: eje 'x' (corre en x) o 'z'
const wn=(p,ax,l,x,z,y0,y1,n=2)=>{const g=G(p,x,0,z),hh=y1-y0,ym=(y0+y1)/2,b=(a,y,u,v)=>ax=='x'?box(g,u,v,.16,a,y,0,ink):box(g,.16,v,u,0,y,a,ink);ax=='x'?box(g,l,hh,.04,0,ym,0,glass,0):box(g,.04,hh,l,0,ym,0,glass,0);for(let i=0;i<=n;i++)b(-l/2+l*i/n,ym,.1,hh);b(0,y0,l,.1);b(0,y1,l,.1);return g};
const roofM=M(0xcfc6b6),mkR=(p,w,d)=>{const g=G(p);box(g,w,.26,d,0,2.98,0,roofM);box(g,w+.04,.05,d+.04,0,3.12,0,wt,0);box(g,w-.2,.04,d-.2,0,3.14,0,roofM,0);return g};
const plin=box(H,14.1,1.3,8.1,0,-.58,0,0xaaa294);
// centro
const Cn=G(H);box(Cn,6,.12,8,0,.08,0,[wc,wc,wood(3,4),wc,wc,wc]);wl(Cn,.5,.22,-2.75,3.9);wl(Cn,.5,.22,2.75,3.9);wl(Cn,5,.22,0,3.9,.35,2.47);wn(Cn,'x',5,0,3.9,.2,2.45,4);
wl(Cn,2,.22,-2,-3.9);wl(Cn,1.8,.22,2.1,-3.9);wl(Cn,2.2,.22,.1,-3.9,1,Y0);wl(Cn,2.2,.22,.1,-3.9,.5,2.32);const kPlug=box(Cn,2.2,1.24,.2,.1,1.72,-3.9,wall),kWin=wn(Cn,'x',2.2,.1,-3.9,1.12,2.32,2);const Rc=mkR(Cn,6.02,8.5);
const sf=G(Cn,1.1,.14,.75),blu=0x31607c;box(sf,2.7,.42,1.05,0,.3,0,blu);box(sf,2.7,.8,.28,0,.62,-.48,blu);for(const x of[-1.32,1.32])box(sf,.26,.66,1.08,x,.4,0,blu);for(const x of[-.6,.6])box(sf,1.1,.14,.85,x,.55,.06,0x3f7594);box(Cn,3.4,.03,2.6,1.1,.16,2.1,0xa8432f,0);
const ct=G(Cn,1.1,.14,2.4);box(ct,1.4,.09,.65,0,.42,0,0x9c6230);for(const x of[-.6,.6])box(ct,.08,.4,.5,x,.2,0,0x6b4020);
const tb=G(Cn,-1.6,.14,-.55);box(tb,1.7,.09,.95,0,.78,0,0xb8732f);for(const x of[-.7,.7])box(tb,.09,.76,.8,x,.38,0,0x6b4020);for(const x of[-.45,.45])for(const z of[-.8,.8]){cyl(tb,.2,.2,.07,8,x,.5,z,0x8a552d);cyl(tb,.05,.05,.48,6,x,.25,z,ink)}
const kt=G(Cn,-1.25,.14,-3.45);box(kt,2.9,.86,.62,0,.43,0,0x4a4f55);box(kt,3,.08,.7,0,.9,.02,0xe4ded0);box(kt,.7,.03,.5,-.6,.955,0,0x15171a,0);cyl(kt,.17,.15,.2,9,-.6,1.06,0,0xb23a2c);box(kt,.6,.04,.4,.75,.95,0,0x8d9499,0);box(kt,.85,1.95,.7,-1.05-.0,.98,.0,0x7d8388).position.x=-1.15;const flame=ico(kt,.09,-.6,.99,.2,B(0xff9a2e),0,0);
// ala dormitorios (lado de afuera = +x local)
const Bd=G(H);box(Bd,4,.12,8,0,.08,0,[wc,wc,wood(2,4),wc,wc,wc]);wl(Bd,.22,8,-1.9,0);wl(Bd,1,.22,-1.3,3.9);wl(Bd,1,.22,1.3,3.9);wl(Bd,2,.22,0,3.9,.9,Y0);wl(Bd,2,.22,0,3.9,.5,2.32);wn(Bd,'x',2,0,3.9,1.02,2.32,2);wl(Bd,4,.22,0,-3.9);wl(Bd,3.8,.16,0,0,BW-.02);
for(const z of[-2,2]){wl(Bd,.22,1.1,1.9,z-1.45);wl(Bd,.22,1.1,1.9,z+1.45);wl(Bd,.22,1.8,1.9,z,.9,Y0);wl(Bd,.22,1.8,1.9,z,.5,2.32);wn(Bd,'z',1.8,1.9,z,1.02,2.32,2)}
const bed=(p,x,z,c)=>{const g=G(p,x,.14,z);box(g,1.9,.3,1.5,0,.2,0,0x8a552d);box(g,1.85,.22,1.45,0,.44,0,0xf0ebe0);box(g,1.2,.1,1.5,.33,.56,0,c);box(g,.12,.9,1.55,-.95,.5,0,0x6b4020);for(const s of[-.36,.36])box(g,.38,.14,.55,-.66,.6,s,0xffffff);return g};bed(Bd,-.7,2,0x3a51a8);bed(Bd,-.7,-2,0x9b2f6e);const Rb=mkR(Bd,4.02,8.5);
// ala garaje + lavadero
const Ga=G(H);box(Ga,4,.12,8,0,.08,0,[wc,wc,new T.MeshLambertMaterial({color:0xcfcac0,map:tex(128,128,tileD,4,8)}),wc,wc,wc]);wl(Ga,.22,8,-1.9,0);wl(Ga,.22,8,1.9,0);wl(Ga,4,.22,0,-3.9);wl(Ga,3.8,.16,0,-.6,BW-.02);wl(Ga,.5,.22,-1.7,3.9);wl(Ga,.5,.22,1.7,3.9);wl(Ga,3,.22,0,3.9,.45,2.37);
const car=G(Ga,0,.14,1.7);box(car,1.55,.5,3,0,.52,0,0xc0392b);box(car,1.35,.46,1.6,0,.98,-.15,0xc0392b);box(car,1.37,.32,1.3,0,1,-.15,0x28343d,0);for(const x of[-.72,.72])for(const z of[-.95,.95]){const w=cyl(car,.3,.3,.2,10,x,.3,z,0x15171a);w.rotation.z=Math.PI/2}for(const x of[-.5,.5])box(car,.28,.14,.05,x,.58,1.51,0xfff1b8,0);
const ter=G(Ga,.9,.14,-3.3);cyl(ter,.34,.34,1.5,12,0,1,0,0xf3f1ea);cyl(ter,.35,.35,.08,12,0,.35,0,0xc0392b);cyl(ter,.06,.06,.7,6,0,2.05,0,0x8d9499);const lav=G(Ga,-.6,.14,-3.35);box(lav,.8,.95,.75,0,.48,0,0xf3f1ea);const dr0=cyl(lav,.25,.25,.05,14,0,.48,.39,0x2b3a46);dr0.rotation.x=Math.PI/2;box(Ga,1.2,.1,.6,-.6,1.95,-3.5,0xb8732f);const Rg=mkR(Ga,4.02,8.5);
// bano (caja que se muda)
const Ba=G(H);box(Ba,2.3,.04,2.3,0,.16,0,new T.MeshLambertMaterial({color:0x9fd4e6,map:tex(128,128,tileD,5,5)}),0);const bh=2.1;wl(Ba,2.3,.12,0,-1.1,bh);wl(Ba,.12,2.3,-1.1,0,bh);wl(Ba,.12,2.3,1.1,0,bh);wl(Ba,1.3,.12,-.45,1.1,bh);box(Ba,.45,.4,.55,.65,.36,-.6,0xffffff);box(Ba,.45,.5,.18,.65,.65,-.92,0xffffff);box(Ba,1,.1,1,-.52,.2,-.52,0xf3f1ea);cyl(Ba,.03,.03,1.9,6,-.95,1.15,-.95,0x8d9499);cyl(Ba,.16,.1,.07,10,-.72,2.08,-.72,0x8d9499);box(Ba,.5,.12,.4,.7,.85,.35,0xffffff);
const wat=[...Array(16)].map((_,i)=>{const o=box(Ba,.025,.3,.025,0,0,0,B(0x4aa8ff),0);o.userData=[rnd()*.4-.2,rnd()*.4-.2,rnd()];return o});const bkt=G(Ba,-.1,.18,.35);cyl(bkt,.2,.15,.32,9,0,.16,0,0xc0332c);const bw=cyl(bkt,.18,.16,.02,9,0,.28,0,0x4aa8ff,0);
// ampliacion
const Nw=G(H,-5,0,5.9);box(Nw,4,.12,3.8,0,.08,0,[wc,wc,wood(2,2),wc,wc,wc]);wl(Nw,.22,3.8,1.9,0);wl(Nw,1,.22,-1.5,1.8);wl(Nw,1,.22,1.5,1.8);wl(Nw,2,.22,0,1.8,.9,Y0);wl(Nw,2,.22,0,1.8,.5,2.32);wn(Nw,'x',2,0,1.8,1.02,2.32,2);wl(Nw,.22,3.8,-1.9,0);box(Nw,1.2,.5,.7,.9,.45,-.9,0xf4efe2);for(let i=0;i<6;i++)box(Nw,.05,.4,.05,.4+i*.2,.85,-.57,0xd8cfb4);box(Nw,2,.03,1.6,-.4,.16,.4,0xe6c14a,0);for(const[x,z,c]of[[-.9,.6,0xc0332c],[-.5,.9,0x3f8fe0],[-.7,.3,0x4fb866]])box(Nw,.26,.26,.26,x,.3,z,c);const Rn=mkR(Nw,4.02,4);box(H,14.1,1.3,.02,0,-20,0,wc);const plN=box(Nw,4.05,1.3,3.85,0,-.58,0,0xaaa294);
// alero, patio, escalones
const eave=G(H);box(eave,6.4,.18,1.05,0,2.72,4.52,0x8a552d);for(let i=0;i<7;i++)box(eave,.1,.09,1,-3+i,2.59,4.5,0x6f421f);
const pat=G(H,0,0,4);box(pat,6,.12,3.6,0,.05,1.8,[wc,wc,tiles(6,4),wc,wc,wc]);box(pat,6,1.2,3.6,0,-.6,1.8,0x9a9184);const grt=box(pat,6,.05,.22,0,.12,3.5,ink,0);
const stp=G(H);for(let i=0;i<2;i++)box(stp,2.4,.2,.5,1.2,-.06-i*.2,7.75+i*.42,0xcfc6b6);
// siluetas y planos de color
const ghost=(p,w,hh,d,x,y,z,c=0xf2cf4a)=>{const g=G(p,x,y,z),m=B(c,{transparent:true,opacity:.2,depthWrite:false});g.add(new T.Mesh(new T.BoxGeometry(w,hh,d),m));const l=new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(w,hh,d)),new T.LineBasicMaterial({color:c}));g.add(l);g.visible=false;return g};
const gH=ghost(S,14,3,8,0,1.5,0),gH1=ghost(S,14,3,8,0,1.5,8.5),gH2=ghost(S,14,3,8,0,1.5,-8.5),gEv=ghost(H,6.4,.25,1.1,0,2.72,4.5),gBe=ghost(H,4,2.9,8,-5,1.5,0),gGo=ghost(H,4,2.9,8,5,1.5,0),gBa=ghost(H,2.4,2.2,2.4,1.75,1.25,-2.7),gKw=ghost(H,2.3,1.3,.4,.1,1.72,-3.9),gN=ghost(H,4,2.9,3.8,-5,1.5,5.9),gNu=ghost(H,9.8,2.4,3.1,2.05,1.35,-2.5,0x5fd08a);
const BP=G(S,0,.05,-8.5),bpM=B(0xffffff);const bl=(x0,z0,x1,z1)=>{const dx=Math.abs(x1-x0),dz=Math.abs(z1-z0);const o=box(BP,dx+.2,.05,dz+.2,(x0+x1)/2,0,(z0+z1)/2,bpM,0);o.receiveShadow=false};[[-7,-4,7,-4],[-7,4,7,4],[-7,-4,-7,4],[7,-4,7,4],[-3,-4,-3,4],[3,-4,3,4],[-7,0,-3,0],[3,-.6,7,-.6],[.6,-4,.6,-1.5],[.6,-1.5,3,-1.5],[-3,4,-3,7.8],[-7,4,-7,7.8],[-7,7.8,-3,7.8],[-3,7.6,3,7.6],[3,4,3,7.6]].forEach(a=>bl(...a));for(let i=0;i<7;i++)bl(4.2+i*.0,1+i*.4,5.8,1+i*.4);BP.visible=false;
const pl=(x,z,w,d,c,o=.45)=>{const m=add(S,new T.PlaneGeometry(w,d),B(c,{transparent:true,opacity:o,depthWrite:false}),x,.03,z,0);m.rotation.x=-Math.PI/2;m.visible=false;return m};
const red4=[pl(0,9,18.6,9.7,0xe0392c),pl(0,-9,18.6,9.7,0xe0392c),pl(8.2,0,2.3,8,0xe0392c),pl(-8.2,0,2.3,8,0xe0392c)],gJ=pl(0,-4.7,18.6,18.2,0x9be25a,.4),gJ2=pl(0,4.7,18.6,18.2,0x9be25a,.4),bRed=pl(5,0,4.2,8.2,0xe0392c);
// cotas
const mkC=()=>{const g=G(S),m=B(0xffffff);const a=box(g,1,.07,.07,0,0,0,m,0),b=box(g,.07,.55,.12,0,0,0,m,0),c=box(g,.07,.55,.12,0,0,0,m,0);return{g,a,b,c}},cota=mkC(),setC=(p,q,k)=>{const e=p.clone().lerp(q,k);seg(cota.a,p,e);cota.b.position.copy(p);cota.c.position.copy(e);const r=Math.atan2(-(q.z-p.z),q.x-p.x);cota.b.rotation.y=cota.c.rotation.y=r};
// ---- gente
const mkP=(shirt,hair,opt={})=>{const g=G(S),skin=M(0xd99a6c),sh=M(shirt),pn=M(opt.p||0x22324a),b=G(g,0,.78,0);cyl(b,.27,.23,.72,6,0,.36,0,sh);const hd=G(b,0,.95,0);const f=ico(hd,.235,0,.02,0,skin,2);f.scale.y=1.12;const hr=add(hd,new T.SphereGeometry(.265,9,6,0,6.3,0,1.45),M(hair),0,.06,-.03);if(opt.l){const q=box(hd,.42,.42,.16,0,-.08,-.17,hair)}for(const s of[-.085,.085])box(hd,.04,.06,.03,s,.03,.225,0x15110f,0);const mo=box(hd,.11,.03,.02,0,-.1,.225,0x7a2a22,0);
 const arm=s=>{const a=G(b,s*.32,.66,0);cyl(a,.085,.075,.36,6,0,-.17,0,sh);const e=G(a,0,-.35,0);cyl(e,.07,.06,.32,6,0,-.14,0,skin);ico(e,.085,0,-.33,0,skin,1);return[a,e]},leg=s=>{const a=G(g,s*.13,.78,0);cyl(a,.12,.1,.4,6,0,-.2,0,pn);const k=G(a,0,-.39,0);cyl(k,.1,.085,.36,6,0,-.17,0,pn);box(k,.17,.11,.3,0,-.34,.05,opt.z||0x2a1a12);return[a,k]};
 const dr=[...Array(5)].map(()=>{const d=new T.Mesh(new T.IcosahedronGeometry(.07,1),B(0x79d2ff));b.add(d);return d});const bl=G(b);cyl(bl,.2,.24,.17,8,0,.74,0,0xc23a2e);box(bl,.13,.4,.07,.1,.52,.24,0xc23a2e);cyl(bl,.24,.275,.2,9,0,1.13,-.02,0xc23a2e);ico(bl,.075,0,1.27,-.02,0xf4efe2,1);bl.visible=false;const cup=cyl(g,.06,.05,.17,7,0,0,0,0xf4efe2);cup.visible=false;
 return{g,b,hd,skin,mo,A:[arm(-1),arm(1)],K:[leg(-1),leg(1)],dr,bl,s:opt.s||1}};
const PP=[mkP(0x1f6b7a,0x4a2c1a),mkP(0x9b2f6e,0x6b2f1a,{l:1}),mkP(0xc65d1e,0x33201a),mkP(0x3a51a8,0x1f1510),mkP(0xd2a21f,0x5a3820,{s:.72}),mkP(0xe98fb0,0x5a3820,{s:.42})];
// pose: tipo, x, z, giro [, x2, z2] ; fuera = y0
const pose=(p,i,t,d,s)=>{p.g.visible=!!d;if(!d)return;let[k,x,z,r=0,x2,z2]=d;const walk=k=='walk',q=walk?P(t,s[0],s[1]-.15):0;if(walk){const dx=x2-x,dz=z2-z;r=Math.atan2(dx,dz);x+=dx*q;z+=dz*q}p.g.position.set(x+PO[0],FY(x,z),z+PO[1]);p.g.rotation.set(0,r,0);p.g.scale.setScalar(p.s);
 const f=Math.sin(t*9+i*1.7),w=Math.sin(t*10+i),set=(a,rx,rz=0,e=-.25)=>{a[0].rotation.set(rx,0,rz);a[1].rotation.x=e},sit=/sit/.test(k);p.b.position.y=sit?.62:.78+(walk?.03*Math.abs(w):0);p.b.rotation.set(sit?-.08:0,0,0);p.K.forEach(([a,kn],j)=>{const sg=j?1:-1;a.position.y=sit?.62:.78;a.rotation.x=sit?-1.5:walk&&q<1?.6*w*sg:0;kn.rotation.x=sit?1.5:walk&&q<1?Math.max(0,-.7*w*sg):0});
 const hot=/hot/.test(k),joy=/joy/.test(k),cold=/cold/.test(k);if(hot){set(p.A[1],-1.5,.25,-1.7+.35*f);set(p.A[0],-.3,-.15,-.5);p.hd.rotation.set(.25,.12*f,.08)}else if(joy){set(p.A[0],-2.7+.18*f,-.25,-.15);set(p.A[1],-2.7-.18*f,.25,-.15);p.hd.rotation.set(-.12,.1*f,0);p.g.position.y+=sit?0:.16*Math.abs(Math.sin(t*7+i))}else if(cold){set(p.A[0],-.7,.4,-1.4);set(p.A[1],-.7,-.4,-1.4);p.hd.rotation.set(.1,.03*Math.sin(t*40),0)}else if(walk&&q<1){set(p.A[0],.6*w,0,-.4);set(p.A[1],-.6*w,0,-.4);p.hd.rotation.set(0,0,0)}else if(/point/.test(k)){set(p.A[1],-1.7+.06*f,.1,0);set(p.A[0],-.1,-.1);p.hd.rotation.set(-.1,0,0)}else{set(p.A[0],sit?-.85:-.12,-.08,sit?-.5:-.25);set(p.A[1],sit?-1+.05*f:-.12,.08,sit?-.9:-.25);p.hd.rotation.set(0,.25*Math.sin(t*1.3+i*2),0)}
 p.skin.color.copy(hot?C(0xff6644):C(0xd99a6c));p.mo.scale.set(joy?1.5:1,joy?3.2:hot?2.4:1,1);p.bl.visible=cold;p.dr.forEach((o,j)=>{const u=(t*1.25+j*.2)%1;o.visible=hot;o.position.set((j%2?1:-1)*(.22+u*.32),1.15+u*.4-u*u*1.2,.12);o.scale.setScalar(1.1-u*.5)})};
// perro
const dog=G(S),dm=M(0xa9682f);box(dog,.3,.28,.68,0,.42,0,dm);const dh=G(dog,0,.62,.4);box(dh,.28,.27,.28,0,.05,.04,dm);box(dh,.15,.13,.18,0,0,.24,0xd9a064);box(dh,.07,.06,.05,0,.05,.34,0x111111);for(const s of[-1,1]){box(dh,.08,.17,.05,s*.12,.24,-.02,0x6e3f1b);box(dh,.04,.05,.02,s*.08,.09,.185,0x111111,0)}const tail=G(dog,0,.52,-.34);box(tail,.07,.36,.07,0,.16,0,dm);const dl=[];for(const x of[-.1,.1])for(const z of[-.25,.25]){const l=G(dog,x,.3,z);box(l,.09,.32,.09,0,-.14,0,dm);dl.push(l)}
// ===== sol, rayos, flechas
const ball=new T.Mesh(new T.SphereGeometry(1.2,28,18),B(0xf5c530)),halo=new T.Mesh(new T.SphereGeometry(2.1,28,18),B(0xf0a531,{transparent:true,opacity:.35,depthWrite:false}));S.add(ball,halo);
function seg(m,p,q){const d=q.clone().sub(p),l=d.length();m.visible=l>.03;if(l<.03)return;m.position.copy(p).addScaledVector(d,.5);m.scale.set(l,1,1);m.quaternion.setFromUnitVectors(V(1,0,0),d.normalize())}
const bar=(c,w,o)=>{const m=new T.Mesh(new T.BoxGeometry(1,w,w),B(c,{transparent:true,opacity:o}));m.visible=false;S.add(m);return m};
const NR=8,rays=[...Array(NR)].map(()=>bar(0xf4c42c,.16,.85)),pipes=[...Array(6)].map(()=>bar(0xffffff,.16,1));
const arrow=c=>{const g=G(S),m=B(c,{transparent:true});for(const[r,x,z,l]of[[0,0,0,1.3],[.75,.36,.2,.62],[-.75,.36,-.2,.62]]){const o=new T.Mesh(new T.BoxGeometry(l,.05,.13),m);o.position.set(x,0,z);o.rotation.y=r;g.add(o)}g.m=m;g.visible=false;return g};
const air=[...Array(30)].map(()=>arrow(0xffffff)),flow=[...Array(15)].map(()=>arrow(0x4aa8ff)),dmp=[...Array(14)].map(()=>arrow(0x3f9bff));
const smell=[...Array(46)].map(()=>{const o=ico(S,.3,0,0,0,M(0x9ab83c,{transparent:true,opacity:.62}),1,0);o.userData=[rnd(),rnd(),rnd(),rnd()*6];o.visible=false;return o}),steam=[...Array(16)].map(()=>{const o=ico(Ba,.17,0,0,0,M(0xffffff,{transparent:true,opacity:.6}),1,0);o.userData=[rnd()-.5,rnd()-.5,rnd()];return o});
const rain=new T.InstancedMesh(new T.BoxGeometry(.022,.7,.022),B(0xc9e2f2,{transparent:true,opacity:.62}),900);rain.frustumCulled=false;S.add(rain);const rd=[...Array(900)].map(()=>[-14+rnd()*28,rnd()*16,-18+rnd()*34]),rO=new T.Object3D();
const flood=add(S,new T.PlaneGeometry(LX*2-.3,LZ*2-.3),new T.MeshLambertMaterial({color:0x4d8fb8,transparent:true,opacity:.66}),0,.02,0,0);flood.rotation.x=-Math.PI/2;const floodI=add(S,new T.PlaneGeometry(5.7,7.6),new T.MeshLambertMaterial({color:0x4d9fd0,transparent:true,opacity:.7}),0,.2,0,0);floodI.rotation.x=-Math.PI/2;const rip=[...Array(34)].map(()=>{const o=add(S,new T.RingGeometry(.28,.34,14),B(0xe4f3fb,{transparent:true,opacity:.7}),0,0,0,0);o.rotation.x=-Math.PI/2;o.userData=[-9+rnd()*18,-13+rnd()*26,rnd()];return o});
const dust=[...Array(30)].map((_,i)=>{const o=ico(S,.3,0,0,0,M(0xe9e4da,{transparent:true,opacity:.45}),1,0);o.userData=i/30*6.283;return o});
const lts=[...Array(21)].map((_,i)=>{const u=i/20;return add(H,new T.SphereGeometry(.11,10,8),B(0xffe09a),-6.6+u*13.2,2.62-.22*Math.sin(u*Math.PI*5)**2,5.15,0)});
const conf=[...Array(170)].map((_,i)=>{const o=add(S,new T.PlaneGeometry(.22,.14),B([0xe8503f,0xf2c93a,0x3f8fe0,0x4fb866,0xffffff][i%5],{side:T.DoubleSide}),0,0,0,0);o.userData=[-8+rnd()*16,4+rnd()*9,-4+rnd()*9,rnd()*6,.8+rnd()];return o});
const pel=ico(S,.2,0,.2,0,0xffffff,1);
// ===== corte de cimiento (maqueta aparte)
const DT=G(S,90,0,0);box(DT,9,3.6,5,0,-1.8,0,[M(0x8a5a38),M(0x8a5a38),M(0x7fa548),M(0x6b4327),M(0x8a5a38),M(0x8a5a38)]);box(DT,9.02,.9,5.02,0,-3.2,0,0x74482b,0);for(let i=0;i<34;i++){const o=ico(DT,.07+rnd()*.13,-4.3+rnd()*8.6,-.5-rnd()*2.9,2.5,rnd()<.5?0xb9a48a:0x9c8468);o.scale.z=.3}
box(DT,1.7,.7,5.06,-.4,-1.7,0,0xb7b3aa);box(DT,.62,1.6,5.05,-.4,-.62,0,brick(2.6,.9));box(DT,4.62,.22,5.04,2.2,.09,0,0xbdb6a6);box(DT,4.6,.05,5,2.2,.225,0,wood(3,3),0);const wu=G(DT);box(wu,.62,3.2,5.05,-.4,1.8,0,brick(2.6,1.7));box(wu,.09,3.1,4.95,-.05,1.82,0,0xe9e2d2);box(wu,.7,.08,5.1,-.4,3.44,0,wt,0);const lay=box(DT,.86,.13,5.3,-.4,.2,0,0x14161a);
const stT=(()=>{const k=document.createElement('canvas');k.width=k.height=256;const q=k.getContext('2d');let s=9;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<150;i++){const x=r()*256,y=256-r()*r()*230,a=18+r()*30;const g=q.createRadialGradient(x,y,0,x,y,a);g.addColorStop(0,'rgba(86,98,70,.5)');g.addColorStop(1,'rgba(86,98,70,0)');q.fillStyle=g;q.fillRect(0,0,256,256)}const t=new T.CanvasTexture(k);t.colorSpace=T.SRGBColorSpace;return t})();
const stain=add(DT,new T.PlaneGeometry(4.9,2.4),new T.MeshLambertMaterial({map:stT,transparent:true}),.004,1.35,0,0);stain.rotation.y=Math.PI/2;const wet=add(DT,new T.PlaneGeometry(.6,1),B(0x3f8fd8,{transparent:true,opacity:.55}),-.4,0,2.54,0);
const lt=(o,k)=>o.traverse(m=>{if(m.material)m.renderOrder=k});
let nLet=null;
// ===== luz
const MO={dia:['#6d93b0','#26364a',.95,0xdfe8f2,3.3,0xfff1d8,0x7fa548],tar:['#d8642c','#6d2513',.95,0xffd2ac,3.3,0xffa653,0x8f9a3a],inv:['#93a7b5','#44535f',1.0,0xe6eefc,2.7,0xfff0da,0x97a070],noc:['#2c2a5c','#0b0b1e',.95,0xa09ef0,.7,0x8fa2ff,0x4f7244],fie:['#6a3a86','#1d1236',.72,0xb59af0,.9,0xc79cff,0x587c46],llu:['#6f7f8d','#2b343f',1.15,0xc9d8e8,.75,0xdfe8f5,0x5f8048],man:['#e6b48c','#5b6f8a',1.0,0xffe6cf,3.0,0xffd49a,0x86a84e]};
// ===== planos  (l:1 = coordenadas relativas a la casa ya ubicada en z=-8.5)
const s0=Sn,w0=Wd,cp=k=>[['sit'+k,.55,.95],['sit'+k,1.65,.95]],fr=(x,z)=>[['joy',x-1.4,z,.1],['joy',x,z+.4,-.1],['joy',x+1.5,z,.2],['joy',x-2.8,z+.5,-.2],['joy',x+2.8,z+.6,.2]];
const SH=[];const A=(a,b,c0,c1,l0,l1,o={})=>SH.push([a,b,c0,c1,l0,l1,o]);
A(0,w0(0,4),[15,19,30],[13,17,27],[0,0,1],[0,0,1],{m:'dia',a:52,pe:[['walk',1,12,0,.6,6.5],['walk',2.2,12.8,0,1.8,7.2]],dg:[3.4,12.4,2.8,6.8]});
A(w0(0,4),s0(1),[-15,16,24],[-12,12.5,20],[0,.6,0],[0,.6,0],{m:'dia',a:52,pe:[['point',2.4,8.6,3.4],['joy',4,8.4,3.4]],dg:[1,8.8]});
A(s0(1),w0(1,5),[0,39,20],[0,37,18.5],[0,0,-2.2],[0,0,-2.2],{m:'dia',a:58,red:1,pe:[['stand',3,8,0],['stand',4.2,8,0]]});
A(w0(1,5),En(1)+.02,[8.3,2.6,15],[8.3,2.3,12.5],[8.2,1.2,0],[8.2,1.2,0],{m:'dia',a:62,f:46,pe:[['walk',8.2,8,0,8.2,-1.5],['walk',8.2,10,0,8.2,1]],dg:[8.2,4.5,8.2,-4]});
A(s0(2),w0(2,7),[19,28,-17],[17,25.5,-15],[0,0,1.5],[0,0,3],{m:'dia',a:54,pe:[['point',5,-9,0],['stand',6.4,-9,0]],dg:[3.6,-9]});
A(w0(2,7),s0(3),[-13,12,-22],[-10.5,9.5,-18.5],[0,.6,-3],[0,.6,-3],{m:'dia',a:60,jar:1,pe:[['walk',-4,-9,0,2,-6],['joy',3,-3,-2.6],['joy',-4,-3.4,2.6],['walk',5,-8,0,-1,-2],['joy',.4,-8.4,3]],dg:[-6,-6,4,-5],pel:1});
A(s0(3),w0(3,5),[13,11,-20],[12,10,-18.5],[0,.8,-1.5],[0,.8,-1.2],{m:'dia',m2:'inv',mk:[s0(3)+.4,w0(3,5)],a:60,a2:32,ak:[s0(3)+.5,w0(3,6)],pe:[['stand',2,-1.4,3],['stand',.6,-1.8,3],['stand',-1.4,-1.2,3]],dg:[3.6,-2]});
A(w0(3,5),w0(3,12),[13,14,-18],[11.5,12,-15.8],[0,.4,.6],[0,.4,1],{m:'inv',a:32,pe:[['stand cold',2.4,1.6,3],['stand cold',1,1.2,3],['stand cold',-.8,1.8,3]],dg:[3.8,1]});
A(w0(3,12),En(3)+.02,[15.5,12.5,-10.5],[13.6,10.8,-9],[1.2,.4,2],[1.4,.4,2],{m:'inv',a:32,ct:[V(3.4,.12,4.4),V(3.4,.12,-.4),w0(3,13)],pe:[['stand cold',.2,1.6,2.2],['stand cold',-1,1,2.2]],dg:[-2.4,1.6]});
A(s0(4),w0(4,9),[19,28,18],[17,25.5,16],[0,0,-1.5],[0,0,-3],{m:'dia',a:52,pe:[['point',6,9,3],['stand',7.2,9,3]],dg:[4.6,9]});
A(w0(4,9),s0(5),[-13,12,16],[-10.5,9.5,12.5],[0,.8,-1.5],[0,.8,-1.8],{m:'dia',a:50,jar2:1,pe:[['joy',2,3,.2],['joy',-3.4,2.4,.6],['walk',5,7,0,0,1],['joy',-.6,5.2,0],['walk',-6,5,0,3,6]],dg:[6,2,-4,4],pel:1});
A(s0(5),w0(5,5),[7.4,12,13],[6.2,10.3,11.2],[.4,.8,1.2],[.4,.8,1],{l:1,m:'dia',a:50,nr:1,pe:cp(''),dg:[2.3,2.9]});
A(w0(5,5),En(5)+.02,[12.4,4.4,8.8],[10.4,3.7,7.4],[.6,1.3,1.6],[.6,1.3,1.4],{l:1,m:'dia',m2:'tar',mk:[w0(5,5),w0(5,8)],a:46,hw:1,r:[w0(5,5),.05],pe:cp(' hot'),dg:[2.2,2.9]});
A(s0(6),w0(6,6),[13.5,7.4,14.5],[11.2,6,12.4],[1.8,2,3.4],[2.2,2.2,3.8],{l:1,m:'dia',a:55,ct:[V(3.45,2.95,4),V(3.45,2.95,5.05),w0(6,4)],pe:[['point',-.4,9.4,3],['stand',-1.8,9.6,3]],dg:[1.2,9.2]});
A(w0(6,6),w0(6,11),[15,5,9],[13.4,4.5,8],[0,2.6,2.6],[0,2.5,2.6],{l:1,m:'dia',a:78.8,hw:1,r:[w0(6,6)+.1,.04],pe:cp(''),dg:[2.2,2.9]});
A(w0(6,11),s0(7),[15,5,-5.6],[13.4,4.4,-4.6],[0,2.4,3.4],[0,2,3.2],{l:1,m:'inv',a:32,hw:1,sb:1,r:[w0(6,12),.04],pe:cp(' joy'),dg:[2.2,2.9]});
A(s0(7),w0(7,7),[12,15,11],[11,13,9.6],[3.4,.4,-.4],[3.8,.4,-.4],{l:1,m:'dia',m2:'tar',mk:[w0(7,2),w0(7,6)],a:24,west:1,nr:1,bred:1,pe:[['stand',.6,2.6,1.5],['stand',1.6,3,1.5]]});
A(w0(7,7),En(7)+.02,[8.2,5.4,6.6],[7.4,4.7,5.7],[4.5,.8,1.9],[4.5,.8,1.9],{l:1,m:'noc',a:50,nr:1,lamp:[5,2.2,2.2,16],pe:[['sit hot',4.4,1.7,.4],['sit hot',4.4,2.5,.4]]});
A(s0(8),w0(8,5),[-2,24,17],[-1.6,22.5,15.5],[0,0,-.6],[0,0,-.8],{l:1,m:'dia',a:56,nr:1,pe:[['point',.6,9,3.14],['stand',2,9,3.14]],dg:[-.8,9]});
A(w0(8,5),w0(8,9),[-10.4,9.6,7.8],[-9.4,8.6,6.8],[-4.6,.8,1.9],[-4.6,.8,1.9],{l:1,m:'man',a:26,east:1,nr:1,pe:[['sit joy',-4.6,1.7,-.7],['sit joy',-4.6,2.5,-.7]]});
A(w0(8,9),s0(9),[-7.2,8.4,5.6],[-6.6,7.4,4.9],[-4.7,.5,2],[-4.7,.5,2],{l:1,m:'noc',a:55,nr:1,lamp:[-5,2.2,2.2,3],zz:1,pe:[['lie',-5.4,1.66,1.57],['lie',-5.4,2.36,1.57]]});
A(s0(9),w0(9,8),[15,15,14],[13,12.6,12],[2.4,.6,0],[3.2,.6,0],{l:1,m:'dia',a:54,nr:1,pe:[['point',2,9.4,2.5],['stand',.6,9.6,2.5]],dg:[3.4,9.4]});
A(w0(9,8),w0(9,13),[9.4,8.4,8.6],[8.6,7.4,7],[5,.6,.4],[5,.6,-.4],{l:1,m:'dia',a:60,nr:1,pe:[['stand',4.4,-1.8,.3]]});
A(w0(9,13),s0(10),[21,9,12],[19,7.8,10.4],[5.4,1.4,-.2],[5.6,1.4,-.2],{l:1,m:'tar',a:24,west:1,rw:w0(9,13),pe:[]});
A(s0(10),w0(10,8),[3,20,12],[2.4,18,10.6],[1.6,0,-.3],[1.6,0,-.3],{l:1,m:'dia',a:62,nr:1,pip:1,pe:[['stand',-1.5,2.4,.4]]});
A(w0(10,8),s0(11),[-.2,7.2,4.4],[-.6,6.3,4],[-1.95,.8,2.5],[-1.95,.8,2.5],{l:1,m:'dia',a:72,nr:1,wat:1,f:40,pe:[['stand cold',-2.05,2.45,.7]]});
A(s0(11),w0(11,7),[5,17,13],[4,15,11],[.4,.2,-.4],[.4,.2,-.6],{l:1,m:'dia',a:58,nr:1,pe:[['point',2.6,5.6,3.1],['stand',4,5.4,3.1]],dg:[1,5.6]});
A(w0(11,7),w0(11,14),[2.6,15,6.6],[2.4,13,5],[2,0,-2.4],[2,0,-2.4],{l:1,m:'dia',a:62,nr:1,pip:2,pe:[0,['stand',4.4,-1.6,3]]});
A(w0(11,14),w0(11,17),[3,7.2,-.8],[2.7,6.3,-1.1],[1.5,.8,-2.75],[1.5,.8,-2.75],{l:1,m:'dia',a:72,nr:1,wat:2,f:40,pe:[['joy',1.4,-3,.5]]});
A(w0(11,17),s0(12),[8,12.5,8.6],[7,11,7],[2,.4,-2],[2,.4,-2.2],{l:1,m:'dia',a:58,nr:1,nuc:1,pip:2,pe:[['joy',1.4,-3,.5],['stand',-1.2,-2.5,3.1],['joy',4.2,-1.8,.4]]});
A(s0(12),w0(12,3),[1.6,4.4,1.8],[1,3.9,1],[-1.5,1.2,-3],[-1.5,1.2,-3],{l:1,m:'dia',a:60,nr:1,smell:1,f:46,pe:[0,['stand',-1.75,-2.6,3.14]]});
A(w0(12,3),En(12)+.02,[8.2,11.4,10.6],[7,10,9.2],[0,.6,.2],[0,.6,.2],{l:1,m:'dia',a:60,nr:1,smell:2,pe:[['sit hot',.55,.95],['stand',-1.75,-2.6,3.14],['sit hot',1.65,.95],['stand hot',-2.2,2.2,.6]],dg:[2.2,3]});
A(s0(13),w0(13,7),[7.4,7,-12.6],[5.4,5.4,-10.4],[0,1.2,-3],[0,1.4,-3.4],{l:1,m:'dia',a:56,nr:1,sz:-1,hb:1,pe:[0,['stand',-1.75,-2.6,3.14],['stand hot',.6,-2.4,3.1]]});
A(w0(13,7),s0(14),[6.4,20,15],[5,17.6,12.6],[0,0,0],[0,0,-.2],{l:1,m:'dia',a:62,nr:1,air:1,smell:3,pe:[['sit joy',.55,.95],['stand',-1.75,-2.6,3.14],['sit joy',1.65,.95],['joy',-2.2,2.2,.6]],dg:[2.2,3]});
A(s0(14),w0(14,6),[-12,8,16.5],[-10,6.6,14],[0,1,3],[0,1,3.4],{l:1,m:'llu',a:60,rain:1,pe:[['walk',4,9,0,.4,4.8],['walk',5.4,10,0,1.4,5.4]],dg:[6,9,2,5]});
A(w0(14,6),En(14)+.02,[6.8,8.6,11],[5.6,7.4,9.4],[.3,.4,1.6],[.3,.4,1.4],{l:1,m:'llu',a:60,rain:1,nr:1,wet:1,pe:[['stand hot',.2,3,.4],['stand hot',2.2,2.9,-.4],['stand hot',-1.8,1.2,.4]],dg:[1.1,1]});
A(s0(15),w0(15,8),[13,6.4,16],[11,5.2,13.6],[0,.9,3.4],[0,1,3.6],{l:1,m:'llu',a:60,rain:1,pe:cp('')});
A(w0(15,8),w0(15,16),[10.6,3.6,11.6],[9.4,3,10.4],[0,.5,5.6],[0,.5,5.8],{l:1,m:'llu',a:60,rain:1,slo:1,ct:[V(3.2,.9,4.1),V(3.2,.62,7.5),w0(15,12)],pe:cp('')});
A(w0(15,16),s0(16),[7,9.6,12.6],[6,8.4,11],[.2,.8,2],[.2,.8,1.8],{l:1,m:'llu',a:60,rain:1,nr:1,slo:1,pe:[['sit joy',.55,.95],['sit joy',1.65,.95],['joy',-1.8,1.2,.4]],dg:[2.2,3]});
A(s0(16),w0(16,8),[99,5,13],[97.6,4.4,11.4],[90.5,.7,.6],[90.5,.7,.6],{m:'dia',a:55,dt:1,pe:[['point',93.2,.6,-1.9]]});
A(w0(16,8),En(16)+.02,[96.6,3,10.6],[95.6,2.7,9.4],[90.2,.6,.9],[90.2,.8,.9],{m:'dia',a:55,dt:1,pe:[['stand hot',92.8,.2,-1.7]]});
A(s0(17),w0(17,8),[98.6,5.6,12.6],[97.2,5,11.2],[90.4,1,.6],[90.4,.8,.6],{m:'dia',a:55,dt:1,pe:[['point',93.2,.6,-1.9]]});
A(w0(17,8),w0(17,12),[95.4,2.6,9],[94.6,2.3,8.2],[90.1,.4,1],[90.1,.4,1],{m:'dia',a:55,dt:1,pe:[['joy',92.6,.2,-1.2]]});
A(w0(17,12),s0(18),[98.4,4.4,7],[97,3.9,5.8],[90.9,1.3,-.2],[90.9,1.3,-.2],{m:'inv',a:55,dt:1,bad:1,pe:[['stand hot',92.2,.6,-1.5],['stand hot',92.6,-1.2,-1.4]]});
A(s0(18),w0(18,6),[-6.4,4.6,13.4],[-5,3.6,11.4],[0,1.3,5],[0,1.4,5.2],{l:1,m:'dia',a:52,conf:s0(18)-.4,pe:[['joy',-.7,6,-.2],['joy',.7,6,.2],0,0,0,['joy',0,6.8,0]],dg:[1.8,6.7]});
A(w0(18,6),s0(19),[-10,10,8],[-8.8,8.8,6.8],[-4.7,.7,1.9],[-4.7,.7,1.9],{l:1,m:'dia',a:60,nr:1,pe:[['sit hot',-4.7,1.6,-.7],['sit hot',-4.7,2.5,-.7],0,0,['joy',-3.6,3,-.8],['joy',-5.7,3.1,-.4]],dg:[-6.2,1.2]});
A(s0(19),w0(19,8),[-14,13.5,18],[-12,11.4,15.4],[-3.6,.8,3.6],[-4,.8,4],{l:1,m:'dia',a:54,pe:[['point',-1,10,-2.4],['stand',.4,10.4,-2.4]],dg:[1.6,10]});
A(w0(19,8),w0(19,14),[-13,12,16.6],[-11,9.8,14.6],[-4,.8,4.4],[-4.4,.8,4.6],{l:1,m:'dia',a:54,pe:[['point',-1,10,-2.4],['joy',.4,10.4,-2.4],0,0,['joy',1.4,9.6,-2.2]],dg:[2.6,10]});
A(w0(19,14),s0(20),[-9.4,11.2,12.2],[-8.4,10,11],[-4.9,.7,5.9],[-4.9,.7,5.9],{l:1,m:'dia',a:58,nr:1,pe:[['stand',-4,5.4,-.4],0,0,0,['joy',-5,6.8,-.3],['sit joy',-5.6,6.1,-.3]],dg:[-4.2,6.9]});
A(s0(20),w0(20,2)-.05,[-9,5,17],[-7,4,14.4],[0,1.4,5.4],[0,1.4,5.6],{l:1,m:'fie',a:50,lamp:[0,2.3,2,40],conf:s0(20)-.2,pe:fr(0,6.4).concat([['joy',.9,8,0]]),dg:[2.2,8]});
A(w0(20,2)-.05,s0(21),[15,17,21],[13,14.4,18],[0,.6,0],[0,.6,0],{l:1,m:'fie',a:50,lamp:[0,2.3,2,40],conf:s0(20)-.2,nr:1,pe:fr(0,6.4).concat([['joy',.9,8,0]]),dg:[2.2,8]});
A(s0(21),s0(22),[13,22,17],[11.4,19.6,14.6],[0,0,-5],[0,0,-5.4],{m:'dia',a:52,blue:1,pe:[['point',1,1.6,3],['stand',2.3,1.6,3],0,0,['stand',3.4,2,3],['stand',.1,2,3]],dg:[4.6,1.8]});
A(s0(22),999,[-11,7,17],[13,25,27],[0,1.2,3],[0,0,2.2],{l:1,m:'fie',a:50,lamp:[0,2.3,2,40],pe:fr(0,6.4).concat([['joy',.9,8,0]]),dg:[2.2,8]});
window.DUR=En(22)+2.9;
// rebobinados: de cada error vuelve atras
const RW=[2,4,6,8,13,15,17].map(i=>[En(i-1)+.02,Sn(i)-.01,En(i-1),Math.max(Sn(i-1)+.2,En(i-1)-2.6)]);
const sP=V(0,0,0),l_=(x,y,z)=>V(x,y,z-8.5),TG=[
[w0(1,3),w0(1,5),'4 PASILLOS',1,V(0,0,9)],[w0(1,8),En(1),'NO LO USA NADIE',1,V(8.2,2.6,4)],[w0(2,9)+.2,s0(3)-.05,'UN SOLO JARDÍN',2,V(0,2.6,-4)],[w0(3,4),w0(3,5)-.02,'SUR',1,V(0,1.5,-7)],[w0(3,7),w0(3,12)-.05,'JULIO · SOL BAJO',3,V(0,4.6,6)],[w0(3,13)+.4,En(3),'4,8 m DE SOMBRA',1,V(3.4,.9,2)],
[w0(4,8)-.1,w0(4,9)-.02,'NORTE',2,V(0,1,8)],[w0(4,11),s0(5)-.05,'SOL TODO EL AÑO',2,V(0,3.8,-3)],[w0(5,7),En(5),'HORNO',1,l_(.8,2.9,1.2)],[w0(6,4)+.3,w0(6,6)-.02,'1 METRO',0,l_(3.45,3.9,4.6)],[w0(6,8),w0(6,11)-.02,'ENERO: LO TAPA',2,l_(0,4.2,4.4)],[w0(6,14),s0(7)-.05,'JULIO: PASA',3,l_(0,3.9,2)],
[w0(7,2),w0(7,7)-.02,'DORMITORIOS AL OESTE',1,l_(5,3.4,0)],[w0(7,9),En(7),'HORNO',1,l_(4.5,2.7,2)],[w0(8,3)+.35,w0(8,5)-.02,'AL ESTE',2,l_(-5,3.6,0)],[w0(8,6),w0(8,9)-.02,'SOL A LA MAÑANA',2,l_(-4.7,2.9,1.8)],[w0(8,10),s0(9)-.05,'FRESCOS',3,l_(-4.6,2.5,2)],
[w0(9,3)+.4,w0(9,8)-.02,'AL OESTE, LO QUE MENOS USÁS',0,l_(5,4,0)],[w0(9,9),w0(9,10)+.2,'GARAJE',0,l_(5,2.2,2)],[w0(9,12)-.05,w0(9,13)-.02,'LAVADERO',0,l_(4.8,2.2,-3)],[w0(9,15),s0(10)-.05,'ESCUDO',2,l_(6.4,3.9,0)],
[w0(10,4),w0(10,8)-.02,'12 m DE CAÑO',1,l_(1.8,.8,-.3)],[w0(10,10),En(10),'AGUA FRÍA',3,l_(-2,2.9,2.3)],[w0(11,8),w0(11,14)-.02,'4 m DE CAÑO',2,l_(3.4,1,-3.4)],[w0(11,14)+.2,w0(11,17)-.05,'CALIENTE YA',2,l_(1.4,2.7,-3)],[w0(11,20),s0(12)-.05,'NÚCLEO HÚMEDO',2,l_(2,3.4,-2.6)],
[w0(12,5),En(12),'OLOR EN TODA LA CASA',1,l_(0,3,0)],[w0(13,9)+.1,s0(14)-.05,'AIRE CRUZADO',2,l_(0,2.9,0)],[w0(14,9),En(14),'AGUA ADENTRO',1,l_(.3,2.9,1.4)],[w0(15,6)+.2,w0(15,8)-.02,'2 ESCALONES',2,l_(1.2,1.4,7.8)],[w0(15,12),w0(15,16)-.02,'2 cm POR METRO',2,l_(3.2,1.7,5.6)],[w0(15,17),s0(16)-.05,'SECO',2,l_(.6,2.9,1)],
[w0(16,3),w0(16,8)-.02,'HUMEDAD',1,V(90.2,3.9,0)],[w0(16,10),En(16),'SUBE POR LA PARED',1,V(89.8,2.7,1.6)],[w0(17,7),w0(17,8)-.02,'CAPA AISLADORA',2,V(90.4,1.9,2.4)],[w0(17,9),w0(17,12)-.02,'NO PASA',2,V(89.8,1.3,2.5)],[w0(17,14),s0(18)-.05,'DESPUÉS',1,V(90.2,3.5,0)],
[w0(18,8),s0(19)-.05,'NO ENTRAN',1,l_(-4.7,2.9,1.8)],[w0(19,7),w0(19,8)-.02,'POR ACÁ CRECE',0,l_(-5,3.6,6)],[w0(19,15)+.1,s0(20)-.05,'SIN ROMPER NADA',2,l_(-4.9,2.9,6)],[w0(21,3),s0(22)-.05,'TODAVÍA ES UN PLANO',0,V(0,4.4,-8)]],COL=['#20242a','#c0332c','#4da866','#3c7fb8'];
const KEY=new Set('lote casa medio cuatro pasillos punta jardín sur invierno sombra tres cinco metros norte sol verano living alero metro alto enero bajo julio dormitorios oeste horno este mañana frescos garaje lavadero escudo baño termotanque balde caliente cocina caños plata agua enseguida núcleo húmedo olor ventana aire cruza llueve puerta escalones pendiente patio centímetros afuera humedad tierra pared capa aisladora mangos dolor cabeza pibe crece cuarto romper felicitaciones diseñar ladrillo errores'.split(' '));
const solids=ev=>[[-4.25,4.25,2.85,3.15],[3.8,4,2.45,2.85],[4,4+1.05*ev,2.62,2.82],[-30,30,-1,.06],[-4,4,0,.18],[.55,1.35,.3,1.45]],cast=(z,y,dz,dy,ob)=>{for(let k=0;k<900;k++){z+=dz*.03;y+=dy*.03;for(const o of ob)if(z>o[0]&&z<o[1]&&y>o[2]&&y<o[3])return[z,y]}return[z,y]};
// mudanza de la casa: levanta, vuela, cae
const FY0=FY;const mv=(t,a,d=.95)=>{const u=P(t,a,a+d);return[E(P(u,.12,.78)),u<=0||u>=1?0:u<.72?4.2*Math.sin(Math.min(1,u/.36)*Math.PI/2):4.2*drop(u,.72,.28)]};
const scene=t=>{
 if(!nLet){const k=document.createElement('canvas');k.width=k.height=256;const q=k.getContext('2d');q.font='800 170px AR';q.textAlign='center';q.fillStyle='#fff';q.fillText('N',128,240);q.beginPath();q.moveTo(128,8);q.lineTo(178,86);q.lineTo(78,86);q.fill();const m=new T.CanvasTexture(k);nLet=add(S,new T.PlaneGeometry(2.6,2.6),B(0xffffff,{map:m,transparent:true,opacity:.85,depthWrite:false}),-7.7,.05,12,0);nLet.rotation.x=-Math.PI/2;nLet.rotation.z=Math.PI}
 const s=SH.find(x=>t<x[1])||SH[SH.length-1],o=s[6],end=Math.min(s[1],DUR),kk=P(t,s[0],end),k=1-(1-kk)**2,dz=o.l?-8.5:0;PO=[0,dz];
 cam.fov=o.f||40;cam.updateProjectionMatrix();{const Z=o.z||1.06,q=[0,0,dz];const lk=s[4].map((v,i)=>L(v,s[5][i],k)+q[i]);cam.position.set(...s[2].map((v,i)=>lk[i]+(L(v,s[3][i],k)+q[i]-lk[i])*Z));cam.lookAt(...lk)}cam.updateMatrixWorld();
 const a=MO[o.m],b=MO[o.m2||o.m],mk=o.m2?E(P(t,...o.mk)):0,mc=i=>C(a[i]).lerp(C(b[i]),mk),mn=i=>L(a[i],b[i],mk),hx=c=>'#'+c.getHexString();
 const hz=V(0,0,0);cam.getWorldDirection(hz);hz.y=0;hz.normalize().multiplyScalar(180).add(cam.position);hz.y=0;hz.project(cam);const hy=o.dt?55:cl((1-hz.y)/2*100,5,80);
 $('g').style.background=`radial-gradient(ellipse 95% 60% at 50% ${hy}%,${hx(mc(0))},${hx(mc(1))})`;hemi.intensity=mn(2);hemi.color.copy(mc(3));sun.intensity=mn(4);sun.color.copy(mc(5));grass.color.copy(mc(6));lamp.intensity=o.lamp?o.lamp[3]:0;if(o.lamp)lamp.position.set(o.lamp[0],o.lamp[1]+HY,o.lamp[2]+dz);
 const alt=L(o.a,o.a2??o.a,o.ak?E(P(t,...o.ak)):0)*Math.PI/180,ca=Math.cos(alt),sa=Math.sin(alt),cx=o.dt?90:0,cz=dz;if(o.west||o.east)sun.position.set((o.west?1:-1)*ca*50,sa*50,cz+7);else sun.position.set(cx+(o.r||o.dt?(o.dt?18:0):-10),sa*50,cz+ca*50*(o.sz||1));sun.target.position.set(cx,0,cz);
 const dt=!!o.dt;gd.visible=!dt;DT.visible=dt;[fN,fS,fE,fW].forEach(f=>f.visible=!dt);NBs.forEach(n=>n.visible=!dt&&!(Math.hypot(n.position.x-cam.position.x,n.position.z-cam.position.z)<11&&cam.position.y<14));if(!dt){fW.visible=!(cam.position.x>9&&cam.position.y<6);fE.visible=!(cam.position.x<-9&&cam.position.y<6);fS.visible=!(cam.position.z<-14&&cam.position.y<9);fN.visible=!(cam.position.z>14&&cam.position.y<4)}nLet.visible=!dt;BP.visible=!!o.blue;BP.children.forEach((c,i)=>c.visible=t>s0(21)+.1+i*.05);
 // ---- estado de la obra
 const t1=w0(2,2),t2=w0(4,2),[m1,y1]=mv(t,t1),[m2,y2]=mv(t,t2),up=t>w0(15,1)?.62*back(P(t,w0(15,1),w0(15,1)+.45)):0;HZ=L(L(0,8.5,m1),-8.5,m2);HY=up;H.position.set(0,HY+y1+y2+drop(t,w0(0,5),.6)*14,HZ);H.visible=t>w0(0,5)&&!dt&&!o.blue;
 gH.visible=t>w0(0,2)&&t<w0(0,7)||false;gH1.visible=t>t1-.35&&t<t1+.95;gH2.visible=t>t2-.35&&t<t2+.95||!!o.blue;
 const nr=!!o.nr;[Rc,Rb,Rg,Rn].forEach(r=>r.visible=!nr);
 eave.visible=t>w0(6,3);eave.position.y=drop(t,w0(6,3))*8;eave.position.z=Math.min(1.2,drop(t,w0(6,3))*5);gEv.visible=t>w0(6,1)-.2&&t<w0(6,3)+.3;const ev=t>w0(6,3)+.4?1:0;
 // alas: dormitorios oeste->este, garaje este->oeste
 const tb0=w0(8,1),ub=P(t,tb0,tb0+1.05),kb=E(P(ub,.14,.74));Bd.position.set(L(5,-5,kb),ub>0&&ub<1?(ub<.72?5*Math.sin(Math.min(1,ub/.36)*Math.PI/2):5*drop(ub,.72,.28)):0,0);Bd.scale.x=kb<.5?1:-1;const tg0=w0(9,2);const gone=t>tb0+.1;Ga.position.set(gone?5:-5,gone?(t<tg0?E(P(t,tb0,tb0+.4))*14:drop(t,tg0,.62)*12):0,0);Ga.scale.x=gone?1:-1;Ga.visible=!gone||t>tg0;if(t>tb0&&t<tb0+.45){Ga.visible=true;Ga.position.set(-5,E(P(t,tb0,tb0+.45))*14,0);Ga.scale.x=-1}Bd.visible=!(o.hw&&t<tb0);if(o.hw&&t>tg0)Ga.visible=false;gBe.visible=t>tb0-.3&&t<tb0+1.05;gGo.visible=t>tg0-.45&&t<tg0+.6;
 // bano
 const tm=w0(11,2),[mb,yb]=mv(t,tm,.9);Ba.position.set(L(-1.75,1.75,mb),yb*.8,L(2.62,-2.62,mb));Ba.children.forEach((c,i)=>0);gBa.visible=t>tm-.35&&t<tm+.9;Ba.visible=!o.hw;
 const wo=o.wat;wat.forEach((d,i)=>{d.visible=!!wo;const[x,z,p]=d.userData,q=(t*1.9+p)%1;d.position.set(-.72+x*.7,2-q*1.75,-.72+z*.7);d.material.color.set(wo==2?0xffc58a:0x4aa8ff)});bkt.visible=wo==1;bw.position.y=L(.06,.29,P(t,w0(10,8),En(10)));steam.forEach(d=>{const[x,z,p]=d.userData,q=(t*.6+p)%1;d.visible=wo==2;d.position.set(-.5+x*1.1,.6+q*2.2,-.4+z*1.1);d.scale.setScalar((.6+q)*Math.min(1,(1-q)*3)+.01)});
 // ventana cocina
 const tk=w0(13,3);kPlug.visible=t<tk;kWin.visible=t>=tk;kWin.position.y=drop(t,tk)*7;kWin.position.z=-3.9-Math.min(1.1,drop(t,tk)*4);gKw.visible=t>tk-.6&&t<tk+.4;
 // patio y escalones
 const sl=E(P(t,w0(15,8),w0(15,9)+.4));pat.rotation.x=sl*.055;grt.visible=sl>.5;stp.visible=t>w0(15,4);stp.position.y=drop(t,w0(15,4))*6;pat.visible=t>w0(0,5);
 // ampliacion
 const tn=w0(19,13);Nw.visible=t>tn;Nw.position.y=drop(t,tn,.62)*11;gN.visible=t>w0(19,7)&&t<tn+.5;gNu.visible=!!o.nuc&&t>w0(11,19);if(gNu.visible)gNu.children[0].material.opacity=.16+.1*Math.sin(t*7);
 plin.visible=pat.children[1].visible=true;
 // colores en el piso
 red4.forEach((r,i)=>{r.visible=!!o.red&&t>w0(1,2)+i*.13;r.material.opacity=.36+.14*Math.sin(t*9+i)});gJ.visible=!!o.jar&&t>w0(2,9);gJ2.visible=!!o.jar2;for(const g of[gJ,gJ2])g.material.opacity=.2+.12*Math.sin(t*6);bRed.visible=!!o.bred&&t>w0(7,2);bRed.position.set(5,3.3,dz);bRed.material.opacity=.3+.15*Math.sin(t*9);
 cota.g.visible=!!o.ct&&t>o.ct[2]-.1;if(cota.g.visible){const q=V(0,0,dz);setC(o.ct[0].clone().add(q),o.ct[1].clone().add(q),E(P(t,o.ct[2]-.1,o.ct[2]+.45))+.001)}
 // canos
 pipes.forEach(p=>p.visible=false);if(o.pip){const pt=o.pip==1?[[5.9,-3.2],[5.9,-1],[5.9,-.3],[-1.75,-.3],[-1.75,1.6]]:[[5.9,-3.3],[1.4,-3.3],[-1.4,-3.3]],q0=o.pip==1?w0(10,2):w0(11,6);let T_=E(P(t,q0,q0+(o.pip==1?1.7:.7))),tot=0;const len=pt.slice(1).map((p,i)=>Math.hypot(p[0]-pt[i][0],p[1]-pt[i][1]));const sum=len.reduce((x,y)=>x+y,0);let left=T_*sum;len.forEach((l,i)=>{if(left<=0)return;const q=Math.min(1,left/l);left-=l;seg(pipes[i],V(pt[i][0],HY+.42,pt[i][1]+dz),V(L(pt[i][0],pt[i+1][0],q),HY+.42,L(pt[i][1],pt[i+1][1],q)+dz));pipes[i].material.color.set(o.pip==1?0xe8432e:0x4fd07a)})}
 // sol y rayos (parten de afuera, angulo real)
 const d0=L(6.4,8.8,cl(alt/1.4));sP.set(0,1.5+sa*d0,3.9+ca*d0+dz);ball.visible=halo.visible=!!(o.hw);if(o.rw){sP.set(7+ca*8,1.6+sa*8,dz+1);ball.visible=halo.visible=true}ball.position.copy(sP);halo.position.copy(sP);halo.scale.setScalar(1+.04*Math.sin(t*5));
 const ob=solids(ev);rays.forEach((m,i)=>{m.visible=false;const hi=alt>1,off=(i-(NR-1)/2)*(hi?.62:.29)-(hi?1.1:.2);if(o.r){const X=-2.4+((i*3)%8)*.68;let z0=3.9+ca*d0+sa*off,y0=1.5+sa*d0-ca*off;const q=E(P(t,o.r[0]+i*o.r[1],o.r[0]+.4+i*o.r[1]));if(q<=0)return;const hh=cast(z0,y0,-ca,-sa,ob);seg(m,V(X*.35,y0,z0+dz),V(L(X*.35,X,q),L(y0,hh[1],q),L(z0,hh[0],q)+dz))}else if(o.rw){const z=-3.4+i*.95,y=.5+((i*3)%8)*.3,q=E(P(t,o.rw+i*.04,o.rw+.4+i*.04));if(q>0)seg(m,V(7+ca*7.4,y+sa*7.4,z*.4+1+dz),V(L(7+ca*7.4,7.05,q),L(y+sa*7.4,y,q),L(z*.4+1,z,q)+dz))}m.material.opacity=.8+.12*Math.sin(t*8+i)});
 // aire, olor, lluvia
 air.forEach((g,i)=>{g.visible=!!o.air;if(!o.air)return;const ln=i%6,q=(t*.4+i*.137)%1,z=L(13,-9,q),x=-2.4+ln*.95,sq=Math.exp(-(((z+2)/5)**2));g.position.set(L(x*1.8,x*.62,sq),HY+1.75-.15*(ln%2)+.1*Math.sin(z+i),z+dz);g.rotation.y=Math.PI/2;g.scale.setScalar(.95);g.m.opacity=.95*Math.min(1,q*7,(1-q)*7)});
 smell.forEach((d,i)=>{const[x,z,q0,p]=d.userData;d.visible=!!o.smell;if(!o.smell)return;const q=(t*.35+q0)%1;if(o.smell==1){d.visible=i<22;d.position.set(-1.85+(x-.5)*(.3+q*1.6),1.25+q*2.1,-3.3+(z-.4)*(.3+q*1.5)+dz);d.scale.setScalar(.35+q*.9)}else{const g=o.smell==3?P(t,s[0]+.1,s[0]+1.3):0;const X=-2.7+x*5.4,Z=-3.4+z*7;d.position.set(X+.25*Math.sin(t+p),1.5+q0*1.3+.15*Math.sin(t*1.4+p),L(Z,-9,g*g)+dz);d.scale.setScalar((1.25+.2*Math.sin(t*2+p))*P(t,(o.smell==2?s[0]:-9)-.2+q0*.7,(o.smell==2?s[0]:-9)+.3+q0*.7)*(1-g*.8)+.01)}});
 rain.visible=!!o.rain;if(o.rain){rd.forEach((r,i)=>{let y=(r[1]-t*17)%16;if(y<0)y+=16;const x=r[0]+y*.06,z=r[2]+4;const over=!0&&Math.abs(x)<7.1&&z-HZ>-4.2&&z-HZ<(Math.abs(x)<3.2?5:4.2)&&y<3.2+HY;const near=Math.hypot(x-cam.position.x,y-cam.position.y,z-cam.position.z)<7;rO.position.set(x,near||over||(o.nr&&Math.abs(x)<7.1&&Math.abs(z-HZ)<4.2)?-50:y,z);rO.updateMatrix();rain.setMatrixAt(i,rO.matrix)});rain.instanceMatrix.needsUpdate=true}
 const fl=o.rain?(t<s0(15)?L(.05,.24,P(t,s0(14),En(14))):.24):0;flood.visible=!!o.rain;flood.position.y=fl;floodI.visible=!!o.wet;floodI.position.set(0,fl+.03,dz);floodI.scale.y=E(P(t,w0(14,6),w0(14,9)))+.01;floodI.position.z=dz+3.8*(1-floodI.scale.y);rip.forEach(r=>{const[x,z,p]=r.userData,q=(t*1.4+p)%1;r.visible=!!o.rain&&!(Math.abs(x)<7.1&&z-HZ>-4.2&&z-HZ<7.7);r.position.set(x,fl+.02,z);r.scale.setScalar(.3+q*1.5);r.material.opacity=.7*(1-q)});
 flow.forEach((g,i)=>{g.visible=!!o.slo&&t>w0(15,9);if(!g.visible)return;const q=(t*.55+Math.floor(i/5)/3+(i%5)*.11)%1,z=4.3+q*3.4;g.position.set(-2.4+(i%5)*1.2,HY+.2-(z-4)*.055,z+dz);g.rotation.set(0,-Math.PI/2,0);g.scale.setScalar(.6);g.m.opacity=Math.min(1,q*5,(1-q)*5)});
 // corte de cimiento
 if(dt){const lf=w0(17,3),ld=w0(17,5),up2=t>s0(17)&&!o.bad?1.5*E(P(t,s0(17)+.35,s0(17)+.95))*(t<ld+.85?1:drop(t,ld+.85,.5)):0;wu.position.y=up2+(t>ld+.85&&!o.bad?.12:0);lay.visible=t>ld-.1&&!o.bad&&t>s0(17);lay.position.z=L(7,0,back(P(t,ld-.1,ld+.55)));const ok=t>ld+.85&&!o.bad,rs=o.bad?1:t<s0(17)?E(P(t,w0(16,3),En(16)-.3)):0;stain.visible=rs>.02;stain.scale.y=Math.max(.02,rs);stain.position.y=.3+1.2*rs;stain.position.x=.004;const wh=ok||t>s0(17)&&!o.bad?1.5:1.5+2.1*rs;wet.scale.y=wh;wet.position.y=-1.35+wh/2;dmp.forEach((g,i)=>{g.visible=i<8;const q=(t*.32+i/8)%1,top=ok||t>s0(17)&&!o.bad?-.05:L(-.2,2,rs);g.position.set(90-.4,L(-2.6,top,q),2.6);g.rotation.set(Math.PI/2,0,Math.PI/2,'ZYX');g.scale.setScalar(.55);g.m.opacity=Math.min(1,q*5,(1-q)*5)})}else dmp.forEach(g=>g.visible=false);
 FY=dt?(x=>.25):FY0;
 // polvo
 let D=null;for(const q of[[w0(0,5)+.22,0,0,8.4,.1,.62],[t1+.8,0,8.5,8.4,.1,.62],[t2+.8,0,-8.5,8.4,.1,.62],[tb0+.86,-5,-8.5,3.4,.1,1.3],[tg0+.23,5,-8.5,3.4,.1,1.3],[tn+.23,-5,-2.6,2.9,.1,1]])if(t>=q[0]&&t<q[0]+.7)D=q;dust.forEach(d=>{d.visible=!!D;if(!D)return;const u=P(t,D[0],D[0]+.7),r=D[3]*(1+.3*Math.sqrt(u));d.position.set(D[1]+Math.cos(d.userData)*r,.3+u*.5,D[2]+Math.sin(d.userData)*r*D[5]);d.scale.set((1-u)*1.4+.01,(1-u)*.9+.01,(1-u)*1.4+.01)});
 lts.forEach((l,i)=>{l.visible=o.m=='fie';l.scale.setScalar(.95+.2*Math.sin(t*5+i))});conf.forEach(c=>{c.visible=!!o.conf;if(!o.conf)return;const[x,y,z,p,v]=c.userData;c.position.set(x+Math.sin(t*2+p)*.4,Math.max(.03,y-((t-o.conf)*2.6*v)%12),z+dz+6);c.rotation.set(t*4*v+p,p,t*3)});
 PP.forEach((p,i)=>{pose(p,i,t,o.pe&&o.pe[i],s);if(o.pe&&o.pe[i]&&o.pe[i][0]=='lie'){const d=o.pe[i];p.g.position.set(d[1],HY+.86,d[2]+dz);p.g.rotation.set(-Math.PI/2,0,-Math.PI/2,'YXZ');p.K.forEach(([a,k])=>{a.rotation.x=0;k.rotation.x=0});p.A.forEach(a=>{a[0].rotation.set(0,0,0);a[1].rotation.x=0});p.b.rotation.set(0,0,0);p.hd.rotation.set(0,0,0)}});
 if(o.wat)PP.forEach(p=>p.bl.visible=false);dog.visible=!!o.dg;if(o.dg){let[x,z,x2,z2]=o.dg,m=x2!==undefined,q=m?P(t,s[0],end):0,r=m?Math.atan2(x2-x,z2-z):-.5+.2*Math.sin(t);if(m){x+=(x2-x)*q;z+=(z2-z)*q}dog.position.set(x,FY(x,z)+(m?.08*Math.abs(Math.sin(t*12)):0),z+dz);dog.rotation.y=r;dl.forEach((l,i)=>l.rotation.x=m?.7*Math.sin(t*14+(i%3?0:3.1)):0);tail.rotation.set(-.6,0,.7*Math.sin(t*15));dh.rotation.set(.06*Math.sin(t*6),.3*Math.sin(t*1.5),0)}
 pel.visible=!!o.pel;if(o.pel){const u=(t*.9)%2,q=u<1?u:2-u;pel.position.set(L(-3.6,2.6,q),.2+1.5*Math.sin(q*Math.PI),(o.jar2?3:-3.4));pel.rotation.set(t*7,0,t*5)}
 flame.scale.setScalar(1+.4*Math.sin(t*22));$('zz').style.display=o.zz?'block':'none';if(o.zz){const v=V(-5.5,1.7,2+dz).project(cam);$('zz').style.left=(v.x+1)/2*W+'px';$('zz').style.top=(1-v.y)/2*H_-50-((t*40)%60)+'px';$('zz').style.opacity=1-((t*40)%60)/60}
 R.render(S,cam)};

window.seek=t=>{
 const rw=RW.find(r=>t>=r[0]&&t<r[1]),tt=rw?L(rw[2],rw[3],P(t,rw[0],rw[1])):t;scene(tt);
 $('vhs').style.display=rw?'block':'none';let f='none',tr='none';if(rw){f='grayscale(.72) contrast(1.12) brightness(1.08)';tr=`translateX(${6*Math.sin(t*90)}px) scale(1.03)`;$('sc').style.backgroundPosition=`0 ${(t*2600)%1280}px`;$('l1').style.top=(t*2100)%1280+'px';$('l2').style.top=(1280-(t*1500)%1280)+'px'}
 else for(const c of WH){const d=t-c;if(d>-.075&&d<.09){const k=1-Math.abs(d)/.09,g=d<0?-1:1;f=`blur(${Math.max(0,k*11).toFixed(1)}px)`;tr=`translateX(${(-g*k*150).toFixed(0)}px) scale(${(1+.42*k).toFixed(3)})`}}
 $('g').style.filter=f;$('g').style.transform=tr;
 const el=$('tag'),tg=rw?null:TG.find(x=>t>=x[0]&&t<x[1]);el.style.display=tg?'block':'none';if(tg){const v=tg[4].clone();if(t>w0(15,2)&&v.x<80)v.y+=HY*.6;v.project(cam);let x=(v.x+1)/2*W,y=(1-v.y)/2*H_;el.textContent=tg[2];el.style.background=COL[tg[3]];el.style.setProperty('--c',COL[tg[3]]);const hw=el.offsetWidth/2+22;el.style.left=cl(x,hw,W-hw)+'px';el.style.top=cl(y,235,720)+'px';el.style.transform=`translate(-50%,-50%) scale(${back(P(t,tg[0],tg[0]+.2))})`}
 const ws=window.WORDS;let i=-1;for(let j=0;j<ws.length;j++)if(t>=ws[j][0]-.03)i=j;const w=ws[i],c=$('w');if(w&&!rw&&t<Math.max(w[1]+.3,Math.min((ws[i+1]||[0])[0]-.03,w[1]+.6))){const s=w[2].replace(/[.,:?¿]/g,'');c.textContent=s;c.style.color=KEY.has(s.toLowerCase())?'#e6d3a3':'#fff';const u=t-w[0]+.03;c.style.opacity=L(.45,1,P(u,0,.07));c.style.transform=`translateX(-50%) translateY(${L(7,0,E(P(u,0,.1)))}px)`}else c.style.opacity=0;
 const c0=En(22)-.9,q=back(P(t,c0,c0+.35)),tx=['EL OLOR','LA HUMEDAD','EL OESTE'],u=t-c0-.4,wi=cl(Math.floor(u/1.05),0,2);$('cta').style.transform=`translateX(-50%) scale(${q})`;$('ct').textContent=u<0?'':tx[wi].slice(0,Math.floor((u-wi*1.05)/.05)+1);$('snd').style.opacity=P(t,c0+1.1,c0+1.35)};
const WH=[1,3,5,7,9,10,11,12,14,16,18,19,20,21,22].map(i=>Sn(i)).concat([w0(5,5),w0(8,9),w0(11,14),w0(17,12)]);
document.fonts.load('800 40px AR').then(()=>{seek(0);window.OK=1});
