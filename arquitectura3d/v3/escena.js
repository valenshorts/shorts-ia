// ===== VIDEO 3: el ventanal al oeste  (norte=+z, oeste=+x; la casa arranca girada 90 grados)
const s0=Sn,w0=Wd,HP=Math.PI/2;HZ=-4;const D0=En(12)+2.45;window.DUR=D0;
const HG=G(S),RG=G(S);for(const p of PP)HG.add(p.g);HG.add(dog);rays.forEach(r=>RG.add(r));const TGI=w0(7,1)-.05,TGD=1.55;
const rot=(v,th)=>V(v[0]*Math.cos(th)+v[2]*Math.sin(th),v[1],-v[0]*Math.sin(th)+v[2]*Math.cos(th)+HZ);
car.visible=false;Ga.children.forEach(c=>{if(c.isGroup&&c!==ter&&c!==lav&&c!==car&&c.children.length>8&&c.position.x<-1)c.visible=false});wn(Ga,'x',2.9,0,3.9,.16,2.4,3);Nw.visible=stp.visible=false;
// laguna al oeste
const lago=add(S,new T.PlaneGeometry(130,90),new T.MeshLambertMaterial({color:0x4d8fb8,transparent:true,opacity:.9}),13+65,.03,-31.4,0);lago.rotation.x=-HP;lago.material.userData.k='agua';box(S,.5,.22,90,13,.05,-31.4,0xcfc6b6,0);
{const m=MS(0x8a9a4a,'cloth');for(let i=0;i<70;i++){const z=-26+rnd()*38,o=cyl(S,.004,.014,.5+rnd()*.5,5,13.5+rnd()*1.2,.25,z,m,0);if(Math.abs(z-HZ)<5)o.visible=false;o.rotation.z=(rnd()-.5)*.3}}
const dock=G(S,13,0,5.2);box(dock,5,.09,1.2,2.4,.24,0,0x9c6230);for(const x of[.6,2.4,4.6])for(const z of[-.5,.5])cyl(dock,.06,.06,.9,10,x,.1,z,0x6b4020);
const boat=G(S,19.6,.1,2.4);{const b=lat(boat,[[0,0],[.35,.03],[.52,.22],[.56,.42],[.5,.42],[.44,.2],[0,.12]],0,0,0,MS(0xf2ede0,'cloth'));b.scale.set(2.5,1,1);box(boat,.25,.05,.95,.3,.34,0,0xb8732f);box(boat,.25,.05,.9,-.6,.34,0,0xb8732f)}
// tele
const tv=G(H,1.1,.14,3.3);box(tv,1.5,.34,.38,0,.17,0,0xb8732f);box(tv,.3,.06,.2,0,.37,0,ink);box(tv,1.16,.68,.05,0,.76,0,ink);const scr=box(tv,1.08,.6,.012,0,.76,-.032,B(0x9fd0e8),0);
// anteojos
const mkA=p=>{const g=G(p);for(const q of[-1,1]){const a=sph(g,.098,q*.092,.05,.186,MS(0xe8502f,'auto'));a.scale.set(1,.82,.36);const b=sph(g,.08,q*.092,.05,.2,MS(0x0b0c10,'eye'));b.scale.set(1,.8,.4);box(g,.018,.022,.22,q*.198,.075,.09,MS(0xe8502f,'auto'))}box(g,.07,.022,.03,0,.07,.215,MS(0xe8502f,'auto'));return g};
const aN=mkA(PP[0].hd),aD=mkA(dh),aF=mkA(S);aD.scale.setScalar(.78);aD.position.set(0,.045,-.02);
// brujula en el pasto
const CP=G(S,5.4,0,8.6);{const c=cyl(CP,2.15,2.2,.1,60,0,.05,0,0xd8cfb4);c.material.userData.k='cemento';const r=add(CP,new T.TorusGeometry(2.0,.05,10,72),MS(0x2b3038,'metalN'),0,.11,0);r.rotation.x=HP;for(let i=0;i<24;i++){const a=i*Math.PI/12;const o=box(CP,.05,.03,i%6?.14:.0001+.26,Math.sin(a)*1.84,.11,Math.cos(a)*1.84,0x2b3038,0);o.rotation.y=a}}
const LT=[],lt3=(c,x,z,col)=>{const k=document.createElement('canvas');k.width=k.height=256;const q=k.getContext('2d');q.font='bold 220px "DejaVu Sans"';q.textAlign='center';q.fillStyle=col;q.fillText(c,128,206);const m=new T.CanvasTexture(k);m.colorSpace=T.SRGBColorSpace;const o=add(CP,new T.PlaneGeometry(.72,.72),new T.MeshBasicMaterial({color:0xffffff,map:m,transparent:true,depthWrite:false}),x,.115,z,0);o.rotation.x=-HP;LT.push(o);return o};
lt3('N',0,1.38,'#1f7a4a');lt3('S',0,-1.38,'#2b3038');lt3('O',1.38,0,'#c93a25');lt3('E',-1.38,0,'#2b3038');
const ND=G(CP,0,.2,0);{const mk=(c,s)=>{const o=add(ND,new T.ConeGeometry(.17,1.0,4),MS(c,'auto'),0,0,s*.5);o.rotation.x=s*HP;o.scale.z=.4};mk(0xd8412f,1);mk(0xf4efe2,-1);cyl(ND,.12,.12,.12,24,0,.02,0,MS(0xc9a24a,'metal'))}
// termometro gigante en la galeria
const TH=G(H,-1.5,.11,6.1);{const f=box(TH,.78,2.5,.12,0,1.3,0,0xf6f1e4);cyl(TH,.075,.075,1.75,24,0,1.45,.085,MS(0xffffff,'cloth'));for(let i=0;i<9;i++)box(TH,i%2?.1:.17,.02,.02,.2,.75+i*.18,.07,ink);sph(TH,.17,0,.45,.08,MS(0xd8301f,'auto'))}const mer=cyl(TH,.05,.05,1,24,0,.5,.13,MS(0xd8301f,'auto'));
// cortinas
const CU=[-1,1].map(q=>{const g=G(H,q*2.62,.16,3.58);for(let i=0;i<12;i++){const o=cyl(g,.135,.15,2.3,18,-q*(.11+i*.222),1.16,(i%2?.045:-.045),MS(0xe6d6b4,'cloth'));o.scale.z=.8}return g});const cuR=cyl(H,.022,.022,5.4,12,0,2.5,3.58,MS(0x2b3038,'metalN'));cuR.rotation.z=HP;
// ventana chica al oeste + parasoles + arbol
const VO=G(H,7.02,0,1.3);{box(VO,.05,1.25,1.5,.0,1.62,0,MS(0x1c2a33,'vidrio2'));for(const z of[-.75,0,.75])box(VO,.1,1.3,.07,.02,1.62,z,ink);for(const y of[.98,2.27])box(VO,.12,.07,1.57,.02,y,0,ink);box(VO,.2,.07,1.75,.06,.9,0,0xe7dfcd)}
const LV=[...Array(7)].map((_,i)=>{const o=box(VO,.34,1.62,.05,.34,1.62,-.84+i*.28,0x9c6230);o.rotation.y=.35;return o}),LR=[.78,2.46].map(y=>box(VO,.36,.06,1.9,.34,y,0,ink));
const TR=G(S,9.7,0,HZ-1.6);{cyl(TR,.13,.2,2,16,0,1,0,0x5b3c22);const a=ico(TR,1.3,0,2.9,0,lfm[0],2);a.scale.y=1.15;ico(TR,.9,.6,2.35,.4,lfm[1],1);ico(TR,.8,-.55,2.5,-.35,lfm[0],1)}
for(const n of NBs)if(n.position.x>9&&n.position.z<13)n.userData.no=1;
// ===== planos: l=1 coordenadas de la casa (con el giro que tenga al empezar el plano)
const SH=[],A=(a,b,c0,c1,l0,l1,o={})=>SH.push([a,b,c0,c1,l0,l1,o]);
MO.pue=['#ffb45e','#8a5a78',.62,0xffd2b0,2.6,0xff9a4a,0x7f8a3a];MO.tar=['#ffd9a0','#7fa3c4',.85,0xffe8d2,3.3,0xffbe80,0x86a04a];
A(0,w0(0,5)-.03,[8.2,4.4,14.6],[5.6,3.2,11.2],[.7,1.1,2.6],[1,1.2,2.2],{l:1,m:'tar',a:22,pe:[['sit',1.1,.95]],dg:[-1,6.2]});
A(w0(0,5)-.03,s0(1)-.03,[-.75,2.0,3.35],[-.15,1.85,2.75],[1.05,1.3,.8],[1.1,1.42,.8],{l:1,m:'tar',a:20,nr:1,ex:.2,f:42,pe:[['sit',1.1,.95]],an:1});
A(s0(1)-.03,s0(2)-.03,[23,15.5,3.6],[19,11.4,2.6],[4.8,0,-1.2],[5.8,0,-.6],{m:'tar',a:24,ar:1,bru:1,pe:[['sit',1.1,.95]],dg:[-1,6.2]});
A(s0(2)-.03,w0(2,4)-.12,[1.15,2.05,-1.15],[1.1,1.9,-.55],[1.05,1.42,6],[1.05,1.5,6],{l:1,nb:1,ex:.45,m:'pue',a:4.6,ball:150,f:52,pe:[['sit',1.65,.95],['sit',.55,.95]],an:1});
A(w0(2,4)-.12,s0(3)-.05,[.0,1.8,2.75],[.2,1.75,2.5],[1.1,1.4,.8],[1.1,1.45,.8],{l:1,m:'pue',a:13,nr:1,f:40,pe:[['sit cub',1.1,.95]],an:1});
A(s0(3)-.05,s0(4)-.12,[14.4,4.6,7.2],[11.6,3.7,5.8],[0,1.6,1.8],[0,1.35,.8],{l:1,m:'dia',m2:'tar',mk:[w0(3,3),w0(3,6)],a:52,a2:15,ak:[w0(3,3),w0(3,7)+.1],hw:1,r:[w0(3,7),.05],pe:[['sit hot',1.65,.95],['sit hot',.55,.95]],an:1});
A(s0(4)-.12,s0(5)-.12,[.3,2,14.4],[-.1,1.8,13.2],[-.72,1.2,6],[-.76,1.28,6],{l:1,m:'tar',a:26,f:36,ter:1,dl:[-.05,6.6,.35],pe:[]});
A(s0(5)-.12,s0(6)-.07,[13,4.5,9.6],[11.2,3.7,8.4],[0,1.9,2.9],[0,1.75,2.6],{l:1,m:'tar',a:16,hw:1,r:[w0(5,7)-.1,.04],pe:[['sit hot',1.65,.95],['sit hot',.55,.95]],an:1});
A(s0(6)-.07,w0(6,3)-.05,[.9,2.15,-1.5],[.7,2.05,-1.15],[.7,1.4,4],[.6,1.4,4],{l:1,nb:1,ex:.45,m:'pue',a:9,ball:150,f:52,pe:[['sit',1.65,.95],['sit',.55,.95]],an:1});
A(w0(6,3)-.05,s0(7)-.18,[-1.95,2.2,3.45],[-1.5,2.1,3.2],[1.25,1.25,.85],[1.25,1.32,.85],{l:1,m:'tar',a:18,f:44,cal:1,ex:.55,pe:[['sit hot',1.65,.95],['sit hot',.55,.95]]});
A(s0(7)-.18,s0(8)-.08,[19,18.5,20],[17,15.2,18.2],[1.6,.6,1.4],[2,0,3],{m:'dia',a:52,ar:2,bru:2,pe:[]});
A(s0(8)-.08,s0(9)-.08,[15,5,9],[12.6,4.2,7.6],[0,2.5,2.6],[0,2.2,2.7],{l:1,m:'dia',a:78.8,hw:1,r:[w0(8,3),.04],pe:[['sit joy',1.65,.95],['sit',.55,.95]]});
A(s0(9)-.08,s0(10)-.08,[13.4,4.2,6.6],[10.6,3.3,5.4],[0,1.7,2],[0,1.2,1.7],{l:1,m:'inv',a:32,hw:1,r:[w0(9,3),.04],pe:[['sit joy',1.65,.95],['sit',.55,.95]],dl:[2.35,2.5,1.9]});
A(s0(10)-.08,s0(11)-.05,[18.6,5.2,9.2],[17.2,4.6,7],[7,1.6,1.2],[7.6,2,.3],{l:1,m:'tar',a:20,west:1,rw:w0(10,4),pe:[]});
A(s0(11)-.05,w0(11,3)-.06,[-2.9,2.3,7.2],[-2.2,2.15,7.0],[8,1.45,5.7],[8,1.5,5.7],{l:1,m:'pue',a:8,west:1,ball:150,f:46,pe:[['stand',2.3,6.75,1.57],['stand',2.2,5.75,1.57]],dg:[2.7,4.9,1.4],an:1});
A(w0(11,3)-.06,s0(12)-.06,[9,2,8.6],[8.2,1.8,8.2],[2.6,.98,6.45],[2.7,.95,6.5],{l:1,m:'tar',a:24,west:1,f:36,pe:[['joy',2.3,6.1,1.1],['stand',1.5,5.6,1.1]],dg:[2.9,7.0,1.15],an:2});
A(s0(12)-.06,999,[13,11,19.5],[17.5,14.5,21.5],[4,0,5],[2.6,.2,1.2],{m:'tar',a:24,west:1,bru:3,pe:[['stand',1.2,6.4,.9],['stand',.1,6.2,.9]],dg:[2.4,6.8,.8]});
window.THS=t=>t<TGI+.4?HP:0;
const cR=(v,s)=>{const th=s[0]<TGI?HP:0;return s[6].l?rot(v,th):V(...v)};
const scene=t=>{const s=SH.find(x=>t<x[1])||SH[SH.length-1],o=s[6],end=Math.min(s[1],D0),kk=P(t,s[0],end),k=1-(1-kk)**1.8,th0=s[0]<TGI?HP:0;PO=[0,0];
 const c0=cR(s[2],s),c1=cR(s[3],s),l0=cR(s[4],s),l1=cR(s[5],s);cam.fov=o.f||40;cam.updateProjectionMatrix();cam.position.copy(c0.lerp(c1,k));cam.lookAt(l0.lerp(l1,k));cam.updateMatrixWorld();
 const a=MO[o.m],b=MO[o.m2||o.m],mk=o.m2?E(P(t,...o.mk)):0,mc=i=>C(a[i]).lerp(C(b[i]),mk),mn=i=>L(a[i],b[i],mk);hemi.intensity=mn(2);hemi.color.copy(mc(3));sun.intensity=mn(4);sun.color.copy(mc(5));grass.color.copy(mc(6));lamp.intensity=0;
 $('g').style.background=`linear-gradient(#${mc(1).getHexString()},#${mc(0).getHexString()})`;
 // casa
 const u=P(t,TGI,TGI+TGD),th=HP*(1-E(P(u,.14,.74))),lift=u<=0||u>=1?0:u<.72?3.2*Math.sin(Math.min(1,u/.36)*HP):3.2*drop(u,.72,.28);HY=lift;H.rotation.y=th;H.position.set(0,lift,HZ);H.visible=true;window.HR=th;
 const ths=o.west?HP:THS(t);HG.rotation.y=o.l?th0:th;HG.position.set(0,lift,HZ);RG.rotation.y=o.west&&o.rw?0:ths;RG.position.set(0,0,HZ);
 const alt=L(o.a,o.a2??o.a,o.ak?E(P(t,...o.ak)):0)*Math.PI/180,ca=Math.cos(alt),sa=Math.sin(alt);{const ox=o.r?0:ths?3:-10,q=rot([ox,sa*50,ca*50],ths);sun.position.copy(q);sun.target.position.set(0,0,HZ)}
 const bd=o.ball;ball.visible=!!(bd||(o.hw&&o.r));halo.visible=ball.visible;const d0=L(6.4,8.8,cl(alt/1.4));if(bd){const q=rot([6,sa*bd,ca*bd],ths);ball.position.copy(q);ball.scale.setScalar(4.6);halo.scale.setScalar(4.2)}else{const q=rot([0,1.5+sa*d0,3.9+ca*d0],ths);ball.position.copy(q);ball.scale.setScalar(1);halo.scale.setScalar(1+.04*Math.sin(t*5))}halo.position.copy(ball.position);
 gd.visible=true;DT.visible=false;fW.visible=false;NBs.forEach(n=>n.visible=!n.userData.no&&!(Math.hypot(n.position.x-cam.position.x,n.position.z-cam.position.z)<11&&cam.position.y<14));fE.visible=!(cam.position.x<-9&&cam.position.y<6);fS.visible=!(cam.position.z<-12&&cam.position.y<9);fN.visible=!(cam.position.z>13.5&&cam.position.y<4);
 for(const g of[gH,gH1,gH2,gEv,gBe,gGo,gBa,gKw,gN,gNu,BP,rain,flood,floodI,bRed,gJ,gJ2,pel,bkt,Nw,stp])g.visible=false;for(const q of[red4,wat,steam,smell,dmp,rip,lts,conf,pipes,air])q.forEach(d=>d.visible=false);cota.g.visible=false;stain.visible=wet.visible=false;
 // modulos
 const nr=!!o.nr;[Rc,Rb,Rg].forEach(r=>r.visible=!nr);Bd.position.set(-5,0,0);Bd.scale.x=-1;Ga.position.set(5,0,0);Ga.scale.x=1;Bd.visible=Ga.visible=!o.hw;Ba.position.set(1.75,0,-2.62);Ba.visible=!o.hw&&!o.nb;kPlug.visible=false;kWin.visible=true;kWin.position.set(0,0,-3.9);pat.visible=true;grt.visible=false;
 VO.visible=!o.hw&&t>TGI+TGD*.5;LV.forEach((l,i)=>{const q=back(P(t,w0(10,7)+.1+i*.07,w0(10,7)+.45+i*.07));l.visible=q>.01;l.scale.y=Math.max(.01,q)});LR.forEach(l=>l.visible=t>w0(10,7)+.05);const tq=back(P(t,w0(10,11)-.1,w0(10,12)+.25));TR.visible=tq>.01;TR.scale.setScalar(Math.max(.01,tq)*1.02);
 const te=w0(5,1)-.05;eave.visible=t>te;eave.position.y=drop(t,te)*8;eave.position.z=Math.min(1.2,drop(t,te)*5);const ev=t>te+.4?1:0;
 const tc=w0(6,0)-.02,cq=t<TGI?E(P(t,tc,tc+.75)):0;CU.forEach((g,i)=>{g.visible=t>s0(6)-.2&&t<TGI+.6;g.scale.x=L(.16,1,cq)});cuR.visible=t<TGI+.6;tv.visible=t<TGI+.6;scr.material.color.set([0x9fd0e8,0xbfe0c8,0xe8c8a8,0xa8b8e8][Math.floor(t*2.3)%4]);
 TH.visible=!!o.ter;{const h=L(.35,1.62,E(P(t,w0(4,2),w0(4,5)+.3)));mer.scale.y=h;mer.position.y=.5+h/2}
 // brujula
 CP.visible=!o.l;CP.position.set(o.bru==1?7.2:5.7,0,o.bru==1?.9:2.5);CP.scale.setScalar(.78);const mat_=Cn.children.find(c=>Math.abs(c.position.x-2.55)<.01&&Math.abs(c.position.z-3.15)<.01);if(mat_)mat_.visible=!o.hw;LT.forEach(l=>l.rotation.z=o.bru==1?HP*.72:.35);{const u0=t-s[0];ND.rotation.y=o.bru==3?1.1*Math.sin(u0*2.6)+.6*Math.sin(u0*1.1):o.bru?1.6*Math.exp(-u0*1.7)*Math.cos(u0*7):0}
 // flechas de hacia donde mira
 flow.forEach((g,i)=>{const w=o.ar==1&&t>w0(1,3),n=o.ar==2&&t>w0(7,5);g.visible=(w||n)&&i<9;if(!g.visible)return;const q=(t*.5+Math.floor(i/3)/3+(i%3)*.08)%1;if(w){g.position.set(4.6+q*5.4,.5,HZ+(i%3-1)*1.5);g.rotation.set(0,0,0)}else{g.position.set((i%3-1)*1.5,.5,HZ+4.6+3.4+q*4.6);g.rotation.set(0,-HP,0)}g.scale.setScalar(1.05);g.m.color.set(w?0xf08a3a:0x4fb866);g.m.opacity=Math.min(1,q*6,(1-q)*6)});
 // rayos
 const ob=solids(ev).concat([[-4.1,-3.8,0,2.8]]);rays.forEach((m,i)=>{m.visible=false;const hi=alt>1,off=(i-(NR-1)/2)*(hi?.62:.29)-(hi?1.1:.2);if(o.r&&t>=o.r[0]){const X=-2.4+((i*3)%8)*.68,z0=3.9+ca*d0+sa*off,y0=1.5+sa*d0-ca*off,q=E(P(t,o.r[0]+i*o.r[1],o.r[0]+.4+i*o.r[1]));if(q<=0)return;const hh=cast(z0,y0,-ca,-sa,ob);seg(m,V(X*.35,y0,z0),V(L(X*.35,X,q),L(y0,hh[1],q),L(z0,hh[0],q)))}else if(o.rw){const z=.72+i*.165,y=1.15+((i*3)%8)*.13,q=E(P(t,o.rw+i*.04,o.rw+.4+i*.04)),xe=t>w0(10,7)+.4?7.5:7.08;if(q>0)seg(m,V(7+ca*7.4,y+sa*7.4,z),V(L(7+ca*7.4,xe,q),L(y+sa*7.4,y+sa*(xe-7),q),z))}m.material.opacity=.8+.12*Math.sin(t*8+i)});
 // polvo al apoyar la casa
 const Dq=TGI+TGD*.9,du=P(t,Dq,Dq+.8);dust.forEach(d=>{d.visible=du>0&&du<1;if(!d.visible)return;const r=8.4*(1+.25*Math.sqrt(du));d.position.set(Math.cos(d.userData)*r,.3+du*.5,HZ+Math.sin(d.userData)*r*.62);d.scale.set((1-du)*1.4+.01,(1-du)*.9+.01,(1-du)*1.4+.01)});
 // gente
 FY=(x,z)=>inHs(x,z)?.16:Math.abs(x)<3&&z>=4&&z<7.6?.11:0;
 PP.forEach((p,i)=>{const d=o.pe&&o.pe[i];pose(p,i,t,d,s);if(d&&/cub/.test(d[0])){p.A[1][0].rotation.set(-2.15,-.5,.25);p.A[1][1].rotation.x=-1.55;p.A[0][0].rotation.set(-1.1+.05*Math.sin(t*9),0,-.35);p.A[0][1].rotation.x=-.9;p.hd.rotation.set(.12,.28,.06)}});if(!o.nr&&!o.cal&&!o.r&&!o.f){}
 dog.visible=!!(o.dg||o.dl);dog.rotation.set(0,0,0);if(o.dl){const[x,z,r]=o.dl;dog.position.set(x,FY(x,z)-.235,z);dog.rotation.y=r;dl.forEach((l,i)=>{l.rotation.x=i%2?-1.35:1.35});tail.rotation.set(-1.9,0,.35*Math.sin(t*4));dh.rotation.set(.18+.05*Math.sin(t*11),.1*Math.sin(t*1.5),0);dh.position.set(0,.6,.42)}else if(o.dg){const[x,z,r=-.5]=o.dg;dog.position.set(x,FY(x,z),z);dog.rotation.y=r+.1*Math.sin(t);dl.forEach(l=>l.rotation.x=0);tail.rotation.set(-.6,0,.7*Math.sin(t*15));dh.rotation.set(.04*Math.sin(t*6),.2*Math.sin(t*1.5),0);dh.position.set(0,.63,.4)}
 // anteojos: de Nico al perro
 const tf=w0(11,5)-.06,fu=P(t,tf,tf+.55);aN.visible=!!o.an&&!(o.an==2&&fu>0);aD.visible=(o.an==2&&fu>=1)||o.bru==3;aF.visible=o.an==2&&fu>0&&fu<1;if(aF.visible){S.updateMatrixWorld(true);const p=V(0,0,0),q=V(0,0,0);PP[0].hd.getWorldPosition(p);dh.getWorldPosition(q);aF.position.copy(p).lerp(q,fu);aF.position.y+=1.1*4*fu*(1-fu)*.8;aF.rotation.set(-fu*6.283,HP*.9,0)}
 flame.visible=false;if(!window.NOR)R.render(S,cam);window.CUR={cam,sun,lamp,hemi,o,mc,mn,alt,HY,HZ}};
