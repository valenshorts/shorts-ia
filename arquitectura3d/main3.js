import * as T from 'three';
const W=720,H=1280,R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true}),$=i=>document.getElementById(i);
R.setPixelRatio(devicePixelRatio);R.setSize(W,H);R.setClearColor(0,0);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;$('g').appendChild(R.domElement);
const S=new T.Scene(),cam=new T.PerspectiveCamera(40,W/H,.1,500);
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
// ---- lote
const grass=M(0x7fa548);const gd=add(S,new T.PlaneGeometry(400,400),grass,0,0,0,0);gd.rotation.x=-Math.PI/2;
const wc=M(0x7d776b),cap=M(0xd8cfb4),fence=G(S);const LX=13.5,LZ=[-12.5,22];for(const x of[-LX,LX]){box(fence,.3,1.7,LZ[1]-LZ[0],x,.85,(LZ[0]+LZ[1])/2,wc);box(fence,.42,.1,LZ[1]-LZ[0]+.3,x,1.75,(LZ[0]+LZ[1])/2,cap,0)}const fz=LZ.map(z=>{const g=G(fence,0,0,z);box(g,LX*2,1.7,.3,0,.85,0,wc);box(g,LX*2+.3,.1,.42,0,1.75,0,cap,0);return g});
const back0=G(S),side0=G(S);const nb=(p,x,z,w,d,c,r=0)=>{const g=G(p,x,0,z);g.rotation.y=r;box(g,w,3.2,d,0,1.6,0,c);box(g,w+.9,.35,d+.9,0,3.35,0,0x5f4636);for(const s of[-w*.24,w*.24])for(const f of[1,-1])box(g,1.7,1.2,.1,s,1.7,f*(d/2+.03),0x3a6d8a,0)};
nb(back0,-9,-21,10,8,0xa39c8e);nb(back0,6,-22,10,8,0xb5ab9a);nb(back0,20,-20,9,8,0x9a9488);for(const z of[-6,8,21]){nb(side0,-22,z,9,9,z>0?0xb5ab9a:0xa39c8e,1.57);nb(side0,22.5,z,9,9,z>0?0xa39c8e:0xb5ab9a,1.57)}nb(S,-9,34,10,8,0xa39c8e);nb(S,8,35,10,8,0xb5ab9a);
const lfm=[M(0x46702a),M(0x3c6324)];const tree=(p,x,z,s)=>{const g=G(p,x,0,z);cyl(g,.16,.22,1.8,6,0,.9,0,0x5b3c22);const a=ico(g,1.15,0,2.6,0,lfm[0],1),b=ico(g,.8,.5,2,.3,lfm[1],1);a.scale.y=1.25;g.scale.setScalar(s);g.rotation.y=x};
[[-11.6,-10.6,1.1],[11.7,-10.4,1.2],[-3,-14.5,1.3],[1.5,-15,1.1]].forEach(a=>tree(back0,...a));[[-11.8,3,1],[-11.8,14,1.2],[-15.5,2,1.3],[-15.6,14.6,1.2],[15.8,3.5,1.3],[15.6,15,1.2]].forEach(a=>tree(side0,...a));tree(S,-5,24.5,1.3);tree(S,3,25,1.2);
for(let i=0;i<7;i++){const s=ico(S,.42,-12.7,.35,-9+i*4.6,lfm[1],1);s.scale.y=1.1}
// ---- casa
const h=G(S),wall=M(0xd9cfbd),wt=M(0xf4eee0),sideW=G(h),roofG=G(h),BW=3.1,WY=.27+BW/2;
const wl=(p,w,d,x,z,hh=BW,y0=.27,m=wall)=>{box(p,w,hh,d,x,y0+hh/2,z,m)};const capw=(p,w,d,x,z)=>box(p,w+.02,.07,d+.02,x,.27+BW+.035,z,wt,0);
box(h,10.6,.27,7.2,0,.135,0,[M(0xb9b2a4),M(0xb9b2a4),new T.MeshLambertMaterial({map:tex(128,128,woodD,4,5)}),M(0xb9b2a4),M(0xb9b2a4),M(0xb9b2a4)]);
const ter=box(h,10.6,.12,4,0,.06,5.6,[wc,wc,tiles(8,3),wc,wc,wc]);
wl(h,.25,7,-5.1,0);capw(h,.25,7,-5.1,0);box(h,.05,BW-.02,6.5,-4.95,WY,0,brick(3.2,1.7),0);
wl(sideW,.25,7,5.1,0);capw(sideW,.25,7,5.1,0);
const bk=G(h,0,0,-3.4);wl(bk,3.1,.25,-3.55,0);wl(bk,3.1,.25,3.55,0);wl(bk,4,.25,0,0,.75);wl(bk,4,.25,0,0,.6,2.77);capw(bk,10.2,.25,0,0);const plug=box(bk,4,1.76,.24,0,1.9,0,wall);
const fg=G(h,0,0,3.4);wl(fg,1.5,.25,-4.35,0);const frR=G(fg);wl(frR,1.5,.25,4.35,0);wl(fg,7.2,.25,0,0,.4,2.97);capw(fg,8.6,.25,-.8,0);const solid=box(fg,7.2,2.7,.24,0,1.62,0,wall);
const glass=new T.MeshLambertMaterial({color:0x7fc4dc,transparent:true,opacity:.24,depthWrite:false}),ink=M(0x17191d);
const win=G(fg);box(win,7.2,2.7,.04,0,1.62,0,glass,0);for(const x of[-3.55,-1.2,1.2,3.55])box(win,.11,2.7,.16,x,1.62,0,ink);for(const y of[.33,2.92])box(win,7.2,.11,.16,0,y,0,ink);
const bw=G(bk);box(bw,1.95,1.7,.04,-1,1.9,0,glass,0);for(const x of[-1.95,0,1.95])box(bw,.11,1.76,.26,x,1.9,0,ink);for(const y of[1.05,2.75])box(bw,4,.11,.26,0,y,0,ink);
const roofM=M(0xcfc6b6),slab=box(roofG,11.2,.32,7.8,0,3.6,0,roofM);box(roofG,11.24,.05,7.84,0,3.77,0,wt,0);const slabT=box(roofG,11,.04,7.6,0,3.79,0,roofM,0);const tank=box(roofG,1.3,.5,.9,-3,4.05,-2,0xbdb4a4);
const ins=G(h);const inM=M(0xf7fafb);box(ins,11.3,.55,7.9,0,0,0,inM);for(let i=0;i<230;i++){const f=i%3,o=ico(ins,.04,f==1?5.65:-5.5+rnd()*11,f==0?.27:-.22+rnd()*.44,f==2?3.95:-3.8+rnd()*7.6,0xdfe7ec,0,0);o.scale.setScalar(.7+rnd()*.7)}
const eave=G(h);box(eave,9.2,.2,1.05,0,3.17,4.02,0x8a552d);for(let i=0;i<9;i++)box(eave,.12,.1,1,-4.2+i*1.05,3.02,4,0x6f421f);
// ghost amarillo (donde va a ir la pieza)
const ghost=(w,hh,d,x,y,z)=>{const g=G(h,x,y,z);const m=B(0xf2cf4a,{transparent:true,opacity:.22,depthWrite:false});g.add(new T.Mesh(new T.BoxGeometry(w,hh,d),m));const l=new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(w,hh,d)),new T.LineBasicMaterial({color:0xffdf6a}));g.add(l);g.visible=false;return g};
const gW=ghost(7.2,2.75,.4,0,1.62,3.4),gE=ghost(9.2,.3,1.1,0,3.15,4.02),gB=ghost(4,1.8,.45,0,1.9,-3.4),gI=ghost(11.3,.6,7.9,0,4.1,0),gT=ghost(3,5,3,9.4,2.5,.3);
// muebles
const blu=0x31607c,sf=G(h,0,.27,.15);box(sf,3.5,.45,1.1,0,.3,0,blu);box(sf,3.5,.85,.3,0,.65,-.5,blu);for(const x of[-1.75,1.75])box(sf,.3,.7,1.15,x,.42,0,blu);for(const x of[-.85,.85])box(sf,1.5,.16,.9,x,.56,.08,0x3f7594);
box(h,5,.03,3,0,.29,1.6,0xa8432f,0);const ct=G(h,-.1,.27,1.95);box(ct,1.7,.1,.75,0,.46,0,0x9c6230);for(const x of[-.75,.75])for(const z of[-.28,.28])box(ct,.08,.42,.08,x,.21,z,0x6b4020);for(const x of[-.4,.35])cyl(ct,.07,.06,.17,7,x,.6,0,0xf2ede0);
const isl=G(h,-3.45,.27,.9);box(isl,.9,.95,2.5,0,.48,0,0x1d1a17);box(isl,1.05,.08,2.7,0,.98,0,0x3a332b);for(let i=0;i<3;i++){const s=G(h,-2.45,.27,.05+i*.85);cyl(s,.22,.22,.08,8,0,.66,0,0xb8732f);cyl(s,.05,.05,.62,6,0,.33,0,ink);cyl(s,.17,.17,.04,8,0,.03,0,ink)}
const fri=G(h,-4.4,.27,-2.6);box(fri,.85,2,.8,0,1,0,0x7d8388);box(fri,.03,.6,.05,.45,1.4,-.25,0x222222);box(fri,.87,.03,.82,0,1.25,0,0x55595d,0);
const pot=(x,z)=>{const g=G(h,x,.27,z);cyl(g,.28,.2,.45,7,0,.22,0,0xb9633a);const t=G(g,0,.45,0);for(const[a,b,c,r]of[[0,.45,0,.45],[.25,.85,.1,.33],[-.22,.8,-.1,.35]])ico(t,r,a,b,c,lfm[0],1);return t};const pots=[pot(4.4,-2.7),pot(-2.6,-2.8)];
const ac=G(h,-4.75,2.75,-.2);box(ac,.36,.5,1.7,0,0,0,0xf3f3f0);box(ac,.03,.07,1.45,.19,-.15,0,0x8d9499,0);box(ac,.03,.07,.07,.19,.1,.65,B(0x3a3a3a),0);
// heladerita
const hel=G(h,2.6,.12,5.6);box(hel,1.25,.75,.8,0,.38,0,0xf8fbfc);box(hel,1.1,.02,.65,0,.76,0,0x9fd4e6,0);for(let i=0;i<60;i++){const o=ico(hel,.02,-.6+rnd()*1.2,.06+rnd()*.65,.41,0xdfe7ec,0,0)}const tap=box(hel,1.35,.16,.9,0,.12,.95,0xf8fbfc);tap.rotation.x=-.5;for(let i=0;i<4;i++)cyl(hel,.09,.09,.3,8,-.38+i*.25,.86,(i%2)*.18-.08,[0xd23c33,0x2f8f4e][i%2]);
// ---- gente
const mkP=(shirt,hair,opt={})=>{const g=G(h),skin=M(0xd99a6c),sh=M(shirt),pn=M(opt.p||0x22324a),b=G(g,0,.78,0);cyl(b,.27,.23,.72,6,0,.36,0,sh);const hd=G(b,0,.95,0);const f=ico(hd,.235,0,.02,0,skin,2);f.scale.y=1.12;const hr=add(hd,new T.SphereGeometry(.265,9,6,0,6.3,0,1.45),M(hair),0,.06,-.03);if(opt.l){const q=box(hd,.42,.42,.16,0,-.08,-.17,hair)}for(const s of[-.085,.085])box(hd,.04,.06,.03,s,.03,.225,0x15110f,0);const mo=box(hd,.11,.03,.02,0,-.1,.225,0x7a2a22,0);
 const arm=s=>{const a=G(b,s*.32,.66,0);cyl(a,.085,.075,.36,6,0,-.17,0,sh);const e=G(a,0,-.35,0);cyl(e,.07,.06,.32,6,0,-.14,0,skin);ico(e,.085,0,-.33,0,skin,1);return[a,e]},leg=s=>{const a=G(g,s*.13,.78,0);cyl(a,.12,.1,.4,6,0,-.2,0,pn);const k=G(a,0,-.39,0);cyl(k,.1,.085,.36,6,0,-.17,0,pn);box(k,.17,.11,.3,0,-.34,.05,opt.z||0x2a1a12);return[a,k]};
 const dr=[...Array(5)].map(()=>{const d=new T.Mesh(new T.IcosahedronGeometry(.07,1),B(0x79d2ff));b.add(d);return d});const bl=G(b);cyl(bl,.2,.24,.17,8,0,.74,0,0xc23a2e);box(bl,.13,.4,.07,.1,.52,.24,0xc23a2e);cyl(bl,.24,.275,.2,9,0,1.13,-.02,0xc23a2e);ico(bl,.075,0,1.27,-.02,0xf4efe2,1);bl.visible=false;const cup=cyl(g,.06,.05,.17,7,0,0,0,0xf4efe2);cup.visible=false;
 return{g,b,hd,skin,mo,A:[arm(-1),arm(1)],K:[leg(-1),leg(1)],dr,bl,s:opt.s||1}};
