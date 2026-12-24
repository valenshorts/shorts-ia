// ===== VIDEO 1: el lote de 10x30 con la casa clavada en el medio (en este video el norte es +x)
const s0=Sn,w0=Wd,HP=Math.PI/2;window.DUR=En(11)+2.4;const D0=DUR;HZ=0;
for(const g of[flood,floodI,rain,gH,gH1,gH2,gNu,BP,...red4,gJ,gJ2,bRed,pel])if(g)g.visible=false;for(const q of[...air,...dmp,...smell,...conf,...rip,...pipes])q.visible=false;H.visible=false;for(const g of[fN,fS,fE,fW])g.visible=false;
S.children.forEach(o=>{if(o.isMesh&&Math.abs(o.position.x+8.95)<.6&&o.position.y<1.2)o.visible=false});
NBs.forEach(n=>{const x=n.position.x,z=n.position.z;if(Math.abs(x)<16&&z>-18&&z<17)n.userData.no=1;if(Math.abs(x)<18&&Math.abs(x)>16&&z<17)n.position.x+=Math.sign(x)*3.2;if(Math.abs(z)>19&&Math.abs(z)<24&&Math.abs(x)<10)n.position.x+=0});
// ---- constructor de casas: planta w x d, aberturas por cara
const pw=(p,ax,len,at,ops,m=wall,hh=2.86)=>{ops=[...ops].sort((a,b)=>a[0]-b[0]);const piece=(a,b,y0,y1)=>{if(b-a<.02||y1-y0<.02)return;ax=='x'?box(p,b-a,y1-y0,.2,(a+b)/2,(y0+y1)/2,at,m):box(p,.2,y1-y0,b-a,at,(y0+y1)/2,(a+b)/2,m)};let q=-len/2;for(const[c,w,y0,y1]of ops){piece(q,c-w/2,.1,hh);piece(c-w/2,c+w/2,.1,y0);piece(c-w/2,c+w/2,y1,hh);q=c+w/2}piece(q,len/2,.1,hh)};
const casa=(x,z,w,d,o={})=>{const g=G(S,x,0,z),m=o.m||wall;box(g,w,.14,d,0,.09,0,[wc,wc,wood(4,8),wc,wc,wc]);box(g,w+.06,1.2,d+.06,0,-.56,0,0xaaa294);
 pw(g,'x',w,d/2-.1,o.f||[],o.mf||m);pw(g,'x',w,-d/2+.1,o.b||[],m);pw(g,'z',d-.4,w/2-.1,o.r||[],m);pw(g,'z',d-.4,-w/2+.1,o.l||[],m);
 const pwn=(ax,at,[c,ww,y0,y1,k])=>{const px=ax=='x'?c:at,pz=ax=='x'?at:c;if(k=='p'){const q=ax=='x'?box(g,ww,y1-y0,.08,px,(y0+y1)/2,pz,0x6b4020):box(g,.08,y1-y0,ww,px,(y0+y1)/2,pz,0x6b4020);return}wn(g,ax,ww,px,pz,y0+.03,y1-.03,ww>3?4:2);if(y0>.4)ax=='x'?box(g,ww+.2,.07,.34,px,y0-.02,pz,0xe7dfcd):box(g,.34,.07,ww+.2,px,y0-.02,pz,0xe7dfcd)};
 (o.f||[]).forEach(q=>pwn('x',d/2-.1,q));(o.b||[]).forEach(q=>pwn('x',-d/2+.1,q));(o.r||[]).forEach(q=>pwn('z',w/2-.1,q));(o.l||[]).forEach(q=>pwn('z',-w/2+.1,q));
 const rf=G(g);box(rf,w+.3,.26,d+.3,0,2.98,0,roofM);box(rf,w+.36,.05,d+.36,0,3.12,0,wt,0);box(rf,w+.1,.04,d+.1,0,3.14,0,roofM,0);for(const q of[-d/4,d/4])box(rf,w+.1,.03,.05,0,3.17,q,wt,0);g.rf=rf;return g};
