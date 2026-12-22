import * as T from 'three';
const W=720,H=1280,R=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});
R.setPixelRatio(devicePixelRatio);R.setSize(W,H);R.setClearColor(0,0);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const $=i=>document.getElementById(i);$('g').appendChild(R.domElement);
const S=new T.Scene(),cam=new T.PerspectiveCamera(38,W/H,.1,400);S.fog=new T.Fog(0xffffff,45,130);
const C=h=>new T.Color(h),M=(c,o={})=>new T.MeshLambertMaterial({color:c,flatShading:true,...o}),B=(c,o={})=>new T.MeshBasicMaterial({color:c,...o});
const box=(p,w,h,d,x,y,z,m,sh=1)=>{const o=new T.Mesh(new T.BoxGeometry(w,h,d),m.isMaterial?m:M(m));o.position.set(x,y,z);o.castShadow=!!sh;o.receiveShadow=true;p.add(o);return o};
const ico=(p,r,x,y,z,m)=>{const o=new T.Mesh(new T.IcosahedronGeometry(r,0),m.isMaterial?m:M(m));o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,b)=>cl((t-a)/(b-a)),E=x=>x*x*(3-2*x),L=(a,b,k)=>a+(b-a)*k,V=(x,y,z)=>new T.Vector3(x,y,z),mix=(a,b,k)=>C(a).lerp(C(b),k);
const back=x=>{x=cl(x);const c=1.7;return x<=0?0:1+(c+1)*(x-1)**3+c*(x-1)**2};
let sd=7;const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
const hemi=new T.HemisphereLight(0xffffff,0xa9b080,1.5);S.add(hemi);
const sun=new T.DirectionalLight(0xffffff,2.6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-17,right:17,top:17,bottom:-17,near:1,far:90});sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;S.add(sun,sun.target);
const lamp=new T.PointLight(0xffb45e,0,15,1.3);lamp.position.set(0,2.7,-.5);S.add(lamp);
// ---- terreno: a la izquierda del corte va macizo, con la tierra a la vista
const strips=new T.Group();S.add(strips);const CX=5.25,grass=M(0x7fae45),soil=M(0x8a5a38),soil2=M(0x74482b);
const G1=new T.Mesh(new T.BoxGeometry(130,16,260),[soil,soil,grass,soil,soil,soil]);G1.position.set(CX-65,-8,0);G1.receiveShadow=true;S.add(G1);
const G2=new T.Mesh(new T.PlaneGeometry(130,260),grass);G2.rotation.x=-Math.PI/2;G2.position.set(CX+65,0,0);G2.receiveShadow=true;S.add(G2);
box(strips,.04,16,260,CX+.01,-9.7,0,soil2,0);box(strips,.05,16,260,CX+.01,-12,0,0x5f3a22,0);box(strips,.06,.28,260,CX,-.14,0,0x5d7f33,0);
const cutOnly=new T.Group();S.add(cutOnly);
for(let i=0;i<46;i++){const o=ico(cutOnly,.08+rnd()*.2,CX+.02,-.6-rnd()*7,-9+rnd()*22,rnd()<.5?0xb9a48a:0x9c8468);o.scale.set(.3,.7,1.2);o.castShadow=false}
for(const z of[-3.4,3.4])box(house0(),.3,1.1,.7,5.17,-.55,z,0xb7b3aa,0);function house0(){return cutOnly}
box(S,10.4,.1,3.2,0,.05,5.1,0xd8d2c4,0);for(let i=0;i<5;i++)box(S,1.3,.07,.8,0,.035,7.6+i*1.25,0xcfc8b8,0);
const mkGrass=side=>{const n=side?1500:3800,m=new T.InstancedMesh(new T.ConeGeometry(.045,.26,3),grass,n),o=new T.Object3D();let k=0;while(k<n){const x=side?CX+.2+rnd()*16:CX-rnd()*24,z=-12+rnd()*32;if(Math.abs(x)<5.4&&z>-3.8&&z<6.9)continue;o.position.set(x,.1,z);o.rotation.set((rnd()-.5)*.5,rnd()*6,(rnd()-.5)*.5);o.scale.setScalar(.6+rnd()*.8);o.updateMatrix();m.setMatrixAt(k++,o.matrix)}m.receiveShadow=true;S.add(m);return m};
mkGrass(0);const gR=mkGrass(1);
const flower=M(0xf2c84b),flower2=M(0xe8706a);for(let i=0;i<40;i++){const x=-13+rnd()*18,z=7.4+rnd()*8;if(Math.abs(x)<1)continue;ico(S,.09,x,.24,z,rnd()<.5?flower:flower2)}
const greens=[];const tree=(x,z,s,c=0x4d7d33)=>{const t=new T.Group();box(t,.35,2,.35,0,1,0,0x6b4a2e);const m=M(c);greens.push([m,c]);for(const[a,b,d,r]of[[0,3,0,1.5],[.8,2.5,.3,1],[-.7,2.7,-.4,1.1]])ico(t,r,a,b,d,m);t.position.set(x,0,z);t.scale.setScalar(s);S.add(t);return t};
const backs=[];[[-10,-3,1.3],[-13,4,1],[-7.5,-9,1.5],[2,-11,1.7],[-14,-12,1.6,0x5d8c3a],[7,-14,1.3],[-10.5,10,.8,0x5d8c3a]].forEach(a=>{const q=tree(...a);if(a[1]<-5)backs.push(q)});const tR=tree(14,-10,1.4);
const neigh=(x,z,c)=>{const g=new T.Group();box(g,8,3,6,x,1.5,z,c);box(g,8.8,.35,6.8,x,3.15,z,0x6e5442);for(const s of[-1.8,1.8])box(g,1.4,1.2,.1,x+s,1.6,z+3.03,0x4a7da0);S.add(g);return g};
neigh(-19,-15,0xe2dccd);neigh(-4,-24,0xd6cbb8);const nR=neigh(15,-24,0xe2dccd);
const hedge=M(0x44702f);greens.push([hedge,0x44702f]);for(let i=0;i<9;i++)backs.push(box(S,2.8,1.3+.2*rnd(),.9,-20+i*2.9,.7,-7.6,hedge));
// ---- casa (frente = +z)
const wall=0xf0ebe0,h=new T.Group();S.add(h);
box(h,10.4,.27,7,0,.135,0,0xc9a878);box(h,10.41,.09,7.02,0,.05,0,0xb7b3aa);
const bS=[box(h,3.2,3.2,.2,-3.6,1.8,-3.4,wall),box(h,3.2,3.2,.2,3.6,1.8,-3.4,wall),box(h,4,.8,.2,0,.6,-3.4,wall),box(h,4,.65,.2,0,3.08,-3.4,wall)],bPlug=box(h,4,1.76,.18,0,1.88,-3.4,wall);
const bw=new T.Group();h.add(bw);for(const x of[-2,0,2])box(bw,.1,1.76,.16,x,1.88,-3.4,0x23262b);for(const y of[1.03,2.73])box(bw,4,.1,.16,0,y,-3.4,0x23262b);
const glass=new T.MeshLambertMaterial({color:0x9fd8ea,transparent:true,opacity:.25,depthWrite:false});
const bL=box(bw,1.9,1.66,.05,-1,1.88,-3.4,glass,0);
box(h,.2,3.2,7,-5.1,1.8,0,wall);const wr=box(h,.2,3.2,7,5.1,1.8,0,wall);
box(h,1.7,3.2,.2,-4.35,1.8,3.4,wall);const fr=box(h,1.7,3.2,.2,4.35,1.8,3.4,wall);box(h,7,.45,.2,0,3.17,3.4,wall);
const roofM=M(0xf7f3ea),roof=box(h,11,.3,7.4,0,3.55,0,roofM);
const insM=M(0xffffff),ins=new T.Group();h.add(ins);box(ins,10.8,.42,7.2,0,0,0,insM);for(let i=0;i<150;i++){const o=ico(ins,.06,-5.3+rnd()*10.6,.2,-3.5+rnd()*7,0xe4ebf0);o.castShadow=false}for(let i=0;i<40;i++){const o=ico(ins,.06,5.38,-.15+rnd()*.3,-3.5+rnd()*7,0xdbe4ea);o.castShadow=false}for(let i=0;i<50;i++){const o=ico(ins,.06,-5.3+rnd()*10.6,-.15+rnd()*.3,3.58,0xdbe4ea);o.castShadow=false}
const solid=box(h,7,2.75,.18,0,1.6,3.4,wall),win=new T.Group();h.add(win);
box(win,7,2.7,.05,0,1.6,3.4,glass,0);for(const x of[-3.45,-1.15,1.15,3.45])box(win,.1,2.7,.14,x,1.6,3.4,0x23262b);for(const y of[.3,2.92])box(win,7,.1,.14,0,y,3.4,0x23262b);
const eave=box(h,8.6,.18,1,0,3.12,4,0x8a5a34);
// interior
const rug=box(h,5,.04,3.4,0,.29,1.5,0xb4553f,0);const sg=new T.Group();sg.position.z=1.7;h.add(sg);const so=0x35627a;
box(sg,3.2,.5,1.1,0,.55,-1.5,so);box(sg,3.2,.9,.3,0,.95,-2.05,so);for(const x of[-1.65,1.65])box(sg,.3,.75,1.1,x,.7,-1.5,so);
box(h,1.6,.12,.7,-.4,.7,2.1,0x8a5a34);for(const x of[-1.1,.3])box(h,.1,.42,.5,x,.47,2.1,0x5f3d22);box(h,.16,.2,.16,-.6,.86,2.1,0xf4f1e8);box(h,.16,.2,.16,0,.86,2.1,0xf4f1e8);
const pot=(x,z)=>{box(h,.5,.5,.5,x,.52,z,0xc86b3f);const g=new T.Group();g.position.set(x,.8,z);for(const[a,b,c,r]of[[0,.5,0,.5],[.3,.9,.1,.35],[-.25,.85,-.1,.38]])ico(g,r,a,b,c,0x3f7a3a);h.add(g);return g};const p1=pot(-3.9,-2.4),p2=pot(-4,2.3);
box(h,.06,1,1.5,-4.97,2,.6,0xe0a030,0);box(h,.07,.8,1.3,-4.95,2,.6,0xf3e3bd,0);
const ac=new T.Group();ac.position.set(-4.82,2.85,-1.7);h.add(ac);box(ac,.34,.46,1.5,0,0,0,0xffffff);box(ac,.03,.06,1.3,.18,-.14,0,0x9aa3a8,0);const led=box(ac,.03,.06,.06,.18,.08,.6,B(0x555555),0);
box(h,1.3,1.5,.5,-3.6,1,-3,0x8a5a34);for(let i=0;i<3;i++)box(h,1.1,.08,.1,-3.6,.6+i*.45,-2.73,0x5f3d22,0);
// gente
const person=(x,z,col,hair,lg)=>{const g=new T.Group(),skin=M(0xe8b088),cm=M(col);box(g,.62,.8,.36,0,.95,0,cm);const hd=new T.Group();hd.position.y=1.64;g.add(hd);box(hd,.44,.48,.42,0,0,0,skin);box(hd,.5,.18,.48,0,.28,-.03,hair);if(lg)box(hd,.5,.6,.14,0,.02,-.2,hair);for(const s of[-.1,.1])box(hd,.06,.09,.02,s,.04,.22,0x1a1a1a,0);const mo=box(hd,.16,.04,.02,0,-.12,.22,0x7a2a22,0);
 const arm=s=>{const a=new T.Group();a.position.set(s*.41,1.3,0);box(a,.17,.62,.2,0,-.27,0,cm);box(a,.16,.18,.18,0,-.65,0,skin);g.add(a);return a};const al=arm(-1),ar=arm(1);for(const s of[-.17,.17]){box(g,.25,.25,.8,s,.52,.32,0x2c3850);box(g,.24,.6,.25,s,.2,.66,0x2c3850);box(g,.25,.14,.4,s,-.08,.74,0xf2f2f2)}
 g.position.set(x,.34,z);g.scale.setScalar(.88);h.add(g);const dr=[];for(let i=0;i<5;i++){const d=new T.Mesh(new T.OctahedronGeometry(.075,0),B(0x6fd0ff));g.add(d);dr.push(d)}
 const bl=box(g,.8,.5,.95,0,.72,.32,0xc0504d);return{g,hd,al,ar,skin,dr,mo,bl}};
