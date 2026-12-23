// ===== VIDEO 4: la escalera que te comio el living (ambiente x -4..4, z -3..3, frente = +z)
const s0=Sn,w0=Wd,HP=Math.PI/2;window.DUR=En(12)+2.4;const D0=DUR;HZ=0;
for(const g of[flood,floodI,rain,gH,gH1,gH2,gNu,BP,...red4,gJ,gJ2,bRed,pel])if(g)g.visible=false;for(const q of[...air,...dmp,...smell,...conf,...rip,...pipes,...flow])q.visible=false;H.visible=false;ball.visible=halo.visible=false;
const pw=(p,ax,len,at,ops,m=wall,hh=2.86)=>{ops=[...ops].sort((a,b)=>a[0]-b[0]);const piece=(a,b,y0,y1)=>{if(b-a<.02||y1-y0<.02)return;ax=='x'?box(p,b-a,y1-y0,.18,(a+b)/2,(y0+y1)/2,at,m):box(p,.18,y1-y0,b-a,at,(y0+y1)/2,(a+b)/2,m)};let q=-len/2;for(const[c,w,y0,y1]of ops){piece(q,c-w/2,.1,hh);piece(c-w/2,c+w/2,.1,y0);piece(c-w/2,c+w/2,y1,hh);q=c+w/2}piece(q,len/2,.1,hh)};
const rod=(p,a,b,r,m)=>{const A_=V(...a),B_=V(...b),d=B_.clone().sub(A_),o=cyl(p,r,r,d.length(),14,0,0,0,m);o.position.copy(A_).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(V(0,1,0),d.normalize());return o};
const F0=.15,LV_=G(S);box(LV_,8.4,.14,6.4,0,.08,0,[wc,wc,wood(5,4),wc,wc,wc]);box(LV_,8.5,1.2,6.5,0,-.57,0,0xaaa294);
// paredes (cada una es un grupo para poder esconderla o levantarla)
const wBk=G(S),wLf=G(S),wRt=G(S),wFr=G(S),bth=G(S);const cor=(g,w,d,x,z)=>box(g,w,.06,d,x,2.89,z,wt,0);
pw(wBk,'x',8.36,-3.1,[]);cor(wBk,8.4,.22,0,-3.1);pw(wLf,'z',6.02,-4.09,[[.9,2.2,.95,2.35]]);wn(wLf,'z',2.2,-4.09,.9,.98,2.32,2);cor(wLf,.22,6.04,-4.09,0);
pw(wRt,'z',6.02,4.09,[[1.4,1.8,.95,2.35]]);wn(wRt,'z',1.8,4.09,1.4,.98,2.32,2);cor(wRt,.22,6.04,4.09,0);
{const bk=brick(1,1);pw(wFr,'x',8.36,3.1,[[0,1.16,.14,2.36],[-2.5,1.7,.95,2.35],[2.5,1.7,.95,2.35]],bk);for(const x of[-2.5,2.5]){wn(wFr,'x',1.7,x,3.1,.98,2.32,2);box(wFr,1.9,.07,.32,x,.93,3.14,0xe7dfcd)}cor(wFr,8.4,.22,0,3.1);for(const x of[-.6,.6])box(wFr,.07,2.24,.24,x,1.26,3.1,ink);box(wFr,1.27,.07,.24,0,2.37,3.1,ink);box(wFr,1.9,.1,.9,0,2.62,3.6,0x8a552d);const l=sph(wFr,.09,.95,1.95,3.27,MS(0xfff4cf,'foco'));box(wFr,.1,.2,.08,.95,1.95,3.21,ink)}
const pta=G(wFr,-.565,.15,3.1);box(pta,1.12,2.16,.06,.56,1.09,0,MS(0xb8431f,'auto'));for(const y of[.55,1.25,1.8])box(pta,.8,.03,.075,.56,y,0,0x7a2c14,0);for(const s of[-1,1]){const k=sph(pta,.04,1.0,1.05,.07*s,MS(0xc9a24a,'metal'))}
{const p=tiles(3,6);box(S,1.7,.07,6.2,0,.05,6.4,p);box(S,2.3,.12,1.1,0,.07,3.75,tiles(3,2,0xcfcac0));for(const x of[-1.35,1.35]){const g=G(S,x,.02,3.9);lat(g,[[0,0],[.17,0],[.23,.36],[.19,.38],[0,.36]],0,0,0,MS(0x3b4149,'cloth'));ico(g,.38,0,.78,0,lfm[0],2);wFr.add(g)}}
// techo con el hueco de la escalera del medio
const tcho=G(S);{const h=.6,za=-2.95,zb=-.3;box(tcho,8.2,.14,3-zb,0,2.93,(3+zb)/2,wt);for(const s of[-1,1])box(tcho,4.1-h,.14,zb+3.05,s*(h+4.1)/2,2.93,(zb-3.05)/2,wt)}
// bano
{const bh=2.6;box(bth,2,.03,2.1,2.95,F0+.012,-1.95,(()=>{const m=tiles(4,4,0x9fd4e6);m.userData.k='azulejo';return m})(),0);wl(bth,2.1,.12,2.95,-.88,bh);wl(bth,.12,.55,1.94,-1.18,bh);wl(bth,.12,.75,1.94,-2.66,bh);wl(bth,.12,.86,1.94,-1.87,.62,2.1);const d=G(bth,1.94,F0,-1.45);const q=box(d,.05,1.94,.8,0,.98,-.4,0xf3efe4);d.rotation.y=-1.25;box(bth,.42,.4,.55,3.4,.36,-2.3,0xffffff);box(bth,.45,.5,.18,3.4,.66,-2.66,0xffffff);box(bth,.55,.14,.42,2.4,.86,-2.72,0xffffff);cyl(bth,.03,.03,.7,10,2.4,.5,-2.75,0x8d9499);box(bth,.5,.62,.03,2.4,1.55,-2.98,MS(0x9fc4d4,'vidrio2'))}
// ---- escaleras: alzada .1725, pedada .27, 16 escalones
const RI=.1725,PE=.27,AN=1.0,mSt=MS(0xb8732f,'maderaL'),mRs=MS(0xf0ebe0,'cloth'),mMt=MS(0x23272d,'metalN');
const esc=(runs,lds=[])=>{const g=G(S),st=[];for(const r of runs){const q=G(g,r.x,F0+r.n0*RI,r.z);q.rotation.y=r.r;for(let i=0;i<r.n;i++){const s=G(q,0,(i+1)*RI,-(i+.5)*PE);s.userData.y=(i+1)*RI;s.userData.k=r.n0+i;box(s,AN,.05,PE+.035,0,-.025,.015,mSt);box(s,AN-.06,RI-.05,.03,0,-.05-(RI-.05)/2,PE/2-.02,mRs);st.push(s)}const L_=Math.hypot(r.n*PE,r.n*RI),an=Math.atan2(RI,PE);r.st=[];for(const x of[-AN/2,AN/2]){const o=box(q,.045,.2,L_,x,r.n*RI/2-.03,-r.n*PE/2,mMt);o.rotation.x=an;r.st.push(o)}for(const x of(r.b||[AN/2])){for(let i=0;i<r.n;i+=2)r.st.push(rod(q,[x,(i+1)*RI,-(i+.5)*PE],[x,(i+1)*RI+.88,-(i+.5)*PE],.014,mMt));r.st.push(rod(q,[x,RI+.88,-.5*PE],[x,r.n*RI+.88,-(r.n-.5)*PE],.024,mSt))}r.k1=r.n0+r.n}
 for(const l of lds){const s=G(g,l.x,F0+l.n*RI,l.z);s.userData.y=s.position.y;s.userData.k=l.n-1;s.userData.l=1;box(s,l.w,.06,l.d,0,-.03,0,mSt);box(s,l.w-.04,.14,l.d-.04,0,-.13,0,mMt);for(const[a,b]of l.p||[])box(s,.07,l.n*RI-.2,.07,a,-l.n*RI/2-.1,b,mMt);st.push(s)}
 return{g,st,runs}};