const PP=[mkP(0x1f6b7a,0x4a2c1a),mkP(0x9b2f6e,0x6b2f1a,{l:1}),mkP(0xc65d1e,0x33201a),mkP(0x3a51a8,0x1f1510),mkP(0xd2a21f,0x5a3820,{s:.8})];
// pose: tipo, x, z, giro [, x2, z2] ; fuera = y0
const pose=(p,i,t,d,s)=>{p.g.visible=!!d;if(!d)return;let[k,x,z,r=0,x2,z2]=d;const walk=k=='walk',q=walk?P(t,s[0],s[1]-.15):0;if(walk){const dx=x2-x,dz=z2-z;r=Math.atan2(dx,dz);x+=dx*q;z+=dz*q}const out=z>3.55||z<-3.6||Math.abs(x)>5.4;p.g.position.set(x,out?(z>3.5&&z<7.6&&Math.abs(x)<5.3?.12:0):.27,z);p.g.rotation.set(0,r,0);p.g.scale.setScalar(p.s);
 const f=Math.sin(t*9+i*1.7),w=Math.sin(t*10+i),set=(a,rx,rz=0,e=-.25)=>{a[0].rotation.set(rx,0,rz);a[1].rotation.x=e},sit=/sit/.test(k);p.b.position.y=sit?.62:.78+(walk?.03*Math.abs(w):0);p.b.rotation.set(sit?-.08:0,0,0);p.K.forEach(([a,kn],j)=>{const sg=j?1:-1;a.position.y=sit?.62:.78;a.rotation.x=sit?-1.5:walk&&q<1?.6*w*sg:0;kn.rotation.x=sit?1.5:walk&&q<1?Math.max(0,-.7*w*sg):0});
 const hot=/hot/.test(k),joy=/joy/.test(k),cold=/cold/.test(k);if(hot){set(p.A[1],-1.5,.25,-1.7+.35*f);set(p.A[0],-.3,-.15,-.5);p.hd.rotation.set(.25,.12*f,.08)}else if(joy){set(p.A[0],-2.7+.18*f,-.25,-.15);set(p.A[1],-2.7-.18*f,.25,-.15);p.hd.rotation.set(-.12,.1*f,0);p.g.position.y+=sit?0:.16*Math.abs(Math.sin(t*7+i))}else if(cold){set(p.A[0],-.7,.4,-1.4);set(p.A[1],-.7,-.4,-1.4);p.hd.rotation.set(.1,.03*Math.sin(t*40),0)}else if(walk&&q<1){set(p.A[0],.6*w,0,-.4);set(p.A[1],-.6*w,0,-.4);p.hd.rotation.set(0,0,0)}else if(/point/.test(k)){set(p.A[1],-1.7+.06*f,.1,0);set(p.A[0],-.1,-.1);p.hd.rotation.set(-.1,0,0)}else{set(p.A[0],sit?-.85:-.12,-.08,sit?-.5:-.25);set(p.A[1],sit?-1+.05*f:-.12,.08,sit?-.9:-.25);p.hd.rotation.set(0,.25*Math.sin(t*1.3+i*2),0)}
 p.skin.color.copy(hot?C(0xff6644):C(0xd99a6c));p.mo.scale.set(joy?1.5:1,joy?3.2:hot?2.4:1,1);p.bl.visible=cold;p.dr.forEach((o,j)=>{const u=(t*1.25+j*.2)%1;o.visible=hot;o.position.set((j%2?1:-1)*(.22+u*.32),1.15+u*.4-u*u*1.2,.12);o.scale.setScalar(1.1-u*.5)})};