const inHs=(x,z)=>Math.abs(x)<7&&Math.abs(z)<4;
const lw=v=>rot(v,HP),ln=v=>rot(v,0);
const TG=[[w0(1,11)-.05,s0(2)-.06,'Oeste',1,V(9.6,.7,HZ)],[w0(3,8),s0(4)-.15,'Entra de costado',1,lw([0,1.9,3.2])],[w0(4,3),s0(5)-.14,'La hora de más calor',1,lw([-1.5,2.55,6.1])],[w0(5,1)+.45,w0(5,6)-.05,'Alero',0,lw([3.1,2.85,4.8])],[w0(5,9),s0(6)-.1,'Pasa por abajo',1,lw([0,2.3,4])],[w0(6,5),s0(7)-.2,'El calor ya entró',1,lw([1.1,2.05,.8])],[w0(7,7),s0(8)-.1,'Norte',2,V(0,.7,6.4)],[w0(8,11),s0(9)-.1,'Enero: sombra',2,ln([0,2.9,4.7])],[w0(9,5),s0(10)-.1,'Julio: sol adentro',3,ln([.2,1.5,2.4])],[w0(10,4),w0(10,7)-.02,'Ventana chica',0,ln([7.1,2.3,1.3])],[w0(10,7)+.3,w0(10,10)-.02,'Parasoles',2,ln([7.4,2.5,1.3])],[w0(10,11)+.15,s0(11)-.08,'O un árbol',2,V(9.7,4.1,HZ-1.6)]];
window.META=()=>({RW:[],TG:TG.map(g=>[g[0],g[1],g[2],g[3],g[4].x,g[4].y,g[4].z]),SH:SH.map(s=>[s[0],s[1]]),DUR:D0,up:999,slab:EXP.L.indexOf(plin),lago:[13.6,143,-76.4,13.6]});window.TT=t=>t;window.seek=scene;