// animacion: f(k) da 0..1 para el escalon k
const eA=(e,on,f)=>{e.g.visible=on;if(!on)return;e.st.forEach(s=>{const q=f(s.userData.k);s.visible=q>.01;s.scale.setScalar(Math.max(.01,q));s.position.y=s.userData.y+(1-Math.min(1,q))*.9});e.runs.forEach(r=>r.st.forEach(o=>o.visible=f(r.k1-1)>.8))};
const E0=esc([{x:0,z:1.75,r:0,n:16,n0:0,b:[-AN/2,AN/2]}]),
 E1=esc([{x:1.55,z:-2.48,r:HP,n:16,n0:0,b:[-AN/2]}]),
 E2=esc([{x:-3.47,z:.3,r:0,n:8,n0:0,b:[AN/2]},{x:-2.95,z:-2.47,r:-HP,n:7,n0:9,b:[AN/2]}],[{x:-3.47,z:-2.43,w:1.04,d:1.12,n:9}]),
 E3=esc([{x:-3.47,z:.3,r:0,n:8,n0:0,b:[]},{x:-2.39,z:-1.88,r:Math.PI,n:7,n0:9,b:[-AN/2,AN/2]}],[{x:-2.93,z:-2.43,w:2.12,d:1.12,n:9,p:[[1,.5]]}]);