// perro
const dog=G(h),dm=M(0xa9682f);box(dog,.3,.28,.68,0,.42,0,dm);const dh=G(dog,0,.62,.4);box(dh,.28,.27,.28,0,.05,.04,dm);box(dh,.15,.13,.18,0,0,.24,0xd9a064);box(dh,.07,.06,.05,0,.05,.34,0x111111);for(const s of[-1,1]){box(dh,.08,.17,.05,s*.12,.24,-.02,0x6e3f1b);box(dh,.04,.05,.02,s*.08,.09,.185,0x111111,0)}const tail=G(dog,0,.52,-.34);box(tail,.07,.36,.07,0,.16,0,dm);const dl=[];for(const x of[-.1,.1])for(const z of[-.25,.25]){const l=G(dog,x,.3,z);box(l,.09,.32,.09,0,-.14,0,dm);dl.push(l)}
// arbol del oeste
const wtr=G(S,9.4,0,.3),bark=M(0x5b3c22);cyl(wtr,.17,.27,2.5,7,0,1.25,0,bark);for(const[x,y,z,l,rx,rz,w]of[[0,2.2,0,1.9,0,.65,.1],[0,2.2,0,1.9,0,-.65,.1],[0,2.3,0,1.9,.65,0,.1],[0,2.3,0,1.9,-.65,0,.1],[0,2.3,0,2.2,.08,.1,.1],[-.75,3.3,0,1,.5,.95,.06],[.75,3.3,0,1,-.5,-.95,.06],[0,3.4,.75,1,1,.4,.06],[0,3.4,-.75,1,-1,-.4,.06]]){const g=G(wtr,x,y,z);g.rotation.set(rx,0,rz);cyl(g,w*.6,w,l,6,0,l/2,0,bark)}
const lvM=M(0x4f8a30),lvs=[];for(let i=0;i<16;i++){const a=i*2.4,r=i<3?.35:1.35;lvs.push(ico(wtr,.72+rnd()*.3,Math.cos(a)*r,3.3+rnd()*1.6,Math.sin(a)*r,lvM,1))}const fall=[...Array(80)].map((_,i)=>{const o=add(wtr,new T.PlaneGeometry(.22,.16),M([0xd98a2b,0xb8481f,0xe0b23c][i%3],{side:T.DoubleSide}),0,0,0);o.userData=[-2+rnd()*4,3+rnd()*2.2,-2+rnd()*4,rnd()*.6,rnd()*6];return o});
// sol, rayos, flechas, particulas
const ball=new T.Mesh(new T.SphereGeometry(1,28,18),B(0xf5c530)),halo=new T.Mesh(new T.SphereGeometry(1.75,28,18),B(0xf0a531,{transparent:true,opacity:.35,depthWrite:false}));S.add(ball,halo);
const seg=(m,p,q)=>{const d=q.clone().sub(p),l=d.length();m.visible=l>.05;if(l<.05)return;m.position.copy(p).addScaledVector(d,.5);m.scale.set(l,1,1);m.quaternion.setFromUnitVectors(V(1,0,0),d.normalize())};
const NR=8,rays=[...Array(NR)].map(()=>{const m=new T.Mesh(new T.BoxGeometry(1,.17,.17),B(0xf4c42c,{transparent:true,opacity:.85}));S.add(m);return m}),bnc=[...Array(NR)].map(()=>{const m=new T.Mesh(new T.BoxGeometry(1,.11,.11),B(0xf8dc74,{transparent:true,opacity:.85}));S.add(m);return m});
const arrow=c=>{const g=G(S),m=B(c,{transparent:true});for(const[r,x,z,l]of[[0,0,0,1.3],[.75,.36,.2,.62],[-.75,.36,-.2,.62]]){const o=new T.Mesh(new T.BoxGeometry(l,.05,.13),m);o.position.set(x,0,z);o.rotation.y=r;g.add(o)}g.m=m;return g};
const air=[...Array(30)].map(()=>arrow(0xffffff)),heat=[...Array(15)].map(()=>arrow(0xff4a26));
const motes=[...Array(40)].map(()=>{const o=ico(h,.055,0,0,0,B(0xffffff,{transparent:true,opacity:.7}),1,0);o.userData=[-4+rnd()*8,.9+rnd()*2.3,-3+rnd()*6,rnd()*6];return o});
const dust=[...Array(26)].map((_,i)=>{const o=ico(S,.3,0,0,0,M(0xe9e4da,{transparent:true,opacity:.45}),1,0);o.userData=i/26*6.283;return o});
const lts=[...Array(17)].map((_,i)=>{const u=i/16,o=add(h,new T.SphereGeometry(.11,10,8),B(0xffe09a),-4.5+u*9,2.92-.2*Math.sin(u*Math.PI*4)**2,4.6,0);return o});
const conf=[...Array(170)].map((_,i)=>{const o=add(S,new T.PlaneGeometry(.22,.14),B([0xe8503f,0xf2c93a,0x3f8fe0,0x4fb866,0xffffff][i%5],{side:T.DoubleSide}),0,0,0,0);o.userData=[-8+rnd()*16,4+rnd()*9,2+rnd()*8,rnd()*6,.8+rnd()];return o});
const papers=[...Array(9)].map(()=>{const o=add(h,new T.PlaneGeometry(.3,.4),M(0xffffff,{side:T.DoubleSide}),0,0,0);o.userData=[-3+rnd()*6,1+rnd()*1.4,rnd()];return o});
// brujula
const comp=G(S,0,.05,0);const ring=add(comp,new T.RingGeometry(7.2,7.4,80),B(0xffffff,{transparent:true,opacity:.9}),0,0,0,0);ring.rotation.x=-Math.PI/2;let letters=[];const let3=(s,x,z,c)=>{const k=document.createElement('canvas');k.width=k.height=256;const q=k.getContext('2d');q.font='800 170px AR';q.textAlign='center';q.textBaseline='middle';q.fillStyle=c;q.fillText(s,128,138);const m=new T.CanvasTexture(k);m.colorSpace=T.SRGBColorSpace;const g=G(comp,x,.05,z),o=add(g,new T.PlaneGeometry(3,3),B(0xffffff,{map:m,transparent:true}),0,0,0,0);o.rotation.x=-Math.PI/2;return g};
// luz: cielo claro, cielo borde, hemi, colHemi, sol, colSol, pasto
const MO={dia:['#6d93b0','#26364a',.95,0xdfe8f2,3.3,0xfff1d8,0x7fa548],tar:['#d8642c','#6d2513',.95,0xffd2ac,3.3,0xffa653,0x8f9a3a],inv:['#93a7b5','#44535f',1.0,0xe6eefc,2.7,0xfff0da,0x97a070],noc:['#2c2a5c','#0b0b1e',.95,0xa09ef0,.7,0x8fa2ff,0x4f7244],fie:['#6a3a86','#1d1236',.62,0xb59af0,.9,0xc79cff,0x587c46]};
const TS=[23.7,78.8,32];
// planos: [desde,hasta,cam0,cam1,mira0,mira1,op]; pe = gente
const pair=k=>[[k,-.8,.35],[k,.8,.35]],SH=[
[0,1.4,[15,17,25],[12.5,13.5,21],[0,1,1],[0,1,2],{m:'dia',a:52,pe:[['walk',4,17,0,1.4,8],['walk',5.2,17.8,0,2.8,8.6]],dg:[6,16,3.6,8.5]}],
[1.4,2.6,[-9.5,6.4,15],[-7.4,5,12.6],[0,1.4,1.6],[0,1.4,1.4],{m:'dia',a:52,pe:[['walk',1.2,8,0,.6,2.6],['walk',2.8,8.6,0,2,3.4]],dg:[3.5,8.8,3,5]}],
[2.6,3.95,[2.6,3.6,-6.6],[1.7,3.1,-5.6],[-.2,2.2,6],[-.2,2.3,6],{m:'tar',a:14,nr:1,big:1,nb:1,z:1,f:58,pe:pair('sit joy'),dg:[2.7,1.9]}],
[3.95,5.45,[14.4,5.4,-6.2],[13.2,4.9,-5.4],[0,2.3,4.5],[0,2.3,4.4],{m:'dia',m2:'tar',mk:[3.95,4.9],a:44,a2:TS[0],ak:[3.95,5.1],sd:1,pe:pair('sit'),dg:[2.7,1.9]}],
[5.45,6.95,[11.5,4,-3.6],[9.6,3.4,-2.4],[0,1.5,2.4],[0,1.5,1.9],{m:'tar',a:TS[0],sd:1,r:[5.4,.05],pe:pair('sit hot'),dg:[2.7,1.9]}],
[6.95,8.74,[1.9,2.5,5.2],[1.1,2.1,4.3],[.1,1.5,.3],[.1,1.5,.3],{m:'tar',a:15,nr:1,f:50,nw:1,pe:pair('sit hot'),dg:[2.7,1.9]}],
[9.1,11.02,[-12,10,17],[-9,7.2,14],[0,1.8,2],[0,2,2.6],{m:'dia',a:50,pe:[['point',-3.6,8.4,2.7],['stand',-2.2,8.8,2.9]],dg:[-1.4,8]}],
[11.02,12.7,[13.6,4.6,-6],[12.6,4.2,-5.2],[0,2.2,4.6],[0,2.2,4.5],{m:'tar',a:TS[0],sd:1,r:[11,.05],pe:pair('sit'),dg:[2.7,1.9]}],
[12.7,14.24,[10.4,2.5,8.4],[8.6,2.1,7.2],[0,1.5,1.6],[0,1.5,1.3],{m:'tar',a:TS[0],sd:1,r:[11,.02],pe:pair('sit hot'),dg:[2.7,1.9]}],
[14.6,16.75,[0,37,26],[0,35,24],[0,0,-2.4],[0,0,-2.4],{m:'dia',a:58,turn:1,comp:1}],
[16.75,18.2,[10.5,7,16],[8,5.4,13.6],[0,1.6,1.4],[0,1.6,1.4],{m:'dia',a:56,pe:[['joy',-1.4,6.2,.2],['joy',.6,6.4,-.2]],dg:[2.4,6.4]}],
[18.2,20,[16.5,6,-6.4],[16,5.8,-5.8],[0,4,4.2],[0,5,3.6],{m:'dia',a:30,a2:TS[1],ak:[18.2,19.7],sd:1,pe:pair('sit'),dg:[2.7,1.9]}],
[20,21.65,[15,5.2,7.4],[13,4.7,6.6],[0,3.3,2.6],[0,3.3,2.6],{m:'dia',a:TS[1],sd:1,r:[20,.05],pe:pair('sit'),dg:[2.7,1.9]}],
[21.65,22.98,[-6.4,5.2,10.8],[-4.8,4.3,9.4],[.2,1.3,1.4],[.2,1.3,1.2],{m:'dia',a:TS[1],nr:1,sr:1,pe:pair('sit joy'),dg:[2.7,1.9]}],
[22.98,25.2,[15.5,5.8,-6.6],[14,5.2,-5.8],[0,4,4],[0,3.2,4.4],{m:'dia',m2:'inv',mk:[23,24],a:TS[1],a2:TS[2],ak:[23,24.4],sd:1,r:[24.4,.05],pe:pair('sit cold'),dg:[2.7,1.9]}],
[25.2,27.6,[6.6,10.8,8.6],[5.4,9.2,7.2],[0,1,.9],[0,1,.7],{m:'inv',a:TS[2],nr:1,r:[25.2,.04],pe:[['sit joy',-.8,.35],['sit joy',.8,.35]],dg:[1.9,2.3]}],
[27.6,29.62,[-5.4,11.4,7.6],[-4.4,10,6.4],[0,1,.3],[0,1,.2],{m:'dia',a:66,nr:1,stale:1,pe:[['sit hot',-.8,.35],['sit hot',.8,.35],['sit hot',-2.45,.9,-1.57],['stand hot',3,1.2,-1],['stand hot',2.6,-1.6,-.6]],dg:[1.2,2.9]}],
[29.98,31.95,[8.4,7.6,-14],[6.6,6,-11.6],[0,1.6,-2.6],[0,1.7,-2.8],{m:'dia',a:58,nr:1,sz:-1,pe:[['sit',-.8,.35],['sit',.8,.35],['point',2.6,-6.6,-.6],0,['walk',5,-9,0,3.6,-7.2]]}],
[31.95,32.95,[-7.4,6.8,-12.4],[-5.8,5.4,-10.6],[0,1.7,-1.5],[0,1.7,-1.5],{m:'dia',a:58,nr:1,sz:-1,pe:[['sit',-.8,.35],['sit',.8,.35],['joy',2.6,-6.6,-.6],0,['joy',3.6,-7.2,-.7]]}],
[32.95,35.55,[7,23,17],[5.5,20,14.5],[0,0,.4],[0,0,.2],{m:'dia',a:62,nr:1,air:1,pe:[['sit',-.8,.35],['sit',.8,.35],['sit',-2.45,.9,-1.57],['stand',3,1.2,-1],['stand',2.6,-1.6,-.6]],dg:[1.2,2.9]}],
[35.55,37.98,[6.6,10,6.6],[5.4,8.4,5.2],[-.2,1.2,-.5],[-.2,1.2,-.7],{m:'dia',a:62,nr:1,air:1,pap:1,pe:[['sit joy',-.8,.35],['sit joy',.8,.35],['sit',-2.45,.9,-1.57],['joy',3,1.2,-1],['joy',2.6,-1.6,-.6]],dg:[1.2,2.9]}],
[37.98,40.2,[-13.5,13,16],[-10.6,10.4,13],[0,2.6,0],[0,2.9,0],{m:'dia',a:66,hr:1,pe:[['walk',4,8.6,0,6.6,5],['walk',5.2,9.4,0,7.6,6]],dg:[3,8,6,4]}],
[40.2,42.4,[11.5,4.6,8.6],[9.4,3.8,7.4],[0,2,.8],[0,2,.8],{m:'noc',a:55,sd:1,hq:1,lamp:26,pe:[['sit hot',-.8,.35],['sit hot',.8,.35],['sit hot',-2.45,.9,-1.57]],dg:[2.7,1.9]}],
[42.78,44.75,[14,14.5,18],[11,11.2,14.6],[0,2.6,0],[0,2.9,0],{m:'dia',a:56,pe:[['point',4.4,9.2,-2.7],['stand',5.7,8.8,-2.6]],dg:[3.2,9.4]}],
[44.75,45.5,[13.4,7,9],[12.6,6.6,8.4],[0,3.8,1],[0,3.8,1],{m:'dia',a:TS[1],r:[44.6,.02],bn:1,sd:1,pe:pair('sit')}],
[45.5,46.8,[5.8,3,10],[5,2.6,9],[2.2,.95,5.4],[2.3,.95,5.4],{m:'dia',a:56,pe:[['joy',1.1,5.3,.5],['stand',3.9,4.9,-.6]],dg:[4.3,6.3]}],
[46.8,48.5,[16,14,17],[14,11.5,15.4],[4.5,1.4,.4],[5.4,1.8,.4],{m:'dia',m2:'tar',mk:[47,48],a:24,west:1,pe:[['point',6.6,6.4,2.4],['walk',2,9,0,5.2,7]],dg:[7.6,7]}],
[48.5,49.55,[12.4,4.2,12.6],[11.6,3.7,11.4],[6.8,2.4,.2],[6.9,2.4,.2],{m:'tar',a:24,west:1,pe:[['joy',6.6,3.6,.8],['joy',7.8,3.3,.4]],dg:[8.8,3.6]}],
[49.55,50.85,[14.5,6.4,11.5],[13.2,5.6,10.4],[6.4,1.9,.2],[6.4,1.9,.2],{m:'tar',a:24,west:1,pe:[['stand',6.6,1,1.2],['stand',6.7,-.4,1.4]],dg:[7.6,1.6]}],
[50.85,52.95,[14.5,6,10.4],[12.8,5,9.4],[6.6,2,.2],[6.6,2,.2],{m:'inv',a:22,west:1,pe:[['stand cold',6.6,1,1.2],['stand cold',6.7,-.4,1.4]],dg:[7.6,1.6]}],
[52.95,55.1,[-8.4,5.6,14],[-6.2,4.2,11.6],[0,1.5,3.4],[0,1.5,3.8],{m:'fie',a:50,lamp:30,conf:1,pe:[['joy',-1.6,6,-.3],['joy',0,6.3,0],['joy',1.6,6,.3],['joy',-3.1,5.6,-.5],['joy',3,6.4,.4]],dg:[.8,7.4]}],
[55.1,56.1,[12.5,9.5,16.5],[11.6,8.8,15.4],[.6,1.4,1],[.6,1.4,1],{m:'dia',a:TS[1],pe:[['stand',-1.4,6,.3],['stand',.4,6.2,-.3]],dg:[2,6.6]}],
[56.1,57.65,[11.6,8.8,15.4],[10.2,7.8,13.6],[.6,1.4,1],[.6,1.4,1],{m:'inv',a:TS[2],bare:1,pe:[['stand cold',-1.4,6,.3],['stand cold',.4,6.2,-.3]],dg:[2,6.6]}],
[57.65,59.5,[3.4,4,4],[1.4,3.6,2.4],[-4.75,2,-.6],[-4.75,2.3,-.4],{m:'dia',a:60,nr:1,lamp:8,f:46,pe:[0,0,['point',-2.5,-1.7,-.9]]}],
[59.5,64,[-7.5,5.4,14],[9,24,30],[0,1.4,2.4],[0,0,3],{m:'fie',a:50,lamp:30,comp:2,pe:[['joy',-1.6,6,-.3],['joy',0,6.3,0],['joy',1.6,6,.3],['joy',-3.1,5.6,-.5],['joy',3,6.4,.4]],dg:[.8,7.4]}]];
// rebobinados: [desde,hasta,vuelve desde,hasta]
const RW=[[8.74,9.1,8.7,5.6],[14.24,14.6,14.2,11.2],[29.62,29.98,29.6,27.7],[42.4,42.78,42.35,38.4]];
const sP=V(0,0,0),TG=[[4.35,5.42,'ENERO · 18 HS',0,()=>sP,-95],[7.45,8.72,'HORNO',1,[0,2.5,.3]],[10.55,11,'ALERO',2,[0,3.9,4.4]],[13.25,14.22,'PASA POR ABAJO',1,[0,3.7,4.6]],[17.45,18.15,'NORTE',2,[0,4.6,2]],[18.7,19.95,'VERANO · MEDIODÍA',0,()=>sP,105],[20.7,21.6,'PEGA EN EL ALERO',2,[0,4.6,4]],[22.2,22.95,'SOMBRA',2,[0,2.7,.8]],[23.5,25.15,'INVIERNO · MEDIODÍA',3,()=>sP,-95],[26.5,27.55,'CALOR GRATIS',2,[0,2.6,.3]],[28.5,29.6,'AIRE QUIETO',1,[-.4,3,.2]],[33.9,35.5,'ENTRA Y SALE',2,[0,3.4,-3]],[36.3,37.95,'VENTILACIÓN CRUZADA',2,[-.4,3.3,-1.6]],[39.2,40.15,'TODO EL DÍA AL SOL',1,[0,4.9,0]],[41.1,42.38,'TE LARGA EL CALOR',1,[0,4.4,.8]],[44.25,44.73,'AISLACIÓN',2,[0,5.2,0]],[44.95,45.48,'REBOTA',2,[0,5.6,0]],[48.6,49.5,'OESTE',0,[9.4,6,.3]],[49.7,50.8,'VERANO: SOMBRA',2,[8.4,5.6,.3]],[51.1,52.9,'INVIERNO: PASA EL SOL',3,[8.4,5.4,.3]],[55.2,56.08,'FRESCA',2,[0,4.8,1]],[56.2,57.62,'CALENTITA',3,[0,4.8,1]],[58.45,59.45,'APAGADO',2,[-4.75,3.35,-.2]]],COL=['#20242a','#c0332c','#4da866','#3c7fb8'];
const KEY=new Set('ventanal living oeste atardecer enero tarde sol horno alero bajo abajo casa norte verano mediodía arriba tapa invierno calienta gratis aire mueve ventana enfrente ventilación cruzada techo noche calor aislación heladerita telgopor árbol hojas sombra felicitaciones fresca calentita prendiste'.split(' '));
const TK=[3.95,11.02,27.6,37.98,46.9];window.DUR=63.6;$('tk').innerHTML=TK.map(t=>`<i style="left:${t/DUR*100}%"></i>`).join('');
const solids=(ev,ins)=>[[-3.9,3.9,3.4,ins?4.36:3.8],[3.3,3.5,2.97,3.4],[3.5,3.5+1.05*ev,3.07,3.27],[-12,12,-1,.12],[-3.6,3.6,0,.3],[-.4,.7,.4,1.75],[-3.55,-3.3,.2,3.4]],cast=(z,y,dz,dy,ob)=>{for(let k=0;k<900;k++){z+=dz*.03;y+=dy*.03;for(const o of ob)if(z>o[0]&&z<o[1]&&y>o[2]&&y<o[3])return[z,y]}return[z,y]};
const scene=t=>{
 if(!letters.length)letters=[let3('N',-8.9,0,'#f2cf4a'),let3('S',8.9,0,'#fff'),let3('E',0,-8.9,'#fff'),let3('O',0,8.9,'#fff')];
 const s=SH.find(x=>t<x[1])||SH[SH.length-1],o=s[6],kk=P(t,s[0],s[1]),k=1-(1-kk)**2;
 cam.fov=o.f||40;cam.updateProjectionMatrix();{const Z=o.z||(o.f?1:1.2);cam.position.set(...s[2].map((v,i)=>{const c=L(s[4][i],s[5][i],k);return c+(L(v,s[3][i],k)-c)*Z}))};cam.lookAt(...s[4].map((v,i)=>L(v,s[5][i],k)));cam.updateMatrixWorld();
 const a=MO[o.m],b=MO[o.m2||o.m],mk=o.m2?E(P(t,...o.mk)):0,mc=i=>C(a[i]).lerp(C(b[i]),mk),mn=i=>L(a[i],b[i],mk),hx=c=>'#'+c.getHexString();
 const hz=V(0,0,0);cam.getWorldDirection(hz);hz.y=0;hz.normalize().multiplyScalar(180).add(cam.position);hz.y=0;hz.project(cam);const hy=cl((1-hz.y)/2*100,5,80);
 $('g').style.background=`radial-gradient(ellipse 95% 60% at 50% ${hy}%,${hx(mc(0))},${hx(mc(1))})`;hemi.intensity=mn(2);hemi.color.copy(mc(3));sun.intensity=mn(4);sun.color.copy(mc(5));grass.color.copy(mc(6));lamp.intensity=o.lamp||0;
 const alt=L(o.a,o.a2??o.a,o.ak?E(P(t,...o.ak)):0)*Math.PI/180,ca=Math.cos(alt),sa=Math.sin(alt),hid=!!o.sd;
 if(o.west)sun.position.set(ca*50,sa*50,6);else sun.position.set(o.sd||o.r?0:-9,sa*50,ca*50*(o.sz||1));sun.target.position.set(0,0,o.west?0:2);
 // el lote: lo que tapa la camara se esconde
 back0.visible=o.sz!=-1;fz[0].visible=o.sz!=-1&&!(s[2][2]<-7);side0.children.forEach(c=>c.visible=!(cam.position.x>9&&c.position.x>13&&cam.position.y<12&&Math.abs(c.position.z-cam.position.z)<14));
 // obra
 bk.visible=!o.nb;const nr=!!o.nr;roofG.visible=!nr;sideW.visible=frR.visible=!hid;solid.visible=t<.42;gW.visible=t>.1&&t<.9;win.visible=t>.4&&!o.nw;win.position.y=drop(t,.4)*9;win.position.z=Math.min(1.1,drop(t,.4)*4);
 eave.visible=t>10.2;eave.position.y=drop(t,10.2)*9;gE.visible=t>9.75&&t<10.7;const ev=t>10.6?1:0;
 let ry=0,ly=0;if(o.turn){ry=-Math.PI/2*E(P(t,15.35,16.15));ly=t<16.15?2.6*E(P(t,15,15.35)):2.6*drop(t,16.15,.5)}h.rotation.y=ry;h.position.y=ly;
 comp.visible=!!o.comp;comp.rotation.y=o.comp==2?Math.PI/2:0;letters.forEach(l=>l.rotation.y=-comp.rotation.y);comp.scale.setScalar(Math.max(.01,o.comp==2?back(P(t,60.6,61.2)):back(P(t,14.65,15.05))));
 const bo=t>31.2;plug.visible=!bo;bw.visible=bo;bw.position.y=drop(t,31.2)*8;bw.position.z=-Math.min(1.1,drop(t,31.2)*4);gB.visible=t>30.6&&t<31.7;
 ins.visible=t>43.6&&!nr;ins.position.y=4.05+drop(t,43.6)*9;gI.visible=t>43&&t<44.1;tank.visible=t<42.7;const hr=o.hr?E(P(t,38.3,39.9)):o.hq?1:t>42.7&&t<44.75?1:0;roofM.color.copy(mix(0xcfc6b6,0xe2432a,hr*.9));slabT.material=roofM;
 gT.visible=t>47.2&&t<48.1;const inW=o.west||(t>52.95&&t<57.65)||t>59.5;wtr.visible=t>47.65&&inW;wtr.position.y=drop(t,47.65)*10;const wn=t>50.85&&t<52.95,lf=wn?1-E(P(t,50.95,51.5)):o.bare?0:1;lvs.forEach((l,i)=>{l.visible=lf>.02;l.scale.setScalar(Math.max(.01,lf*(1+.03*Math.sin(t*3+i))))});lvM.color.set(wn?0xd98a2b:0x4f8a30);
 fall.forEach(f=>{const[x,y,z,d,p]=f.userData,q=(t-51-d)*2.2,yy=Math.max(.05,y-Math.max(0,q)*1.7);f.visible=t>50.95&&wn;f.position.set(x+Math.sin(p+t*3)*(yy>.06?.3:0),yy,z);f.rotation.set(yy>.06?t*4+p:-1.57,p,0)});
 hel.visible=t>42.7;
 // polvo al caer
 let D=null;for(const q of[[.63,0,3.6,4.4,.2],[16.33,0,0,6.2,.1],[43.83,0,0,6.3,4],[47.88,9.4,.3,1.3,.1]])if(t>=q[0]&&t<q[0]+.7)D=q;dust.forEach((d,i)=>{d.visible=!!D;if(!D)return;const u=P(t,D[0],D[0]+.7),r=D[3]*(1+.35*Math.sqrt(u));d.position.set(D[1]+Math.cos(d.userData)*r,D[4]+.25+u*.5,D[2]+Math.sin(d.userData)*r*(D[3]>4?.75:1));d.scale.set((1-u)*1.25+.01,(1-u)*.8+.01,(1-u)*1.25+.01)});
 // sol + rayos
 const dist=L(6.2,8.6,cl(alt/1.4));if(o.big){sP.set(-14,L(13,8,k),90)}else sP.set(-1,1.6+sa*dist,3.4+ca*dist);const sb=o.big||o.sd||o.sb;ball.visible=halo.visible=!!sb&&o.m!='noc';const bs=o.big?13:1.2;ball.position.copy(sP);halo.position.copy(sP);ball.scale.setScalar(bs);halo.scale.setScalar(bs*(1+.04*Math.sin(t*5)));
 const ob=solids(ev,t>44.2);rays.forEach((m,i)=>{m.visible=bnc[i].visible=false;if(!o.r)return;const hi=alt>1,off=(i-(NR-1)/2)*(hi?.72:.27)-(hi?1.7:.35),X=-3+((i*3)%8)*.85;let z0=3.4+ca*dist+sa*off,y0=1.6+sa*dist-ca*off;const q=E(P(t,o.r[0]+i*o.r[1],o.r[0]+.4+i*o.r[1]));if(q<=0)return;const hh=cast(z0,y0,-ca,-sa,ob);const st=V(L(X,-1,.75),y0,z0);if(!o.sd){st.set(X,y0,z0)}seg(m,st,V(L(st.x,X,q),L(y0,hh[1],q),L(z0,hh[0],q)));m.material.opacity=.8+.12*Math.sin(t*8+i);if(o.bn&&hh[1]>3.9){const l=2.2*P(t,44.85+i*.03,45.2+i*.03);if(l>0)seg(bnc[i],V(X,hh[1],hh[0]),V(X,hh[1]+l,hh[0]-.6*l))}});
 air.forEach((g,i)=>{g.visible=!!o.air;if(!o.air)return;const ln=i%6,q=(t*.36+i*.137)%1,z=L(13,-13,q),x=-2.7+ln*1.05,sq=Math.exp(-((z/6)**2));g.position.set(L(x*2.2,x*.72,sq),Math.max(1.6,2.3-.2*(ln%2))+.1*Math.sin(z+i),z);g.rotation.y=Math.PI/2;g.scale.setScalar(o.pap?.62:.95);g.m.opacity=.95*Math.min(1,q*7,(1-q)*7)});
 heat.forEach((g,i)=>{g.visible=!!o.hq;if(!o.hq)return;const q=(t*.6+i*.31)%1;g.position.set(-3.6+(i%5)*1.75,L(3.2,1.7,q),-1.8+Math.floor(i/5)*1.9);g.rotation.set(0,-.7,-Math.PI/2,'YXZ');g.scale.setScalar(.8);g.m.opacity=Math.min(1,q*6,(1-q)*5)});
 motes.forEach(m=>{const[x,y,z,p]=m.userData;m.visible=!!o.stale;m.position.set(x+.06*Math.sin(t+p),y+.06*Math.sin(t*.8+p),z)});papers.forEach((p,i)=>{p.visible=!!o.pap;const[x,y,q0]=p.userData,q=(t*.42+q0)%1;p.position.set(x+.4*Math.sin(t*3+i),y+.5*Math.sin(q*6+i),L(4,-6,q));p.rotation.set(t*5+i,t*3,i)});
 lts.forEach((l,i)=>{l.visible=o.m=='fie';l.scale.setScalar(.95+.2*Math.sin(t*5+i))});conf.forEach(c=>{c.visible=!!o.conf||t>59.5&&t<61.5;const[x,y,z,p,v]=c.userData;c.position.set(x+Math.sin(t*2+p)*.4,Math.max(.03,y-((t-52.95)*2.6*v)%12),z);c.rotation.set(t*4*v+p,p,t*3)});
 PP.forEach((p,i)=>pose(p,i,t,o.pe&&o.pe[i],s));
 dog.visible=!!o.dg;if(o.dg){let[x,z,x2,z2]=o.dg,mv=x2!==undefined,q=mv?P(t,s[0],s[1]):0,r=mv?Math.atan2(x2-x,z2-z):-.5+.2*Math.sin(t);if(mv){x+=(x2-x)*q;z+=(z2-z)*q}const out=z>3.55||Math.abs(x)>5.4;dog.position.set(x,(out?(z<7.6&&Math.abs(x)<5.3?.12:0):.27)+(mv?.08*Math.abs(Math.sin(t*12)):0),z);dog.rotation.y=r;dl.forEach((l,i)=>l.rotation.x=mv?.7*Math.sin(t*14+(i%3?0:3.1)):0);tail.rotation.set(-.6,0,.7*Math.sin(t*15));dh.rotation.set(.06*Math.sin(t*6),.3*Math.sin(t*1.5),0)}
 pots.forEach((p,i)=>p.rotation.x=o.air?-.18+.14*Math.sin(t*7+i):.02*Math.sin(t+i));
 R.render(S,cam)};