const WN=[-4.2,1.9,.95,2.35],CZ=-1.6;
// la casa: 7 x 15; lote x -5..5, z -16..14
const CA=casa(0,CZ,7,15,{f:[[-2.2,1.05,.14,2.3,'p'],[1.1,2.9,.6,2.4]],b:[[-1.6,1.6,.95,2.35],[1.6,1.6,.95,2.35]],r:[[3.4,4.2,.14,2.45],WN],l:[[4,1.6,.95,2.35],[-4.2,1.6,.95,2.35]],mf:brick(1,1)});
// interior: cuarto y living
wl(CA,6.6,.14,0,-2.2,2.7);wl(CA,.14,5,-.6,-4.8,2.7);{const b=bed(CA,1.15,-6.1,0x3a51a8);b.rotation.y=-HP}box(CA,1.7,.03,1.4,1.5,.18,-3.9,0xe6d9bd,0);
{const s=G(CA,-.6,.16,3.3);s.rotation.y=HP;box(s,2.5,.42,1,0,.3,0,blu);box(s,2.5,.8,.28,0,.62,-.46,blu);for(const x of[-1.2,1.2])box(s,.24,.62,1,x,.4,0,blu);box(CA,2.6,.03,3.2,1.3,.18,3.3,0xa8432f,0);box(CA,.65,.09,1.3,1.3,.55,3.3,0x9c6230);for(const z of[2.8,3.8])box(CA,.5,.36,.08,1.3,.34,z,0x6b4020)}
// vecinos y medianeras
const VN1=casa(10.1,CZ-.2,7,14,{m:MS(0xb9c0b4,'plaster'),l:[[-4,1.9,.95,2.35],[3.5,1.6,.95,2.35]],f:[[-1.6,1.05,.14,2.3,'p'],[1.4,2.2,.8,2.35]],b:[[0,2,.95,2.35]],r:[]}),VN2=casa(-10.1,CZ+.6,7,14,{m:MS(0xc7a48c,'plaster'),r:[[-3,1.6,.95,2.35]],f:[[1.6,1.05,.14,2.3,'p'],[-1.4,2.2,.8,2.35]],b:[]});
wl(VN1,.14,5,1.4,-4.4,2.7);{const t=G(VN1,1.24,1.55,-3.3);box(t,.06,.8,1.35,0,0,0,ink)}const tvV=box(VN1,.012,.7,1.22,1.2,1.55,-3.3,B(0x9fd0e8),0);
const md=[];for(const x of[-5,5]){const g=G(S,x,0,-3);box(g,.16,1.5,26,0,.75,0,wc);box(g,.28,.08,26.1,0,1.54,0,cap,0);md.push(g)}{box(S,30,1.7,.16,0,.85,-16,wc);box(S,30,.09,.28,0,1.74,-16,cap,0)}
const ved=box(S,1.3,.06,4.6,-2.2,.06,11.7,tiles(2,8));box(S,3,.06,4.6,2.4,.05,11.7,tiles(5,8,0xcfcac0));
for(const[x,z,r]of[[-4.2,12.7,.45],[-4.3,11.8,.36],[4.3,12.6,.42],[-7.5,9.4,.55],[8,9.6,.5],[12,9.2,.6],[-12,9.6,.6]]){const b=ico(S,r,x,r*.8,z,lfm[Math.abs(z*10|0)%2],2);b.userData.h=1}
for(const[x,z,s]of[[-12.6,11.6,1],[12.9,11.7,1.05],[3.4,-13.6,.95],[-9,-13.2,1.1],[9.4,-13.4,1.05]]){const g=G(S,x,0,z);cyl(g,.12,.18,1.8,12,0,.9,0,0x5b3c22);const a=ico(g,1.1,0,2.5,0,lfm[0],2);a.scale.y=1.15;ico(g,.75,.5,2,.3,lfm[1],1);g.scale.setScalar(s)}
// varillas entre dos puntos
const rod=(p,a,b,r,m)=>{const A_=V(...a),B_=V(...b),d=B_.clone().sub(A_),o=cyl(p,r,r,d.length(),14,0,0,0,m);o.position.copy(A_).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o};
// escalera
const ES=G(S,4.55,.02,1.6);{const al=MS(0xd8a23a,'auto');for(const z of[-.24,.24])rod(ES,[-.75,0,z],[-.02+.36,2.7,z],.032,al);for(let i=1;i<9;i++){const k=i/9;rod(ES,[-.75+1.09*k,2.7*k,-.24],[-.75+1.09*k,2.7*k,.24],.022,al)}ES.rotation.y=0}
{const o=cyl(S,.17,.14,.34,20,4.6,.18,-3.4,MS(0x3a7ca5,'cloth'));cyl(S,.16,.16,.3,20,4.55,.16,-.6,MS(0xc8693d,'cloth'))}
// bici rota
const BI=G(S,-4.35,.02,1.4);{const fr=MS(0xc0332c,'auto'),wh=(z,b)=>{const g=G(BI,0,.36,z),t=add(g,new T.TorusGeometry(.33,.03,10,40),MS(0x17191d,'goma'),0,0,0);t.rotation.y=HP;for(let i=0;i<8;i++){const a=i*Math.PI/8;rod(g,[0,-.32*Math.cos(a),-.32*Math.sin(a)],[0,.32*Math.cos(a),.32*Math.sin(a)],.006,MS(0xc9ccd0,'metal'))}if(b){g.scale.set(1,.86,1.12);g.rotation.set(.3,.35,.2)}return g};wh(.55,1);wh(-.55,0);rod(BI,[0,.36,-.55],[0,.42,-.05],.02,fr);rod(BI,[0,.42,-.05],[0,.85,-.2],.022,fr);rod(BI,[0,.36,-.55],[0,.8,-.18],.016,fr);rod(BI,[0,.42,-.05],[0,.82,.38],.024,fr);rod(BI,[0,.78,-.17],[0,.84,.36],.022,fr);rod(BI,[0,.36,.55],[0,.98,.36],.022,fr);rod(BI,[-.26,1.0,.36],[.26,1.0,.36],.018,MS(0x17191d,'goma'));const s=cap3(BI,.055,.14,0,.89,-.21,MS(0x17191d,'goma'));s.rotation.x=HP;const w=cyl(BI,.075,.075,.03,20,.04,.42,-.05,MS(0xc9ccd0,'metal'));w.rotation.z=HP;BI.rotation.z=-.12}
{const o=box(S,.42,.36,.42,-4.55,.2,-.6,0xb8732f);o.rotation.y=.2;box(S,.36,.3,.36,-4.6,.53,-.62,0x9c6230).rotation.y=-.15}
// gato
const cat=G(S),cg=MS(0x6b6f76,'hair'),cW=MS(0xe9e4da,'hair');{const o=cap3(cat,.095,.27,0,.27,0,cg);o.rotation.x=HP;sph(cat,.085,0,.265,.15,cW).scale.set(.75,.85,.7)}const chd=G(cat,0,.4,.25);{const o=sph(chd,.108,0,0,0,cg);o.scale.set(1.08,.95,.95);sph(chd,.05,0,-.035,.075,cW).scale.set(1.2,.8,.8);sph(chd,.015,0,-.012,.12,MS(0xd98a8a,'eye'));for(const s of[-1,1]){const e=add(chd,new T.ConeGeometry(.043,.09,14),cg,s*.063,.11,-.01);e.rotation.z=-s*.22;const y=sph(chd,.024,s*.043,.022,.09,MS(0xd8c23a,'eye'));y.scale.z=.5;const p=sph(chd,.013,s*.043,.022,.101,MS(0x0b0c10,'eye'));p.scale.set(.55,1.3,.6)}}
const ctl=[];{let p=G(cat,0,.31,-.2);for(let i=0;i<5;i++){cap3(p,.026-.002*i,.07,0,.045,0,cg);ctl.push(p);p=G(p,0,.09,0)}}const cl4=[];for(const x of[-.055,.055])for(const z of[-.13,.13]){const l=G(cat,x,.23,z);cap3(l,.028,.14,0,-.1,0,cg);sph(l,.033,0,-.195,.01,cW).scale.y=.6;cl4.push(l)}
// galeria
const GA=G(S,2.05,0,CZ+3.4);const dk=box(GA,2.75,.13,6,1.42,.06,0,[wc,wc,wood(2,5),wc,wc,wc]);const GP=[];{const mw=MS(0x8a552d,'maderaL');for(const z of[-2.85,0,2.85]){const c=G(GA,2.65,.12,z);box(c,.13,2.45,.13,0,1.22,0,mw);GP.push(c)}const v=G(GA,0,0,0);box(v,.12,.17,6,2.65,2.62,0,mw);box(v,.1,.17,6,.12,2.62,0,mw);for(let i=0;i<13;i++)box(v,2.85,.11,.055,1.38,2.75,-2.88+i*.48,mw);GP.push(v)}
const ME=G(GA,1.42,.13,0);{box(ME,.86,.075,3.1,0,.75,0,0xb8732f);for(const z of[-1.2,1.2]){box(ME,.6,.7,.09,0,.36,z,0x6b4020)}for(const x of[-.78,.78]){box(ME,.34,.06,2.8,x,.46,0,0x9c6230);for(const z of[-1.1,1.1])box(ME,.28,.42,.07,x,.22,z,0x6b4020)}for(const[z,c]of[[-.9,0xf2ede0],[-.2,0xf2ede0],[.6,0xf2ede0]]){cyl(ME,.13,.1,.02,24,-.2,.8,z,MS(c,'cloth'));cyl(ME,.13,.1,.02,24,.2,.8,z+.15,MS(c,'cloth'))}cyl(ME,.13,.08,.12,20,0,.85,1.15,MS(0x3a7ca5,'cloth'));for(const[x,z,c]of[[-.04,1.17,0xd9603b],[.05,1.13,0x7fae45],[0,1.1,0xe6b84c]])sph(ME,.055,x,.93,z,MS(c,'cloth'));cyl(ME,.05,.06,.24,16,.02,.9,.25,MS(0x9fd4e6,'drop'))}
for(const[z,s]of[[-2.5,1]]){const p=G(GA,2.3,.13,z);lat(p,[[0,0],[.16,0],[.22,.34],[.18,.36],[0,.34]],0,0,0,MS(0xc8693d,'cloth'));ico(p,.36,0,.72,0,lfm[0],2);p.scale.setScalar(s)}
// plano sobre la mesa de dibujo
const PL=G(S,0,60,0),cv=(w,h,f)=>{const k=document.createElement('canvas');k.width=w;k.height=h;f(k.getContext('2d'),w,h);const m=new T.CanvasTexture(k);m.colorSpace=T.SRGBColorSpace;return m},hoja=(w,h,m,y)=>{const o=add(PL,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:0xffffff,map:m,transparent:true}),0,y,0,0);o.rotation.x=-HP;return o};
box(PL,9,.2,9,0,-.12,0,wood(5,5));const pap=box(PL,2.5,.02,3.7,0,.0,0,MS(0xf3efe4,'cloth'));
const lin=hoja(2.5,3.7,cv(1000,1480,(q,w,h)=>{q.strokeStyle='#2c4f7a';q.lineWidth=9;q.strokeRect(290,150,420,1180);q.setLineDash([22,16]);q.lineWidth=4;q.strokeRect(60,90,230,1300);q.strokeRect(710,90,230,1300);q.setLineDash([]);q.lineWidth=5;for(const y of[100]){q.beginPath();q.moveTo(290,y);q.lineTo(710,y);q.moveTo(290,y-22);q.lineTo(290,y+22);q.moveTo(710,y-22);q.lineTo(710,y+22);q.stroke()}q.fillStyle='#2c4f7a';q.font='600 52px "DejaVu Sans"';q.textAlign='center';q.fillText('10 m',500,78);q.save();q.translate(250,740);q.rotate(-HP);q.fillText('30 m',0,0);q.restore();q.font='500 40px "DejaVu Sans"';q.fillText('CALLE',500,1420)}),.014);
const pcs=hoja(.735,1.6,cv(588,1280,(q,w,h)=>{q.fillStyle='#e9dfc8';q.fillRect(8,8,w-16,h-16);q.strokeStyle='#17191d';q.lineWidth=22;q.strokeRect(14,14,w-28,h-28);q.lineWidth=14;q.beginPath();q.moveTo(14,450);q.lineTo(w-14,450);q.moveTo(240,14);q.lineTo(240,450);q.moveTo(14,830);q.lineTo(300,830);q.stroke();q.strokeStyle='#c93a25';q.lineWidth=7;q.beginPath();q.moveTo(120,h-14);q.arc(120,h-14,110,-HP,0);q.stroke()}),.03);
const sel=hoja(1.9,.62,cv(1140,372,(q,w,h)=>{q.strokeStyle=q.fillStyle='#c4281c';q.lineWidth=20;q.strokeRect(20,20,w-40,h-40);q.lineWidth=6;q.strokeRect(44,44,w-88,h-88);q.font='700 168px "DejaVu Sans"';q.textAlign='center';q.fillText('CONSULTAR',w/2,248)}),.05);sel.rotation.z=.24;
const lap=G(PL,.98,.09,1.05);{const c=cyl(lap,.045,.045,1.3,6,0,0,0,MS(0xe6a92c,'auto'));const p=add(lap,new T.ConeGeometry(.045,.13,6),MS(0xe9cfa4,'cloth'),0,.715,0);cyl(lap,.047,.047,.09,16,0,-.69,0,MS(0xd98a8a,'cloth'));lap.rotation.set(HP,0,.5)}const reg=box(PL,.24,.03,2.6,-1.72,.0,.1,MS(0xd8c9a0,'maderaL'));
// franjas
const fj=(c,o)=>{const m=add(S,new T.PlaneGeometry(1,15),B(c,{transparent:true,opacity:o,depthWrite:false}),0,.135,CZ,0);m.rotation.x=-HP;return m},FA=fj(0xe0392c,.5),FB=fj(0xe0392c,.5),FV=fj(0x3fb866,.5);
const cot2=mkC(),cot3=mkC(),sC=(c,p,q,k)=>{const e=p.clone().lerp(q,k);seg(c.a,p,e);c.b.position.copy(p);c.c.position.copy(e);const r=Math.atan2(-(q.z-p.z),q.x-p.x);c.b.rotation.y=c.c.rotation.y=r;c.g.visible=k>.01};
// ===== planos
MO.dia[2]=1.0;const SH=[],A=(a,b,c0,c1,l0,l1,o={})=>SH.push([a,b,c0,c1,l0,l1,o]);const ALT=[.62,1.15,.42];
const tC=w0(0,9)+.02,tM=w0(5,1)-.02;
A(0,s0(1)-.08,[8,34,38],[6,31,35],[0,0,5.6],[0,0,5.2],{m:'dia'});
A(s0(1)-.08,s0(2)-.08,[0,17.5,26],[0,15.6,24],[0,0,6.2],[0,0,6.0],{m:'dia',fj:1});
A(s0(2)-.08,s0(2)+1.62,[4.15,1.75,7.6],[4.2,1.6,6.2],[4.3,1.15,0],[4.35,1.2,0],{m:'dia',f:46,pas:1,ex:.4});
A(s0(2)+1.62,s0(3)-.1,[-4.2,1.75,7.6],[-4.22,1.6,6.9],[-4.3,.5,1.4],[-4.3,.52,1.4],{m:'dia',f:46,pas:1,dog:1,ex:.6});
A(s0(3)-.1,w0(3,8)-.1,[0,36,7],[0,34,5],[0,0,.6],[0,0,.4],{m:'dia',fj:2,f:40});
A(w0(3,8)-.1,s0(4)-.08,[4.2,.5,7.2],[4.25,.55,6.9],[4.3,.75,0],[4.3,.75,0],{m:'dia',f:44,pas:1,cat:1,ex:.45});
A(s0(4)-.08,w0(4,7)-.05,[6.317,2.6,-3.55],[6.2,2.4,-3.98],[3.5,1.54,-5.96],[3.5,1.55,-5.9],{m:'dia',f:50,pas:1,vec:1,ex:.3,luz:1});
A(w0(4,7)-.05,s0(5)-.08,[-.35,1.8,-5.2],[.15,1.78,-5.2],[7.3,1.45,-5.42],[7.3,1.45,-5.42],{m:'dia',f:40,vec:2,ex:.35,luz:1});
A(s0(5)-.08,s0(6)-.08,[8,21,22],[9.5,19.5,20.5],[-.6,0,-.2],[-.4,0,-.4],{m:'dia',corre:1});
A(s0(6)-.08,s0(7)-.08,[3.6,11.5,19],[3.9,9.8,16.6],[1.6,.4,2.4],[2.2,.4,2.2],{m:'dia',fj:3});
A(s0(7)-.08,w0(7,8)-.08,[4.5,2.9,10.2],[4.3,2.5,8.8],[3.1,1.2,1.5],[3.1,1.2,1.5],{m:'dia',f:46,gal:1});
A(w0(7,8)-.08,s0(8)-.08,[2.75,2.15,7.4],[2.85,1.95,6.5],[3.45,1.05,1.6],[3.45,1.05,1.6],{m:'inv',f:46,gal:1,inv:1,gente:1});
A(s0(8)-.08,w0(8,2)-.05,[0,26,22],[0,25.6,21.6],[0,0,2.4],[0,0,2.4],{m:'dia',hx:0,ant:1});
A(w0(8,2)-.05,w0(8,4)-.05,[0,25.6,21.6],[0,25.2,21.2],[0,0,2.4],[0,0,2.4],{m:'dia',gal:1,des:1,gente:1});
A(w0(8,4)-.05,s0(9)-.1,[-2.9,1.6,11.2],[-2.6,1.6,10.2],[-2.5,1.5,5.8],[-2.4,1.5,5.8],{m:'tar',f:46});
A(s0(9)-.1,w0(9,12)-.12,[.2,2.9,13.8],[-.5,2.6,12.6],[-3.7,1.3,5],[-3.9,1.3,5],{m:'dia',f:42,med:1});
A(w0(9,12)-.12,s0(10)-.08,[.25,65.0,2.6],[.1,64.4,1.9],[0,60,.25],[0,60,.2],{m:'dia',f:46,pl:1});
A(s0(10)-.08,w0(10,9)-.12,[-.4,64.8,2.3],[-.1,64.4,2.0],[0,60,.25],[0,60,.2],{m:'dia',f:46,pl:2});
A(w0(10,9)-.12,s0(11)-.08,[4.55,1.75,11],[4.5,1.65,10],[3.85,1.1,4.6],[3.85,1.05,4.6],{m:'tar',f:38,emp:1,hx:0});
A(s0(11)-.08,999,[4.2,.62,6.4],[4.2,.56,5.0],[4.25,.7,0],[4.25,.62,0],{m:'dia',f:44,pas:1,cat:2,ex:.55,hx:0});
const HXf=(t,o)=>{if(o.hx!==undefined)return o.hx;return t<tM?0:-1.5*E(P(t,tM,tM+1.15))};
FY=(x,z)=>{const hx=window.HX;return Math.abs(x-hx)<3.5&&Math.abs(z-CZ)<7.5?.16:hx<-1.4&&x>2&&x<4.85&&Math.abs(z-CZ-3.4)<3?.125:Math.abs(x-10.1)<3.5?.16:.02};
const scene=t=>{const s=SH.find(x=>t<x[1])||SH[SH.length-1],o=s[6],end=Math.min(s[1],D0),kk=P(t,s[0],end),k=1-(1-kk)**1.8,u=t-s[0];PO=[0,0];HY=0;
 cam.fov=o.f||40;cam.updateProjectionMatrix();cam.position.copy(V(...s[2]).lerp(V(...s[3]),k));cam.lookAt(V(...s[4]).lerp(V(...s[5]),k));if(o.emp)cam.position.y+=.02*Math.sin(t*31)*(1-P(u,0,1.2));cam.updateMatrixWorld();
 const a=MO[o.m],mc=i=>C(a[i]),mn=i=>a[i];hemi.intensity=mn(2);hemi.color.copy(mc(3));sun.intensity=mn(4);sun.color.copy(mc(5));grass.color.copy(mc(6));lamp.intensity=0;$('g').style.background=`linear-gradient(#${mc(1).getHexString()},#${mc(0).getHexString()})`;
 const sd_=o.inv?[Math.cos(.56),Math.sin(.56),.22]:o.m=='tar'?[-.35,.5,.9]:o.pl?[.7,1.1,-.5]:o.med?[.55,1.0,.85]:ALT;sun.position.set(sd_[0]*50,sd_[1]*50+(o.pl?60:0),sd_[2]*50);sun.target.position.set(0,o.pl?60:0,0);
 const hx=window.HX=HXf(t,o),lift=t<tC?null:7*drop(t,tC,.7);HY=0;CA.visible=t>=tC-.0&&!o.pl;CA.position.set(hx,lift||0,CZ);
 [VN1,VN2,...md].forEach(g=>g.visible=!o.pl);PL.visible=!!o.pl;NBs.forEach(n=>n.visible=!o.pl&&!n.userData.no&&Math.hypot(n.position.x-cam.position.x,n.position.z-cam.position.z)>9);gd.visible=!o.pl;VN1.rf.visible=true;
 const ig=!!o.gal;const tg=w0(7,1)-.1;GA.visible=(ig||(hx<-1.4&&t>s0(8)))&&!o.pl&&o.hx===undefined;if(GA.visible){const q=i=>ig&&t<s0(8)?back(P(t,tg+i*.13,tg+.42+i*.13)):1;dk.scale.set(Math.max(.01,q(0)),1,1);dk.position.x=.045+1.375*Math.max(.01,q(0));GP.slice(0,3).forEach((g,i)=>{g.scale.y=Math.max(.01,q(1.5+i*.5));g.visible=q(1.5+i*.5)>.01});GP[3].visible=q(3.6)>.01;GP[3].position.y=(1-q(3.6))*2.4;const m_=t<s0(8)&&ig?back(P(t,w0(7,4)-.05,w0(7,4)+.4)):1;ME.visible=m_>.01;ME.scale.setScalar(Math.max(.01,m_));GA.children.filter(c=>c.position.x>2.2&&c.position.x<2.4).forEach(c=>c.visible=m_>.5)}
 const br=o.hx===0||hx>-.05;ES.visible=br&&!o.pl;BI.visible=br&&!o.pl&&t>tC;ES.visible=ES.visible&&t>tC;
 // franjas y cotas
 [FA,FB,FV].forEach(m=>m.visible=false);cota.g.visible=cot2.g.visible=cot3.g.visible=false;[cota,cot2,cot3].forEach(c=>[c.a,c.b,c.c].forEach(m=>m.visible=true));
 if(o.fj==1||o.fj==2){const q=o.fj==1?E(P(u,.1,.6)):1;FA.visible=FB.visible=true;FA.scale.set(1.5,q,1);FB.scale.set(1.5,q,1);FA.position.set(4.25,.135,CZ+7.5*(1-q));FB.position.set(-4.25,.135,CZ+7.5*(1-q));const pu=.5+.12*Math.sin(t*7);FA.material.opacity=FB.material.opacity=pu;if(o.fj==1){const kq=E(P(t,w0(1,3)-.1,w0(1,3)+.35));sC(cota,V(3.52,.5,6.5),V(4.92,.5,6.5),kq);sC(cot2,V(-4.92,.5,6.5),V(-3.52,.5,6.5),kq)}}
 if(o.fj==3){const q=E(P(u,.15,.9));FV.visible=true;FV.scale.set(3,1,1);FV.position.set(3.5,.135,CZ);FV.material.opacity=.5*q;const kq=E(P(t,w0(6,7)-.05,w0(6,7)+.4));sC(cota,V(2.04,.5,6.5),V(4.92,.5,6.5),kq)}
 if(o.corre){FA.visible=FB.visible=true;const w1=1.5-hx*1,w2=1.5+hx;FA.scale.set(w1,1,1);FA.position.set(5-w1/2,.135,CZ);FA.material.color.set(mix(0xe0392c,0x3fb866,E(P(t,tM+.3,tM+1.2))));FA.material.opacity=.5;FB.scale.set(Math.max(.01,w2),1,1);FB.position.set(-5+w2/2,.135,CZ);FB.visible=w2>.03;FB.material.opacity=.5}else FA.material.color.set(0xe0392c);
 if(t<s0(1)-.08){const q=E(P(t,w0(0,4)-.1,w0(0,4)+.35)),q2=E(P(t,w0(0,6)-.1,w0(0,6)+.4));sC(cota,V(-4.95,.35,14.15),V(4.95,.35,14.15),q);sC(cot2,V(5.0,1.9,13.6),V(5.0,1.9,-15.8),q2)}
 // flechas de la mudanza y rayos
 flow.forEach((g,i)=>{g.visible=!!o.corre&&t<tM+1.3&&i<4;if(g.visible){const q=(t*.9+i*.25)%1;g.position.set(3.2-q*1.6+hx,3.5,CZ-4.5+i*3);g.rotation.set(0,Math.PI,0);g.scale.setScalar(1.3);g.m.color.set(0xffffff);g.m.opacity=Math.min(1,q*5,(1-q)*5)}});
 rays.forEach((m,i)=>{m.visible=false;if(o.inv&&i<5){const q=E(P(u,.1+i*.06,.6+i*.06)),z=CZ+1.2+i*.72,y1=i%2?.2:.9,x1=i%2?1.6:3.5-(i%3)*.3,r=7.5,x0=x1+Math.cos(.56)*r,y0=y1+Math.sin(.56)*r;if(q>0)seg(m,V(x0,y0,z),V(L(x0,x1,q),L(y0,y1,q),z))}m.material.opacity=.42+.06*Math.sin(t*8+i)});ball.visible=halo.visible=false;
 const Dq=tC+.24,du=P(t,Dq,Dq+.8);dust.forEach(d=>{d.visible=du>0&&du<1;if(!d.visible)return;const r=1+.25*Math.sqrt(du),b=d.userData;d.position.set(Math.cos(b)*4.4*r,.3+du*.5,CZ+Math.sin(b)*8.6*r);d.scale.set((1-du)*1.5+.01,(1-du)+.01,(1-du)*1.5+.01)});
 // gente
 PP.forEach((p,i)=>{let d=null;if(o.vec){if(i==0)d=['stand',o.vec==2?2.1:2.75,o.vec==2?-5.82:-5.35,o.vec==2?1.5:HP-.3];if(i==2)d=['stand',7.3,-5.42,-HP]}if(o.gente){if(i==0)d=[o.inv?'sit joy':'sit',2.05+.64,CZ+3.1,HP];if(i==1)d=['sit',2.05+2.2,CZ+3.6,-HP]}if(o.med&&i==0)d=['point',-3.1,7.3,-2.2];if(o.med&&i==1)d=['stand',-1.5,7.7,-2.4];if(o.emp&&i==0)d=['push',4.02,5.1,-HP];if(o.emp&&i==1)d=['push',4.02,4.0,-HP];
  pose(p,i,t,d,s);if(!d)return;if(d[0]=='push'){const j=.05*Math.sin(t*17+i);p.b.rotation.x=.42+j;p.A.forEach(q=>{q[0].rotation.set(-1.75-j,0,0);q[1].rotation.x=-.12});p.K[0][0].rotation.x=.55;p.K[0][1].rotation.x=.25;p.K[1][0].rotation.x=-.35;p.K[1][1].rotation.x=.6;p.hd.rotation.set(-.3,0,.05*Math.sin(t*20));p.g.position.y-=.05;p.dr.forEach((q,j2)=>{const v=(t*1.4+j2*.2)%1;q.visible=true;q.position.set((j2%2?1:-1)*(.2+v*.3),1.15+v*.4-v*v*1.2,.1);q.scale.setScalar(1.1-v*.5)});p.skin.color.set(0xe57c5c)}
  if(o.vec==1||(o.vec==2&&i==2)){p.A[1][0].rotation.set(-2.5,0,.35+.25*Math.sin(t*9+i));p.A[1][1].rotation.x=-.5}if(o.vec==2&&i==0){p.hd.rotation.set(0,L(.0,-1.0,E(P(t,w0(4,11),w0(4,11)+.35))),0)}if(o.gente)p.g.position.y=.125-.0});
 tvV.material.color.set([0x9fd0e8,0xbfe0c8,0xe8c8a8,0xa8b8e8][Math.floor(t*2.6)%4]);
 // perro atascado
 dog.visible=!!o.dog;if(o.dog){const q=Math.sin(u*5.2);dog.position.set(-4.25,.02,3.35);dog.rotation.set(0,HP*.92*q,0);dl.forEach((l,i)=>l.rotation.x=.5*Math.sin(t*22+i*1.6));tail.rotation.set(-.6,0,.6*Math.sin(t*13));dh.rotation.set(.1,.7*Math.cos(u*5.2),0);dh.position.set(0,.63,.4)}
 cat.visible=!!o.cat;if(o.cat){if(o.cat==1){const q=P(t,s[0],s[1]+.6),w=t*11;cat.position.set(4.2+.1*Math.sin(t*2),.02,L(1.4,5.7,q));cat.rotation.set(0,.08*Math.sin(t*2.2),0);cat.scale.setScalar(1.55);cl4.forEach((l,i)=>l.rotation.x=.55*Math.sin(w+(i==0||i==3?0:Math.PI)));chd.rotation.set(0,.25*Math.sin(t*1.7),0);cat.rotation.x=0}else{cat.position.set(4.2,.02,3.1);cat.rotation.set(0,0,0);cat.scale.setScalar(1.7);cl4.forEach(l=>l.rotation.x=0);const q=E(P(u,.5,.95));chd.rotation.set(-.08,L(-1.1,0,q),L(0,.28,E(P(t,w0(11,6),w0(11,6)+.4))))}ctl.forEach((g,i)=>g.rotation.set(i?.12:-.5,0,.28*Math.sin(t*3-i*.7)))}
 // plano
 if(o.pl==1){pcs.position.x=0;const q=P(t,w0(9,14)-.05,w0(9,14)+.18);sel.visible=q>0;const z=L(2.2,1,E(q));sel.scale.set(z,z,1);sel.position.set(.05,.05+(1-q)*.8,.35);lap.visible=true}if(o.pl==2){sel.visible=false;const q=[0,.33,-.33,.33,-.158];const v=u/.42,i=Math.min(3,Math.floor(v));pcs.position.x=L(q[i],q[i+1],E(cl(v-i)));lap.visible=true}
 pcs.position.z=.12;
 if(!window.NOR)R.render(S,cam);window.CUR={cam,sun,lamp,hemi,o,mc,mn,HY,HZ}};