// placares bajo la recta: sube hacia -x
const PLC=G(S);const plc=[];{for(let i=0;i<5;i++){const x1=-.05-i*.62,y=(1.55-(x1))/PE*RI-.34,g=G(PLC,x1-.31,F0,-2.42);const hh=Math.min(2.42,y);box(g,.6,hh,.9,0,hh/2,0,0xf3efe4);box(g,.56,hh-.08,.03,0,hh/2,.465,0xd9b98a);box(g,.03,.18,.03,.2,Math.min(1.05,hh*.55),.495,mMt);plc.push(g)}}
// ---- muebles
const SO=G(S);{box(SO,2.4,.42,1,0,.3,0,blu);box(SO,2.4,.8,.28,0,.62,-.46,blu);for(const x of[-1.15,1.15])box(SO,.24,.62,1.02,x,.4,0,blu);for(const x of[-.52,.52])box(SO,.98,.17,.82,x,.57,.06,0x3f7594);for(const[x,c]of[[-.8,0xe6b84c],[.82,0xd9603b]]){const q=box(SO,.4,.38,.14,x,.83,-.2,c);q.rotation.x=-.25}}
const TV=G(S);box(TV,1.5,.86,.06,0,0,0,ink);const scr=box(TV,1.42,.78,.012,0,0,.034,B(0x9fd0e8),0);const rk=G(S);box(rk,1.9,.36,.4,0,.2,0,0x9c6230);for(const x of[-.48,.48])box(rk,.88,.28,.03,x,.2,.2,0xb8732f);
const MR=G(S);box(MR,1.2,.08,.62,0,.38,0,0x9c6230);for(const x of[-.5,.5])box(MR,.08,.34,.5,x,.18,0,0x6b4020);box(MR,.32,.04,.22,-.25,.44,0,0x3a7ca5);cyl(MR,.05,.042,.1,14,.25,.47,.05,MS(0xf2ede0,'cloth'));
const AL=G(S);box(AL,2.6,.025,2.2,0,.0,0,0xa8432f,0);
const LP=G(S);cyl(LP,.15,.17,.04,20,0,.02,0,ink);cyl(LP,.016,.016,1.45,10,0,.75,0,ink);cyl(LP,.15,.24,.28,24,0,1.55,0,MS(0xfbf3dd,'pantalla'));
const PLt=G(S);lat(PLt,[[0,0],[.15,0],[.21,.32],[.17,.34],[0,.32]],0,0,0,MS(0xc8693d,'cloth'));ico(PLt,.34,0,.7,0,lfm[0],2);ico(PLt,.24,.12,1.0,.05,lfm[1],2);
const CU_=G(S);box(CU_,1.1,.8,.04,0,0,0,0xf3efe4);box(CU_,1.0,.7,.045,0,0,.005,0x2c4f7a);box(CU_,.4,.4,.05,-.12,0,.008,0xe6a92c);
const LAYO={a:{so:[-2.95,.1,HP],tv:[2.95,1.62,-.78,0],rk:null,mr:[-1.55,.1,HP],al:[-2.1,.1],lp:[-3.6,-1.75],pl:[3.55,2.5],cu:[-3.97,1.7,-1.6,HP]},b:{so:[1.35,.7,-HP],tv:[-3.93,1.5,.7,HP],rk:[-3.72,.7,HP],mr:[-.45,.7,HP],al:[-.2,.7],lp:[1.75,2.45],pl:[-3.5,2.5],cu:[3.0,1.62,-.79,0]}};
const poner=(L_,q)=>{const f=(g,p,y,r,i)=>{const k=q(i);g.visible=!!p&&k>.01;if(!g.visible)return;g.position.set(p[0],y,p[1]);g.rotation.y=r||0;g.scale.setScalar(Math.max(.01,k))};f(AL,L_.al,F0+.02,L_===LAYO.b?HP:HP,0);f(SO,L_.so,F0,L_.so[2],1);f(MR,L_.mr,F0+.02,L_.mr[2],2);f(LP,L_.lp,F0,0,3);f(PLt,L_.pl,F0,0,4);f(rk,L_.rk,F0,L_.rk&&L_.rk[2],3);const g=(o,p,i)=>{const k=q(i);o.visible=k>.01;o.position.set(p[0],p[1],p[2]);o.rotation.y=p[3];o.scale.setScalar(Math.max(.01,k))};g(TV,L_.tv,4);g(CU_,L_.cu,5)};
const PS=pl(0,0,1,1,0xe0392c,.5);PS.position.y=F0+.03;PS.scale.set(1.35,4.7,1);
// ===== planos
const SH=[],A=(a,b,c0,c1,l0,l1,o={})=>SH.push([a,b,c0,c1,l0,l1,{m:'dia',...o}]);
A(0,w0(0,13)-.12,[.55,1.95,9.6],[.42,1.85,7.0],[0,1.4,2],[.02,1.35,1],{fr:1,te:1,l:'a',e:0,f:44,ex:.25,ent:1});
A(w0(0,13)-.12,s0(1)-.08,[5.6,8.2,10.4],[4.8,7.2,9.4],[-.1,.5,.2],[-.1,.5,.2],{l:'a',e:0,ps:1,sus:1});
A(s0(1)-.08,s0(2)-.08,[-1.5,1.85,8.0],[-1.55,1.75,7.2],[-1.62,1.1,0],[-1.62,1.1,0],{l:'a',e:0,f:42,ni:1});
A(s0(2)-.08,w0(2,9)-.08,[.5,4.6,15.2],[.45,4.3,14.2],[.05,1.0,-.2],[.05,1.0,-.2],{l:'a',e:0,ni:2,f:46});
A(w0(2,9)-.08,s0(3)-.08,[.85,1.95,2.3],[.8,1.9,1.8],[2.45,1.3,-1.1],[2.4,1.3,-1.15],{l:'a',e:0,f:60});
A(s0(3)-.08,s0(4)-.08,[3.6,7.6,13.2],[3.2,7,12.4],[-.85,.7,.1],[-.85,.8,0],{l:'a',e:0,cae:1,ni:3});
A(s0(4)-.08,s0(5)-.08,[-9,3.4,4.6],[-8.6,3.6,4],[0,1.35,-.35],[0,1.5,-.4],{f:42,l:'n',e:0,cnt:1,nl:1});
A(s0(5)-.08,w0(5,7)-.08,[-9.2,3.6,2.6],[-8.8,3.3,2.2],[0,1.25,-.35],[0,1.25,-.35],{f:42,l:'n',e:0,ct:1,nl:1});
A(w0(5,7)-.08,s0(6)-.08,[1.1,1.8,8.2],[.9,1.65,7.4],[-.3,1.2,1],[-.3,1.2,1],{l:'n',e:0,mata:1,f:40});
A(s0(6)-.08,s0(7)-.08,[1.2,6.6,10.6],[.8,6.0,9.8],[0,.6,-.2],[0,.6,-.2],{l:'n',e:0,sube:1});
A(s0(7)-.08,s0(8)-.08,[1.4,4.6,12],[.8,4.0,11],[-.6,1.25,-2],[-.6,1.25,-2],{l:'n',e:1});
A(s0(8)-.08,s0(9)-.08,[2.9,6.2,8],[2.3,5.6,7.4],[-2.1,1.35,-1.5],[-2.1,1.35,-1.5],{l:'n',e:2});
A(s0(9)-.08,s0(10)-.08,[2.6,6.0,7.6],[3.2,5.3,6.6],[-2.6,1.25,-1.2],[-2.6,1.25,-1.2],{l:'n',e:3});
A(s0(10)-.08,s0(11)-.08,[6.6,9,14],[5.2,8,13.2],[-.2,.9,-.2],[-.2,.9,-.2],{l:'b',plan:1});
A(s0(11)-.08,s0(12)-.08,[-3.3,2.3,6.6],[-2.9,2.1,6.0],[.75,1.05,.3],[.75,1.05,.3],{l:'b',e:1,pc:1,los:1,f:44,ex:.1});
A(s0(12)-.08,999,[.0,1.7,8.0],[.0,1.62,6.0],[0,1.5,2],[0,1.8,0],{fr:1,te:2,l:'b',e:1,pc:1,sal:1,f:42,ex:.3});
FY=(x,z)=>Math.abs(x)<4.2&&Math.abs(z)<3.2?F0+.01:Math.abs(x)<1.2&&z<4.3?.13:.08;
const tF=w0(3,7)-.12;
const scene=t=>{const s=SH.find(x=>t<x[1])||SH[SH.length-1],o=s[6],end=Math.min(s[1],D0),kk=P(t,s[0],end),k=1-(1-kk)**1.8,u=t-s[0];PO=[0,0];HY=0;window.HX=0;
 cam.fov=o.f||40;cam.updateProjectionMatrix();cam.position.copy(V(...s[2]).lerp(V(...s[3]),k));cam.lookAt(V(...s[4]).lerp(V(...s[5]),k));cam.updateMatrixWorld();
 const a=MO[o.m],mc=i=>C(a[i]),mn=i=>a[i];hemi.intensity=mn(2);hemi.color.copy(mc(3));sun.intensity=mn(4);sun.color.copy(mc(5));grass.color.copy(mc(6));lamp.intensity=0;$('g').style.background=`linear-gradient(#${mc(1).getHexString()},#${mc(0).getHexString()})`;
 const sd_=o.nl?[-.7,1.05,.5]:[.5,1.15,.62];sun.position.set(sd_[0]*50,sd_[1]*50,sd_[2]*50);sun.target.position.set(0,0,0);
 NBs.forEach(n=>n.visible=!n.userData.no&&Math.hypot(n.position.x-cam.position.x,n.position.z-cam.position.z)>8);
 // paredes
 const pr=o.plan?i=>E(P(t,w0(10,11)-.1+i*.17,w0(10,11)+.35+i*.17)):()=>1,sw=(g,on,i)=>{const q=pr(i);g.visible=on&&q>.01;g.scale.y=Math.max(.01,q)};sw(wBk,true,0);sw(wLf,!o.nl,1);sw(bth,true,2);sw(wRt,cam.position.x<3.4,3);sw(wFr,!!o.fr,0);tcho.visible=o.te==1;
 pta.rotation.y=o.ent?1.75*E(P(t,w0(0,1)-.05,w0(0,2)+.4)):o.sal?1.75*E(P(t,w0(12,6)-.1,w0(12,7)+.35)):0;
 // escaleras
 [E0,E1,E2,E3].forEach(e=>{e.g.visible=false;e.g.position.set(0,0,0);e.g.rotation.set(0,0,0)});PS.visible=false;const ent=(ta,dt=.055)=>k=>back(P(t,ta+k*dt,ta+k*dt+.3));
 if(o.e===0){let f=()=>1,y=0,on=true;if(o.cae){on=t>=tF;y=9*drop(t,tF,.6)}if(o.cnt){const a0=w0(4,1),dt=(w0(4,7)+.35-a0)/16;f=ent(a0,dt)}if(o.sube){const q=P(t,w0(6,3)-.05,w0(6,3)+.75);y=9*q*q*q;on=q<1;E0.g.rotation.y=.5*q*q}eA(E0,on,f);E0.g.position.y=y}
 if(o.e===1)eA(E1,true,o.pc?()=>1:ent(s0(7)+.1));if(o.e===2)eA(E2,true,ent(s0(8)+.1));if(o.e===3)eA(E3,true,ent(s0(9)+.1));
 const tp=w0(10,8)-.12;if(o.plan){const q=P(t,w0(10,7)-.25,w0(10,7)+.25);if(q<1){eA(E0,true,()=>1);E0.g.position.y=9*q*q*q;E0.g.rotation.z=q?0:.012*Math.sin(t*38)*P(t,w0(10,2),w0(10,2)+.3);PS.visible=q<=0;PS.material.color.set(0xe0392c)}if(t>=tp){eA(E1,true,()=>1);E1.g.position.y=9*drop(t,tp,.6)}}
 if(o.ps){PS.visible=true;PS.material.opacity=.45+.15*Math.sin(t*7)}
 plc.forEach((g,i)=>{const q=o.pc?1:o.e===1?back(P(t,w0(7,7)+i*.12,w0(7,7)+.35+i*.12)):o.plan?back(P(t,tp+.7+i*.06,tp+1+i*.06)):0;g.visible=q>.01;g.scale.y=Math.max(.01,q)});
 // muebles
 const fq=o.plan?i=>back(P(t,w0(10,13)-.05+i*.11,w0(10,13)+.3+i*.11)):o.l=='n'?()=>0:()=>1;poner(LAYO[o.l=='n'?'a':o.l],fq);if(o.mata){const q=back(P(t,w0(5,13)-.35,w0(5,13)));PLt.visible=q>.01;PLt.position.set(.0,F0,2.15);PLt.scale.setScalar(Math.max(.01,q)*.9)}
 scr.material.color.set([0x9fd0e8,0xbfe0c8,0xe8c8a8,0xa8b8e8][Math.floor(t*2.3)%4]);
 // cota
 cota.g.visible=!!o.ct;if(o.ct){const kq=E(P(t,w0(5,1),w0(5,3)));setC(V(-.78,F0+.12,1.75),V(-.78,F0+.12,1.75-15*PE),kq);[cota.a,cota.b,cota.c].forEach(m=>m.visible=true)}
 // polvo
 const Dq=o.cae?tF+.22:o.plan?tp+.22:1e9,du=P(t,Dq,Dq+.8);dust.forEach(d=>{d.visible=du>0&&du<1;if(!d.visible)return;const r=1+.35*Math.sqrt(du),b=d.userData,h=o.plan;d.position.set((h?-.6:0)+Math.cos(b)*(h?2.6:.9)*r,.35+du*.4,(h?-2.2:-.3)+Math.sin(b)*(h?.9:2.5)*r);d.scale.set((1-du)*.8+.01,(1-du)*.6+.01,(1-du)*.8+.01)});
 // gente
 PP.forEach((p,i)=>{let d=null;const sa=i?.45:-.4;
  if(i==1){if(o.ent)d=['walk',-.2,5.3,0,-.1,2.75];if(o.sus)d=['sus',.0,2.35,Math.PI];if(o.mata)d=['stand',-.95,2.35,.7];if(o.cae)d=['sit',-2.78,-.4,HP]}
  if(i==0){if(o.ent||o.sus)d=['sit',-2.78,.45,HP];if(o.ni)d=['sit',-2.78,.15,HP];if(o.cae)d=['sit',-2.78,.55,HP]}
  if(i<2&&(o.los||(o.plan&&t>w0(10,14)+.35)))d=['sit joy',1.18,.7+(i?.5:-.5),-HP];if(i<2&&o.sal)d=['stand',i?.43:-.43,1.75,0];
  const ss=o.ent&&i==1?[.9,w0(0,13)+.05]:s;pose(p,i,t,d,ss);if(!d)return;
  if(d[0]=='sus'){p.b.rotation.x=-.22;p.A[0][0].rotation.set(-1.7,0,-.5);p.A[1][0].rotation.set(-1.7,0,.5);p.A[0][1].rotation.x=p.A[1][1].rotation.x=-.9;p.hd.rotation.set(-.15,.1*Math.sin(t*18),0)}
  if(o.ni==1){p.hd.rotation.set(.12,-.0,.0);if(t>w0(1,6))p.hd.rotation.y=-.75*E(P(t,w0(1,6)+.15,w0(1,6)+.45))}
  if(o.ni==2){const q=E(P(u,.3,.9));p.b.rotation.set(.12*q,0,.0);p.b.rotation.x=.3*q;p.b.rotation.z=.42*q*(1+.08*Math.sin(t*4));p.hd.rotation.set(-.1,.55*q,.1)}
  if(o.ni==3&&t>tF+.2){const q=Math.exp(-(t-tF-.2)*2);p.g.position.y+=.45*Math.abs(Math.sin((t-tF-.2)*7))*q;p.A[0][0].rotation.set(-2.6,0,-.3);p.A[1][0].rotation.set(-2.6,0,.3);p.hd.rotation.set(-.2,0,0)}
  if(o.mata){p.A[1][0].rotation.set(-1.1,0,-.35);p.A[1][1].rotation.x=-.25;p.hd.rotation.set(.05,.5*Math.sin(t*1.8),.08)}
  if(o.sal){const q=E(P(t,w0(12,7),w0(12,7)+.4)),a=p.A[i];a[0].rotation.set(-2.5*q-.12,0,(i?1:-1)*(.3+.25*Math.sin(t*9+i)*q));p.mo.scale.set(1.5,1+1.2*q,1)}});
 dog.visible=!!(o.los||o.sal||o.cae);if(dog.visible){const[x,z,r]=o.cae?[1.7,1.9,-1.2]:o.sal?[.0,2.35,.1]:[.1,2.35,-.5];dog.position.set(x,F0+.01,z);dog.rotation.set(0,r+.1*Math.sin(t),0);dl.forEach(l=>l.rotation.x=0);tail.rotation.set(-.6,0,.7*Math.sin(t*15));dh.rotation.set(.04*Math.sin(t*6),.2*Math.sin(t*1.5),0);dh.position.set(0,.63,.4);if(o.cae&&t>tF+.2)dog.position.y+=.3*Math.abs(Math.sin((t-tF-.2)*7))*Math.exp(-(t-tF-.2)*2)}
 if(!window.NOR)R.render(S,cam);window.CUR={cam,sun,lamp,hemi,o,mc,mn,HY,HZ}};