window.seek=t=>{
 const rw=RW.find(r=>t>=r[0]&&t<r[1]),tt=rw?L(rw[2],rw[3],P(t,rw[0],rw[1])):t;scene(tt);
 // rebobinado VHS / latigazo
 $('vhs').style.display=rw?'block':'none';let f='none',tr='none';if(rw){f='grayscale(.72) contrast(1.12) brightness(1.08)';tr=`translateX(${6*Math.sin(t*90)}px) scale(1.03)`;$('sc').style.backgroundPosition=`0 ${(t*2600)%1280}px`;$('l1').style.top=(t*2100)%1280+'px';$('l2').style.top=(1280-(t*1500)%1280)+'px'}
 else for(const c of[2.6,6.95,11.02,16.75,21.65,25.2,33,37.98,45.5,49.55,53,57.65]){const d=t-c;if(d>-.075&&d<.09){const k=1-Math.abs(d)/.09,g=d<0?-1:1;f=`blur(${Math.max(0,k*11).toFixed(1)}px)`;tr=`translateX(${(-g*k*150).toFixed(0)}px) scale(${(1+.42*k).toFixed(3)})`}}
 $('g').style.filter=f;$('g').style.transform=tr;
 const el=$('tag'),tg=rw?null:TG.find(x=>t>=x[0]&&t<x[1]);el.style.display=tg?'block':'none';if(tg){const v=(typeof tg[4]=='function'?tg[4]():V(...tg[4])).clone().project(cam);let x=(v.x+1)/2*W,y=(1-v.y)/2*H+(tg[5]||0);el.textContent=tg[2];el.style.background=COL[tg[3]];el.style.setProperty('--c',COL[tg[3]]);const hw=el.offsetWidth/2+22;el.style.left=cl(x,hw,W-hw)+'px';el.style.top=cl(y,235,700)+'px';el.style.transform=`translate(-50%,-50%) scale(${back(P(t,tg[0],tg[0]+.2))})`}
 const ws=window.WORDS;let i=-1;for(let j=0;j<ws.length;j++)if(t>=ws[j][0]-.03)i=j;const w=ws[i],c=$('w');if(w&&!rw&&t<Math.max(w[1]+.3,Math.min((ws[i+1]||[0])[0]-.03,w[1]+.6))){const s=w[2].replace(/[.,:?¿]/g,'');c.textContent=s;c.style.color=KEY.has(s.toLowerCase())?'#e6d3a3':'#fff';const u=t-w[0]+.03;c.style.opacity=L(.45,1,P(u,0,.07));c.style.transform=`translateX(-50%) translateY(${L(7,0,E(P(u,0,.1)))}px)`}else c.style.opacity=0;
 const p=P(t,0,DUR)*100;$('b').style.width=p+'%';$('d').style.left=p+'%';
 const q=back(P(t,60.9,61.25));$('cta').style.transform=`translateX(-50%) scale(${q})`;$('ct').textContent='NORTE'.slice(0,Math.max(0,Math.floor((t-61.35)/.11)));$('snd').style.opacity=P(t,62,62.25);
};
document.fonts.load('800 40px AR').then(()=>{seek(0);window.OK=1});