const TG=[[w0(0,4)-.05,s0(1)-.12,'10 m de frente',0,V(0,.5,14.2)],[w0(0,6)-.05,s0(1)-.12,'30 m de fondo',0,V(5,2,-2)],[w0(1,3),s0(2)-.12,'1,5 m',1,V(4.25,.6,6.5)],[w0(1,3)+.15,s0(2)-.12,'1,5 m',1,V(-4.25,.6,6.5)],[w0(3,1),w0(3,8)-.14,'45 m² perdidos',1,V(4.25,.3,-1)],[w0(4,5),w0(4,7)-.1,'Ventana contra ventana',1,V(5,2.3,-5.9)],[w0(6,7),s0(7)-.12,'3 m',2,V(3.5,.6,6.5)],[w0(7,3),w0(7,8)-.12,'Galería',2,V(4.6,2.8,2.5)],[w0(7,8)+.1,s0(8)-.12,'Sol de invierno',3,V(3.4,1.0,CZ+3.4)],[w0(8,0)+.05,w0(8,2)-.08,'Antes',1,V(0,3.3,-1.6)],[w0(8,2)+.02,w0(8,4)-.08,'Después',2,V(-1.5,3.3,-1.6)],[w0(9,9),w0(9,12)-.15,'Medianera',0,V(-5,1.6,5.2)],[w0(10,8)-.05,w0(10,9)-.15,'Gratis',2,V(0,60.1,-.5)]];
window.META=()=>({RW:[],TG:TG.map(g=>[g[0],g[1],g[2],g[3],g[4].x,g[4].y,g[4].z]),SH:SH.map(s=>[s[0],s[1]]),DUR:D0,up:999,slab:EXP.L.indexOf(plin),luces:[[1.4,2.3,-6.0,110],[0,2.3,1.6,30],[-1.5,2.3,4.2,16],[8.0,2.3,-5.0,80,1]]});window.TT=t=>t;window.seek=scene;