const TG=[[w0(0,16)-.05,s0(1)-.12,'En el medio',1,V(0,2.2,-.6)],[w0(1,6)-.05,s0(2)-.12,'La vista',1,V(-.5,1.35,.3)],[w0(2,2),w0(2,9)-.14,'La tele',1,V(2.95,2.1,-.8)],[w0(2,11)-.1,s0(3)-.12,'Pared del baño',1,V(3.1,2.2,-.8)],[w0(4,7),s0(5)-.12,'16 escalones',0,V(0,3.0,-2.3)],[w0(5,5)-.05,w0(5,7)-.14,'4 m',0,V(-.78,.35,-.3)],[w0(7,1),w0(7,7)-.05,'Recta',2,V(-.6,1.9,-2.2)],[w0(7,8)+.1,s0(8)-.12,'Placares',2,V(-1.6,1.3,-1.95)],[w0(8,2),s0(9)-.12,'En L',2,V(-3.4,1.9,-2.4)],[w0(9,3),w0(9,10)+.1,'Ida y vuelta',2,V(-2.9,1.9,-2.3)],[w0(9,14)-.1,s0(10)-.12,'Más corta',2,V(-2.4,2.7,-.2)],[w0(10,8)+.4,w0(10,11)-.05,'Primero',2,V(-.4,2.0,-2.2)]];
window.META=()=>({RW:[],TG:TG.map(g=>[g[0],g[1],g[2],g[3],g[4].x,g[4].y,g[4].z]),SH:SH.map(s=>[s[0],s[1]]),DUR:D0,up:999,slab:EXP.L.indexOf(plin),luces:[[-2,2.4,1,34],[1.6,2.4,1.2,34],[-1.6,2.4,-1.4,16],[2.9,2.3,-1.9,18]]});window.TT=t=>t;window.seek=scene;