const ps=[person(-.75,.35,0xe9b52c,0x3a2415,0),person(.75,.35,0x3fa06a,0x5b2f1a,1)];
const dog=new T.Group();dog.position.set(2.7,.31,2);h.add(dog);const dm=0xb9793f;box(dog,.42,.36,.85,0,.42,0,dm);const dh=new T.Group();dh.position.set(0,.72,.5);dog.add(dh);box(dh,.36,.34,.36,0,0,0,dm);box(dh,.2,.16,.22,0,-.06,.26,0xe0b07a);box(dh,.08,.07,.05,0,-.01,.38,0x1a1a1a);for(const s of[-1,1]){box(dh,.1,.22,.12,s*.2,.08,-.05,0x7a4a22);box(dh,.05,.06,.02,s*.09,.05,.185,0x1a1a1a,0)}const tg=box(dh,.09,.17,.03,0,-.2,.33,0xf07a88,0);for(const x of[-.14,.14])for(const z of[-.3,.3])box(dog,.12,.3,.12,x,.13,z,dm);const tail=new T.Group();tail.position.set(0,.55,-.42);dog.add(tail);box(tail,.09,.4,.09,0,.18,0,dm);
// arbol del oeste (caducifolio): +x
const wt=new T.Group();wt.position.set(9.2,0,.2);S.add(wt);const bark=M(0x6b4a2e);const br=(x,y,z,l,rx,rz,w=.16)=>{const g=new T.Group();g.position.set(x,y,z);g.rotation.set(rx,0,rz);box(g,w,l,w,0,l/2,0,bark);wt.add(g)};
box(wt,.42,2.4,.42,0,1.2,0,bark);[[0,2.2,0,2,0,.6],[0,2.2,0,2,0,-.6],[0,2.3,0,2,.65,0],[0,2.3,0,2,-.65,0],[0,2.3,0,2.4,.1,.1],[-.7,3.2,0,1.2,.5,.9,.1],[.7,3.2,0,1.2,-.5,-.9,.1],[0,3.3,.7,1.2,1,.4,.1],[0,3.3,-.7,1.2,-1,-.4,.1]].forEach(a=>br(...a));
const lvM=M(0x5c9a3c),lvs=[];for(let i=0;i<17;i++){const a=i*2.4,r=i<3?.4:1.5;lvs.push(ico(wt,.75+rnd()*.35,Math.cos(a)*r,3.3+rnd()*1.7,Math.sin(a)*r,lvM))}
const fall=[];for(let i=0;i<60;i++){const o=new T.Mesh(new T.PlaneGeometry(.2,.15),M([0xd98a2b,0xc4552a,0xe0b23c][i%3],{side:T.DoubleSide}));o.userData=[-2+rnd()*4,3+rnd()*2.3,-2+rnd()*4,rnd()*.5,rnd()*6];o.castShadow=true;wt.add(o);fall.push(o)}
// sol + rayos (paralelos, con el angulo real)
const ball=new T.Mesh(new T.SphereGeometry(1.05,28,18),B(0xffcf3a,{fog:false})),halo=new T.Mesh(new T.SphereGeometry(1.6,28,18),B(0xffc04a,{fog:false,transparent:true,opacity:.3,depthWrite:false}));S.add(ball,halo);
const bar=(c,w=.1,o=.92)=>{const m=new T.Mesh(new T.BoxGeometry(1,w,w),B(c,{transparent:true,opacity:o,fog:false}));S.add(m);return m},seg=(m,p,q)=>{const d=q.clone().sub(p),l=d.length();m.visible=l>.05;if(l<.05)return;m.position.copy(p).addScaledVector(d,.5);m.scale.set(l,1,1);m.quaternion.setFromUnitVectors(V(1,0,0),d.normalize())};
const NR=7,rays=[...Array(NR)].map(()=>bar(0xffb800,.12)),bnc=[...Array(NR)].map(()=>bar(0xffd95e,.08,.75));
const arrow=(c,o=.95)=>{const g=new T.Group(),m=B(c,{transparent:true,opacity:o,fog:false});const a=new T.Mesh(new T.BoxGeometry(1.1,.1,.1),m),b=new T.Mesh(new T.ConeGeometry(.24,.5,4),m);a.position.x=-.3;b.position.x=.45;b.rotation.z=-Math.PI/2;g.add(a,b);g.m=m;S.add(g);return g};
const air=[...Array(14)].map(()=>arrow(0xffffff)),heat=[...Array(9)].map(()=>arrow(0xff4a2a));
const motes=[...Array(26)].map(()=>{const o=new T.Mesh(new T.SphereGeometry(.05,8,6),B(0xffffff,{transparent:true,opacity:.6}));o.userData=[-3+rnd()*6,1+rnd()*2,-2.5+rnd()*5,rnd()*6];h.add(o);return o});
const lts=[];for(let i=0;i<15;i++){const u=i/14,o=new T.Mesh(new T.SphereGeometry(.1,10,8),B(0xffdf90,{fog:false}));o.position.set(-4.2+u*8.4,2.95-.16*Math.sin(u*Math.PI*4)**2,4.55);h.add(o);lts.push(o)}
const conf=[...Array(150)].map((_,i)=>{const o=new T.Mesh(new T.PlaneGeometry(.2,.13),B([0xff5a4a,0xffd23f,0x3fa7ff,0x58c96b,0xffffff][i%5],{side:T.DoubleSide}));o.userData=[-8+rnd()*16,5+rnd()*8,3+rnd()*7,rnd()*6,.8+rnd()];S.add(o);return o});
// rosa de los vientos en el piso
const comp=new T.Group();comp.position.y=.32;S.add(comp);const ring=new T.Mesh(new T.RingGeometry(6.75,6.95,80),B(0xffffff,{transparent:true,opacity:.9,side:T.DoubleSide}));ring.rotation.x=-Math.PI/2;comp.add(ring);
const let3=(s,x,z,c)=>{const k=document.createElement('canvas');k.width=k.height=256;const q=k.getContext('2d');q.font='190px IB';q.textAlign='center';q.textBaseline='middle';q.lineWidth=26;q.lineJoin='round';q.strokeStyle='#15171b';q.strokeText(s,128,140);q.fillStyle=c;q.fillText(s,128,140);const o=new T.Mesh(new T.PlaneGeometry(2.5,2.5),B(0xffffff,{map:new T.CanvasTexture(k),transparent:true,fog:false}));o.position.set(x,.1,z);o.rotation.x=-Math.PI/2;const g=new T.Group();g.position.set(x,0,z);o.position.set(0,.1,0);g.add(o);comp.add(g);return g};
let letters=[];
// ---- luz y cielo por momento
const MO={dia:['#58b4ea','#cdebf7',0xcdebf7,1.55,0xffffff,0xfff4de,2.5,0x7fae45],tar:['#e8743a','#ffc37a',0xffc37a,1.15,0xffe0bd,0xffb166,2.8,0x8fae48],ata:['#d9583a','#ffb35c',0xffb35c,1.0,0xffd0a4,0xff9a4d,2.7,0x90a548],inv:['#86a9c4','#e6eef2',0xe6eef2,1.45,0xf0f5ff,0xfff0d8,2.2,0x9aa86a],noc:['#141536','#3b3568',0x3b3568,.85,0x9a96ea,0x8fa0ff,.35,0x46663f],fie:['#2a2058','#c0607a',0xc0607a,1.25,0xd0b4f0,0xffa070,.6,0x55783f]};
const TS=[23.7,78.8,32];// alturas solares BA: 18 h enero al oeste / mediodia dic / mediodia jun
// [desde,hasta,cam0,cam1,mira0,mira1,{opciones}]
const X=(d0,d1,y,o)=>[[36,y+2.4,2.75+d0],[33.5,y+2,2.75+d1],[0,y,2.75+d0],[0,y,2.75+d1],{cut:1,...o}];
const SH=[
[0,1.95,[14,7.6,25],[10,5.4,21],[0,1.5,0],[0,1.5,1],{m:'dia',a:50}],
[1.95,3.95,[.5,2.75,-3.1],[0,2.6,-2.7],[.1,1.35,6],[0,1.45,6],{m:'ata',a:12,f:62,bigsun:1,lamp:1.6}],
[3.95,6.5,...X(.4,.1,.5,{m:'dia',m2:'tar',mk:[4,5.2],a:46,a2:TS[0],ak:[4,5.3],r:[5.3,.1]})],
[6.5,8.95,[1.6,2,3.2],[.6,1.8,2.9],[0,1.4,.3],[0,1.45,.3],{m:'tar',a:TS[0],f:70}],
[8.95,11.05,[-13,5.2,19],[-9,4,17],[0,1.7,2],[0,1.9,2.4],{m:'tar',a:TS[0]}],
[11.05,12.75,...X(.3,.1,.5,{m:'tar',a:TS[0],r:[11.3,.07]})],
[12.75,14.55,[17,2.6,6],[14.5,2.3,5.4],[0,1.2,3],[0,1.3,2.6],{cut:1,m:'tar',a:TS[0],r:[11,.05]}],
[14.55,17,[0,43,25],[0,40.5,23.5],[0,0,-2.6],[0,0,-2.6],{m:'dia',a:55,turn:1,comp:1}],
[17,18.15,[-8,4.4,20],[-5,3.6,18],[0,1.7,1],[0,1.7,1],{m:'dia',a:60}],
[18.15,20.05,...X(.2,0,1.9,{m:'dia',a:28,a2:TS[1],ak:[18.3,19.9]})],
[20.05,21.8,...X(0,0,1.9,{m:'dia',a:TS[1],r:[20.15,.08]})],
[21.8,22.95,[18,3.4,5.6],[15.5,3.1,5.2],[0,1.9,2.4],[0,1.9,2.2],{cut:1,m:'dia',a:TS[1],r:[20,.05]}],
[22.95,25.35,...X(0,.2,1.2,{m:'dia',m2:'inv',mk:[23,24],a:TS[1],a2:TS[2],ak:[23.2,24.6],r:[24.6,.07],cold:1})],
[25.35,27.6,[17,2.6,5.4],[14,2.2,4.6],[0,1.3,2.4],[0,1.3,1.8],{cut:1,m:'inv',a:TS[2],r:[24,.05],cold:1}],
[27.6,29.9,[-1.4,2,3.2],[-.6,1.85,2.9],[0,1.45,.3],[0,1.45,.3],{m:'dia',a:70,f:70,stale:1}],
[29.9,32.95,[8,4.6,-17],[4.5,3.4,-14.5],[0,1.7,-2],[0,1.8,-2],{m:'dia',a:60,sz:-1}],
[32.95,35.65,...X(-.5,-.9,.7,{m:'dia',a:70,air:1})],
[35.65,37.95,[4.6,2.5,2.9],[4,2.4,2.3],[-1,1.5,-.4],[-1.2,1.5,-.6],{m:'dia',a:70,f:66,air:1}],
[37.95,40.25,[12,11,19],[9,9,16.5],[0,2.4,0],[0,2.6,0],{m:'dia',a:72,heatR:1}],
[40.25,42.7,...X(0,-.3,.7,{m:'noc',a:60,heat:1,lamp:10})],
[42.7,44.9,[-13,9.6,18],[-10,8,16.5],[0,2.4,0],[0,2.7,0],{m:'dia',a:66}],
[44.9,46.85,...X(.1,-.1,1.9,{m:'dia',a:TS[1],r:[44.9,.05],bn:1})],
[46.85,49.55,[16,6.4,27],[13.5,5.2,24],[4,1.9,0],[4.6,2.1,0],{m:'tar',a:24,west:1}],
[49.55,50.85,[17,5,20],[15.5,4.6,19],[5.6,2,0],[5.8,2.1,0],{m:'tar',a:24,west:1}],
[50.85,52.95,[15.5,4.6,19],[14.5,4.2,18],[5.8,2.1,0],[5.9,2.2,0],{m:'inv',a:22,west:1}],
[52.95,55.15,[-9,4.6,20],[-6,3.6,17.5],[0,1.7,1],[0,1.8,1.4],{m:'fie',a:30,lamp:26,conf:1}],
[55.15,56.05,[9,4.6,20],[8.4,4.4,19.4],[1,1.7,0],[1,1.7,0],{m:'dia',a:TS[1]}],
[56.05,57.7,[8.4,4.4,19.4],[7.2,4,18.4],[1,1.7,0],[1,1.7,0],{m:'inv',a:TS[2],cold:1}],
[57.7,59.6,[1.2,2.3,2.7],[-.4,2.5,1],[-4.8,2.3,-1.4],[-4.8,2.65,-1.6],{m:'dia',a:60,f:50}],
[59.6,64,[6,5.4,22],[4,13,33],[0,1.6,1],[0,1.4,1.2],{m:'fie',a:30,lamp:30,comp:2}]];
const TG=[[4.6,6.45,'ENERO · 18 HS',0,s=>s.sun,-95],[7.65,8.9,'HORNO',1,[0,2.75,.3]],[10.35,11,'ALERO',2,[0,3.9,4.4]],[13.4,14.5,'PASA POR ABAJO',1,[0,3.75,4.5]],[17.35,18.1,'MIRA AL NORTE',2,[0,4.4,3.6]],[18.5,20,'VERANO · MEDIODÍA',0,s=>s.sun,115],[20.6,21.75,'EL SOL PASA ARRIBA',0,s=>s.sun,115],[22.05,22.9,'SOMBRA',2,[0,2.6,1.2]],[23.4,25.3,'INVIERNO · MEDIODÍA',3,s=>s.sun,-95],[26.4,27.55,'CALOR GRATIS',2,[0,2.75,.6]],[28.55,29.85,'AIRE QUIETO',1,[0,2.85,.2]],[34.2,35.6,'ENTRA Y SALE',2,[0,4.4,0]],[36.35,37.9,'VENTILACIÓN CRUZADA',2,[0,3,0]],[39,40.2,'TODO EL DÍA AL SOL',1,[0,4.6,0]],[41.3,42.65,'TE LARGA EL CALOR',1,[0,4.5,0]],[44,44.85,'AISLACIÓN',2,[0,5.2,0]],[45.3,46.8,'EL CALOR REBOTA',2,[0,5.3,-1.6]],[47.1,49.5,'OESTE',0,[9.2,6.4,0]],[49.65,50.8,'VERANO: SOMBRA',2,[9.2,6.4,0]],[51,52.9,'INVIERNO: PASA EL SOL',3,[8.6,6,0]],[55.2,56.05,'FRESCA',2,[0,4.6,2]],[56.15,57.65,'CALENTITA',3,[0,4.6,2]],[58.5,59.55,'APAGADO',2,[-4.8,3.35,-1.7]]];
const COL=['#1d2126','#dc3a30','#2b9a54','#2f7fc4'];
// captions por tandas cortas
const CH=[];{const con=new Set('en,de,y,el,la,al,a,del,que,te,lo,por,un,una,tan,le,no,se,los,las,tu,¿tu,para,otra,mucho,todo,casi,si,esa,está,eso'.split(','));let c=[];const ws=window.WORDS;for(let i=0;i<ws.length;i++){const w=ws[i];if(c.length&&(c.map(x=>x[2]).join(' ')+' '+w[2]).length>21){let mv=[];while(c.length>1&&con.has(c[c.length-1][2].toLowerCase()))mv.unshift(c.pop());CH.push(c);c=mv}c.push(w);if(/[.,:?]$/.test(w[2])||(c.length>=3&&!con.has(w[2].toLowerCase()))){CH.push(c);c=[]}}if(c.length)CH.push(c)}
window.DUR=63.6;
// obstaculos en el corte (z,y)
const solids=(ev,insul)=>[[-3.7,3.7,3.4,insul?4.08:3.7],[3.3,3.5,2.95,3.4],[3.4,3.5+ev,3.03,3.21],[-9,9,-1,.1],[-3.5,3.5,0,.29],[-.15,.55,.5,1.62],[-3.5,-3.3,.2,3.4]];
const cast=(z,y,dz,dy,ob)=>{for(let k=0;k<700;k++){z+=dz*.03;y+=dy*.03;for(const o of ob)if(z>o[0]&&z<o[1]&&y>o[2]&&y<o[3])return[z,y,k*.03,o]}return[z,y,21,null]};
window.seek=t=>{
 if(!letters.length)letters=[let3('N',-8.2,0,'#ffd84a'),let3('S',8.2,0,'#fff'),let3('E',0,-8.4,'#fff'),let3('O',0,8.4,'#ff8a5c')];
 const s=SH.find(x=>t<x[1])||SH[SH.length-1],o=s[6],k=E(P(t,s[0],s[1]))*.55+P(t,s[0],s[1])*.45,cut=!!o.cut,u=t-s[0];
 cam.fov=o.f||38;cam.updateProjectionMatrix();cam.position.set(...s[2].map((v,i)=>L(v,s[3][i],k)));cam.lookAt(...s[4].map((v,i)=>L(v,s[5][i],k)));
 wr.visible=fr.visible=!cut;G2.visible=gR.visible=tR.visible=nR.visible=!cut;cutOnly.visible=strips.visible=cut;backs.forEach(b=>b.visible=o.sz!=-1);if(o.sz==-1)G2.visible=gR.visible=true;
 // luz
 const a=MO[o.m],b=MO[o.m2||o.m],mk=o.m2?E(P(t,...o.mk)):0,mc=i=>C(a[i]).lerp(C(b[i]),mk),mn=i=>L(a[i],b[i],mk);
 const hz=V(0,0,0);cam.getWorldDirection(hz);hz.y=0;hz.normalize().multiplyScalar(200).add(cam.position);cam.updateMatrixWorld();hz.project(cam);const hy=cl((1-hz.y)/2*100,12,75);$('g').style.background=`linear-gradient(#${mc(0).getHexString(T.SRGBColorSpace)} ${Math.min(0,hy-46)}%,#${mc(1).getHexString(T.SRGBColorSpace)} ${hy}%)`;S.fog.color.copy(mc(2));hemi.intensity=mn(3);hemi.color.copy(mc(4));sun.color.copy(mc(5));sun.intensity=mn(6);grass.color.copy(mc(7));
 const g0=o.m=='noc'||o.m=='fie'?.75:1;lamp.intensity=o.lamp||0;
 const alt=L(o.a,o.a2??o.a,o.ak?E(P(t,...o.ak)):0)*Math.PI/180,ca=Math.cos(alt),sa=Math.sin(alt);
 if(o.west)sun.position.set(ca*36,sa*36,3);else sun.position.set(cut?0:-5,sa*36,ca*36*(o.sz||1)+(o.sz?-14:0));sun.target.position.set(o.west?4:0,1,0);
 // obra
 const wv=back(P(t,.45,1.05));solid.visible=t<.5;win.visible=t>=.45;win.scale.y=Math.max(.01,wv);
 const ev=t<10.3?0:back(P(t,10.3,10.85));eave.visible=t>10.3;eave.scale.z=Math.max(.01,ev);eave.position.z=3.5+ev/2;
 h.rotation.y=o.turn?-Math.PI/2*back(P(t,15.35,16.35)):0;
 comp.visible=!!o.comp;comp.rotation.y=o.comp==2?Math.PI/2:0;letters.forEach(l=>l.rotation.y=-comp.rotation.y);comp.scale.setScalar(o.comp==2?back(P(t,60.4,61)):back(P(t,14.6,15)));
 const bo=t>31.3;bPlug.visible=!bo;bw.visible=bo;bw.scale.y=Math.max(.01,bo?back(P(t,31.3,31.8)):0);bw.position.y=1.88*(1-bw.scale.y);bL.position.x=L(-1,1,E(P(t,32,32.6)));
 const iv=P(t,43.75,44.25);ins.visible=t>43.75;ins.position.y=3.91+(1-iv*iv)*6;const hr=o.heatR?E(P(t,38.2,40)):o.heat?1:t>42.7&&t<44.9?1-E(P(t,44.2,44.8)):0;roofM.color.copy(mix(0xf7f3ea,0xff5a34,hr*.85));
 // arbol del oeste
 wt.visible=t>47.7&&!cut&&s[0]!=57.7;const gr=back(P(t,47.7,48.5));wt.scale.setScalar(Math.max(.01,gr));const bare=t>50.85&&t<52.95||s[0]==56.05,lf=t>50.85&&t<52.95?1-E(P(t,50.95,51.5)):bare?0:1;lvs.forEach((l,i)=>{l.visible=lf>.02;l.scale.setScalar(Math.max(.01,lf*(1+.03*Math.sin(t*3+i))))});lvM.color.copy(t>50.85&&t<52.95?C(0xd98a2b):mc(7).lerp(C(0x4d8a35),.6));
 fall.forEach(f=>{const[x,y,z,d,p]=f.userData,q=(t-51-d)*2.2;f.visible=t>50.95&&t<52.95;const yy=Math.max(.13,y-Math.max(0,q)*1.6);f.position.set(x+Math.sin(p+t*3)*(yy>.14?.3:0),yy,z);f.rotation.set(yy>.14?t*4+p:-1.57,p,0)});
 // sol a la vista
 const T0=V(0,1.6,3.4),dist=L(4.0,8.2,cl(alt/1.4)),sP=o.bigsun?V(.6,L(5.2,2.6,k),58):V(0,T0.y+sa*dist,T0.z+ca*dist);ball.visible=halo.visible=!!(o.bigsun||cut&&o.m!='noc');ball.position.copy(sP);halo.position.copy(sP);const bs=o.bigsun?5:.92;ball.scale.setScalar(bs);halo.scale.setScalar(bs*(1+.05*Math.sin(t*5)));
 const ob=solids(ev,t>44);rays.forEach((m,i)=>{m.visible=false;bnc[i].visible=false;if(!o.r)return;const off=(i-(NR-1)/2)*(alt>1?.62:.27)-(alt>1?1.6:.35);let z0=sP.z+sa*off,y0=sP.y-ca*off;z0-=ca*1.05;y0-=sa*1.05;const q=E(P(t,o.r[0]+i*o.r[1],o.r[0]+.45+i*o.r[1]));if(q<=0)return;const h1=cast(z0,y0,-ca,-sa,ob),x=1.9;seg(m,V(x,y0,z0),V(x,L(y0,h1[1],q),L(z0,h1[0],q)));m.material.opacity=.82+.14*Math.sin(t*8+i);if(o.bn&&h1[1]>3.9){const l=1.5*P(t,45.2+i*.05,45.6+i*.05);if(l>0){seg(bnc[i],V(x,h1[1]+.05,h1[0]),V(x,h1[1]+.05+l,h1[0]-.45*l))}}});
 // aire / calor
 air.forEach((g,i)=>{g.visible=!!o.air;if(!o.air)return;const q=((t*.42+i/14)%1),z=L(7,-7.5,q);g.position.set(cut?[2.2,1.2,.2][i%3]:-2.6+(i%5)*1.3,L(1.5+.28*(i%3),1.75+.2*(i%3),q)+.1*Math.sin(z*1.6+i),z);g.rotation.set(0,Math.PI/2,0);g.rotation.order='YXZ';g.m.opacity=.9*Math.min(1,q*8,(1-q)*8);g.scale.setScalar(cut?.85:.42)});
 heat.forEach((g,i)=>{g.visible=!!o.heat;if(!o.heat)return;const q=(t*.55+i*.37)%1;g.position.set(2,L(3.25,1.75,q),-2.7+i*.68+.08*Math.sin(t*6+i));g.rotation.set(0,0,-Math.PI/2);g.scale.setScalar(.7);g.m.opacity=.95*Math.min(1,q*6,(1-q)*5)});
 motes.forEach(m=>{const[x,y,z,p]=m.userData;m.visible=!!o.stale;m.position.set(x+.05*Math.sin(t+p),y+.05*Math.sin(t*.8+p),z)});
 lts.forEach((l,i)=>{l.visible=t>52.95&&(o.m=='fie');l.scale.setScalar(.9+.2*Math.sin(t*5+i))});
 conf.forEach(c=>{c.visible=!!o.conf;const[x,y,z,p,v]=c.userData;c.position.set(x+Math.sin(t*2+p)*.4,y-(u*2.6*v)%11,z);c.rotation.set(t*4*v+p,p,t*3)});
 // gente
 const night=!!o.heat,hot=t<3.95?0:t<6.5?E(P(t,5.6,6.4)):t<14.55?1:night?E(P(t,41,41.8)):o.stale?.45:0,cold=!!o.cold,warm=cold?E(P(t,s[0]>25?25.6:99,26.4)):0,joy=(t<3.95)||(t>22.1&&t<22.95)||(t>26.6&&t<27.6)||(t>36.3&&t<37.95)||o.conf||t>59.6;
 ps.forEach((p,i)=>{p.skin.color.copy(mix(0xe8b088,0xff4f33,hot*.85));const f=Math.sin(t*(joy?7:11)+i*2);
  if(hot>.3){p.ar.rotation.set(-2.1+f*.3,0,-.35);p.al.rotation.set(-.35,0,0)}else if(joy){p.ar.rotation.set(-2.75+f*.16,0,.15);p.al.rotation.set(-2.75-f*.16,0,-.15)}else{p.ar.rotation.set(-.75+.05*f,0,0);p.al.rotation.set(-.75,0,0)}
  p.hd.rotation.set(hot*.2,.14*Math.sin(t*1.7+i*2),.05*Math.sin(t*2.3+i));p.mo.scale.set(joy?1.3:1,joy?2.6:hot>.4?2:1,1);p.bl.visible=cold&&t<30;
  p.dr.forEach((d,j)=>{const q=(t*1.2+j*.2)%1;d.visible=hot>.4;d.position.set((j%2?1:-1)*(.3+q*.28),1.85+q*.35-q*q*1.2,.12);d.scale.setScalar(1.15-q*.5)});p.g.position.y=.34+(joy?.05*Math.abs(Math.sin(t*7+i)):0)});
 tail.rotation.set(-.5,0,.6*Math.sin(t*(hot>.4?2:14)));tg.visible=hot>.3||joy;dh.rotation.set(hot*.25+.05*Math.sin(t*9),.2*Math.sin(t*1.3),0);
 [p1,p2].forEach((p,i)=>p.rotation.set(o.air?.14*Math.sin(t*6+i)-.12:.02*Math.sin(t+i),0,0));
 R.render(S,cam);
 // carteles y subtitulos
 const pr=v=>{const q=v.clone().project(cam);return[(q.x+1)/2*W,(1-q.y)/2*H]};
 const tgx=TG.find(x=>t>=x[0]&&t<x[1]),el=$('tag');el.style.display=tgx?'block':'none';if(tgx){let q=typeof tgx[4]=='function'?pr(sP):pr(V(...tgx[4]));if(tgx[5])q[1]+=tgx[5];el.textContent=tgx[2];el.style.background=COL[tgx[3]];el.style.transform='none';const hw=el.offsetWidth/2+24;el.style.left=cl(q[0],hw,W-hw)+'px';el.style.top=cl(q[1],215,720)+'px';el.style.transform=`translate(-50%,-50%) scale(${back(P(t,tgx[0],tgx[0]+.22))})`}
 let ci=-1;CH.forEach((c,i)=>{if(t>=c[0][0]-.04)ci=i});const c=CH[ci],cE=$('w');if(c&&t<c[c.length-1][1]+.45){let act=0;c.forEach((w,i)=>{if(t>=w[0]-.04)act=i});cE.innerHTML=c.map((w,i)=>`<span style="opacity:${i<=act?1:.38};color:${i==act?'#ffd84a':'#fff'}">${w[2].replace(/[.,:]$/,'')}</span>`).join(' ');cE.style.opacity=1;cE.style.transform=`translateX(-50%) scale(${L(.9,1,back(P(t,c[0][0]-.04,c[0][0]+.12)))})`}else cE.style.opacity=0;
 $('b').style.width=P(t,0,DUR)*100+'%';
 const q=back(P(t,60.9,61.3));$('cta').style.transform=`translateX(-50%) scale(${q})`;const wds=['NORTE','SUR','OESTE'],tt=t-61.4,wi=cl(Math.floor(tt/.75),0,2);$('ct').textContent=tt<0?'':wds[wi].slice(0,Math.floor(((tt-wi*.75)/.32)*wds[wi].length+1));
};
document.fonts.load('40px IB').then(()=>{seek(0);window.OK=1});
