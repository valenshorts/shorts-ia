import re
s=open('main4.js').read()
def r(a,b,must=1):
    global s
    if must: assert a in s,a[:90]
    s=s.replace(a,b)
def rs(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# --- ayudas de modelado
r("let sd=11;","""const MS=(c,k)=>{const m=new T.MeshLambertMaterial({color:c});m.userData.k=k||'cloth';return m},mt=(m,c,k)=>m&&m.isMaterial?m:MS(c,k);
const cap3=(p,ra,l,x,y,z,m)=>add(p,new T.CapsuleGeometry(ra,l,8,18),m,x,y,z),sph=(p,ra,x,y,z,m)=>add(p,new T.SphereGeometry(ra,24,18),m,x,y,z),lat=(p,pts,x,y,z,m)=>add(p,new T.LatheGeometry(pts.map(a=>new T.Vector2(a[0],a[1])),24),m,x,y,z);
let sd=11;""")
# --- gente nueva (mismas articulaciones)
rs("const mkP=","// pose:","""const mkP=(shirt,hair,opt={})=>{const g=G(S),skin=MS(0xd99a6c,'skin'),sh=MS(shirt),pn=MS(opt.p||0x2b3d57),hm=MS(hair,'hair'),b=G(g,0,.78,0),dk=MS(0x17120f,'eye');
 const to=lat(b,[[0,-.06],[.17,-.05],[.215,.02],[.2,.2],[.225,.42],[.235,.55],[.2,.66],[.1,.72],[.075,.73]],0,0,0,sh);to.scale.z=.74;cyl(b,.07,.08,.16,16,0,.76,0,skin);const hp=lat(b,[[0,-.1],[.18,-.08],[.218,0],[.2,.06]],0,0,0,pn);hp.scale.z=.78;
 const hd=G(b,0,.97,0);const f=sph(hd,.215,0,.02,0,skin);f.scale.set(.94,1.12,.96);sph(hd,.035,0,-.005,.21,skin);for(const q of[-1,1]){const e=sph(hd,.045,q*.2,.01,0,skin);e.scale.x=.55;const y=sph(hd,.026,q*.078,.045,.19,dk);y.scale.set(.85,1.25,.6);const bw=cap3(hd,.011,.055,q*.08,.115,.197,hm);bw.rotation.z=Math.PI/2+q*.12}
 const hr=add(hd,new T.SphereGeometry(.235,28,16,0,6.3,0,1.5),hm,0,.065,-.025);hr.scale.set(.99,1.05,1.03);const fg0=sph(hd,.12,opt.l?.07:-.06,.2,.13,hm);fg0.scale.set(1.35,.55,.75);if(opt.l){const q=lat(hd,[[0,.1],[.2,.06],[.225,-.12],[.19,-.3],[.08,-.36],[0,-.36]],0,.02,-.075,hm);q.scale.z=.62}
 const mo=cap3(hd,.014,.055,0,-.095,.198,MS(0x7a2a22,'eye'));mo.rotation.z=Math.PI/2;const moW=G(hd);moW.add(mo);
 const arm=s=>{const a=G(b,s*.27,.62,0);cap3(a,.075,.24,0,-.15,0,sh);const e=G(a,0,-.35,0);cap3(e,.056,.22,0,-.1,0,skin);const q=sph(e,.07,0,-.29,0,skin);q.scale.set(.8,1.15,.9);return[a,e]},leg=s=>{const a=G(g,s*.115,.78,0);cap3(a,.103,.27,0,-.17,0,pn);const k=G(a,0,-.39,0);cap3(k,.08,.24,0,-.14,0,pn);const q=cap3(k,.07,.13,0,-.33,.05,MS(opt.z||0xf1eee6,'shoe'));q.rotation.x=Math.PI/2;return[a,k]};
 const dr=[...Array(5)].map(()=>{const d=new T.Mesh(new T.SphereGeometry(.05,12,10),MS(0x79d2ff,'drop'));b.add(d);return d});const bl=G(b);const rd_=MS(0xb5342a,'wool');const s1=add(bl,new T.TorusGeometry(.13,.06,12,24),rd_,0,.75,0);s1.rotation.x=Math.PI/2;const s2=cap3(bl,.05,.24,.1,.56,.19,rd_);s2.scale.z=.5;const bn=add(bl,new T.SphereGeometry(.25,24,14,0,6.3,0,1.35),rd_,0,1.04,-.02);sph(bl,.06,0,1.3,-.02,MS(0xf4efe2,'wool'));bl.visible=false;
 return{g,b,hd,skin,mo:{scale:{set(a,c){mo.scale.set(c>2?1.9:c>1.5?1.5:1,a,1)}}},A:[arm(-1),arm(1)],K:[leg(-1),leg(1)],dr,bl,s:opt.s||1}};
const PP=[mkP(0x1f6b7a,0x4a2c1a),mkP(0x9b2f6e,0x6b2f1a,{l:1}),mkP(0xc65d1e,0x33201a),mkP(0x3a51a8,0x1f1510),mkP(0xd2a21f,0x5a3820,{s:.72}),mkP(0xe98fb0,0x5a3820,{s:.42})];
""")
# perro
rs("const dog=G(S)","// ===== sol, rayos, flechas","""const dog=G(S),dm=MS(0xb0743a,'hair'),d2=MS(0x6e3f1b,'hair'),dW=MS(0xe6c79c,'hair');{const o=cap3(dog,.15,.38,0,.43,0,dm);o.rotation.x=Math.PI/2;sph(dog,.13,0,.42,.24,dW).scale.set(.8,.9,.7)}const dh=G(dog,0,.63,.4);sph(dh,.155,0,.05,.02,dm);{const o=cap3(dh,.066,.1,0,.0,.17,dW);o.rotation.x=Math.PI/2;sph(dh,.032,0,.035,.275,MS(0x111111,'eye'))}for(const s of[-1,1]){const e=sph(dh,.085,s*.14,.07,-.02,d2);e.scale.set(.38,1.25,.75);sph(dh,.022,s*.065,.09,.148,MS(0x111111,'eye'))}{const c=add(dog,new T.TorusGeometry(.125,.02,8,24),MS(0xc23a2e,'cloth'),0,.55,.3);c.rotation.x=.7}const tail=G(dog,0,.5,-.32);cap3(tail,.034,.24,0,.13,0,dm);const dl=[];for(const x of[-.09,.09])for(const z of[-.22,.22]){const l=G(dog,x,.34,z);cap3(l,.045,.2,0,-.15,0,dm);sph(l,.05,0,-.29,.02,dW).scale.y=.6;dl.push(l)}
""")
# calle, vereda, vecinos con techo de tejas
rs("nb(-7,-22,10,8","const lfm=","""for(const[x,z,w,d,c,r]of[[-7,-22,10,8,0xc9b79c,0],[8,-23,10,8,0xb9c0b4,0],[-8,26,10,8,0xc4b39a,0],[7,26.5,10,8,0xc7a48c,0],[-17.5,-10,9,9,0xb7a994,1.57],[-17.5,3,9,9,0xc7b8a2,1.57],[-17.5,16,9,9,0xb9c0b4,1.57],[17.5,-10,9,9,0xc7a48c,1.57],[17.5,3,9,9,0xb9ab96,1.57],[17.5,16,9,9,0xc9b79c,1.57]]){const g=G(S,x,0,z);g.rotation.y=r;const pw=M(c);pw.userData.k='plaster';box(g,w,3,d,0,1.5,0,pw);box(g,w+.7,.16,d+.7,0,3.06,0,0xe7dfcd);const rf=M(0xa3512f);rf.userData.k='teja';const co=new T.Mesh(new T.ConeGeometry(Math.SQRT1_2,1,4,1),rf);co.rotation.y=Math.PI/4;co.castShadow=true;const cg=G(g,0,3.14+.95,0);cg.scale.set(w+.8,1.9,d+.8);cg.add(co);box(g,.7,1.1,.7,w*.2,4.3,.6,0xb5654a);const gz=M(0x35596b);gz.userData.k='vidrio2';for(const s of[-w*.26,w*.26])for(const f of[1,-1]){box(g,1.7,1.3,.08,s,1.65,f*(d/2+.02),gz);box(g,1.95,.1,.2,s,.95,f*(d/2+.06),0xe7dfcd);box(g,1.9,.09,.12,s,2.34,f*(d/2+.05),0xe7dfcd);box(g,.07,1.3,.12,s,1.65,f*(d/2+.04),0xe7dfcd)}box(g,1,2.1,.1,0,1.05,d/2+.03,0x6b4a2e);NBs.push(g)}
{const asf=M(0x4b4e52);asf.userData.k='asfalto';box(S,90,.04,4.2,0,.0,18.2,asf,0);const ver=tiles(60,1,0xd8d2c4);box(S,90,.1,1.7,0,.03,15.15,[wc,wc,ver,wc,wc,wc],0);box(S,90,.14,.16,0,.05,16.05,0xd9d4c8,0);for(let i=-9;i<10;i++)box(S,1.6,.02,.12,i*3.6,.03,18.2,0xe9e4d2,0)}
""")
r("[0,17,1.2],[11.4,9.5,1.1]","[-3.6,15,1.05],[4.4,15,1.15],[11.4,9.5,1.1]")
r("const lfm=[M(0x46702a),M(0x3c6324)]","const lfm=[M(0x4f8030),M(0x3f6b26)]");r("a=ico(g,1.15,0,2.6,0,lfm[0],1)","a=ico(g,1.15,0,2.6,0,lfm[0],2)")
# canteros
r("// ===== casa por modulos","""for(let i=0;i<11;i++){const z=-12.6+i*2.5,b=ico(S,.42+rnd()*.16,-8.95,.34,z,lfm[i%2],2);b.scale.y=1.05;for(let j=0;j<5;j++){const c=[0xf2c84b,0xe8706a,0xffffff,0xb478d8][(i+j)%4],q=sph(S,.06,-8.95+rnd()*.7-.15,.42+rnd()*.34,z+(rnd()-.5)*.9,MS(c,'flor'))}}
// ===== casa por modulos""")
# muebles: almohadones, auto, detalles
r("for(const x of[-.6,.6])box(sf,1.1,.14,.85,x,.55,.06,0x3f7594);","for(const x of[-.6,.6])box(sf,1.12,.17,.86,x,.57,.06,0x3f7594);for(const[x,c]of[[-1,0xe6b84c],[1,0xd9603b]]){const q=box(sf,.42,.4,.14,x,.84,-.2,c);q.rotation.x=-.25}")
rs("const car=G(Ga,0,.14,1.7);","const ter=G(Ga","""const car=G(Ga,0,.14,1.7);{const ext=(pts,w,m,bv=.07)=>{const sh=new T.Shape();pts.forEach((p,i)=>i?sh.lineTo(p[0],p[1]):sh.moveTo(p[0],p[1]));const ge=new T.ExtrudeGeometry(sh,{depth:w-bv*2,bevelEnabled:true,bevelSize:bv,bevelThickness:bv,bevelSegments:4});ge.translate(0,0,-(w-bv*2)/2);ge.rotateY(-Math.PI/2);return add(car,ge,m,0,0,0)};const pt=M(0xb8261c);pt.userData.k='auto';const vg=M(0x18242c);vg.userData.k='vidrio2';
ext([[-1.45,.3],[1.42,.3],[1.5,.5],[1.42,.68],[.72,.8],[-1.42,.82],[-1.5,.6]],1.5,pt);ext([[-1.2,.82],[.68,.8],[.2,1.24],[-.85,1.27]],1.28,vg,.05);ext([[-.86,1.22],[.2,1.2],[.14,1.31],[-.8,1.33]],1.3,pt,.03);
for(const x of[-.7,.7])for(const z of[-.92,.92]){const w=cyl(car,.29,.29,.2,28,x,.29,z,MS(0x141414,'goma'));w.rotation.z=Math.PI/2;const l=cyl(car,.16,.16,.215,20,x,.29,z,MS(0xc9ccd0,'metal'));l.rotation.z=Math.PI/2}for(const x of[-.52,.52]){const l=sph(car,.1,x,.56,1.5,MS(0xfff4cf,'foco'));l.scale.z=.4;const q=box(car,.24,.1,.04,x,.62,-1.53,0x8c1512)}box(car,.7,.1,.05,0,.44,1.55,0x15171a)}
{const s=G(Ga,-1.55,.14,.9);for(let i=0;i<3;i++)box(s,.4,.04,1.6,0,.7+i*.55,0,0xb8732f);for(const z of[-.75,.75])box(s,.38,1.9,.05,0,.95,z,0x8a552d);for(let i=0;i<7;i++)box(s,.24,.2+rnd()*.18,.22,0,.86+(i%3)*.55,-.55+(i%4)*.36,[0x3a7ca5,0xe6b84c,0x7d8388,0xc0392b][i%4])}
""")
# cocina/living/dormitorio con mas cosas
r("const Bd=G(H);","""{for(let i=0;i<3;i++)box(kt,.56,.72,.03,.05+i*.5,.44,.32,0x565c63),box(kt,.2,.02,.03,.05+i*.5,.72,.345,0xc9ccd0);cyl(kt,.018,.018,.3,10,.75,1.08,-.2,MS(0xc9ccd0,'metal'));const q=cyl(kt,.016,.016,.2,10,.75,1.22,-.11,MS(0xc9ccd0,'metal'));q.rotation.x=Math.PI/2;box(kt,.03,.7,.05,-.75,1.35,.36,0xc9ccd0);for(let i=0;i<3;i++)cyl(kt,.055,.05,.14,14,.25+i*.13,1.01,-.18,MS([0xe6b84c,0x3a7ca5,0xf2ede0][i],'cloth'))}
{const p=G(Cn,2.55,.14,3.15);lat(p,[[0,0],[.17,0],[.24,.36],[.2,.38],[0,.36]],0,0,0,MS(0xc8693d,'cloth'));ico(p,.4,0,.85,0,lfm[0],2);ico(p,.28,.14,1.2,.05,lfm[1],2)}
{cyl(tb,.13,.08,.12,18,0,.89,0,MS(0xf2ede0,'cloth'));for(const[x,z,c]of[[-.04,.03,0xd9603b],[.05,0,0x7fae45],[0,-.05,0xe6b84c]])sph(tb,.055,x,.97,z,MS(c,'cloth'))}
{box(ct,.34,.04,.24,-.3,.485,0,0x3a7ca5);box(ct,.3,.035,.2,-.29,.52,.01,0xf2ede0);cyl(ct,.05,.042,.1,14,.25,.515,.05,MS(0xf2ede0,'cloth'))}
const Bd=G(H);""")
r("bed(Bd,-.7,2,0x3a51a8);bed(Bd,-.7,-2,0x9b2f6e);","bed(Bd,-.7,2,0x3a51a8);bed(Bd,-.7,-2,0x9b2f6e);for(const z of[2,-2])for(const s of[-1,1]){const n=G(Bd,-1.45,.14,z+s*1.08);box(n,.42,.42,.4,0,.21,0,0xb8732f);if(s>0){cyl(n,.03,.05,.2,12,0,.52,0,MS(0xe6b84c,'cloth'));cyl(n,.08,.13,.18,18,0,.7,0,MS(0xfbf3dd,'pantalla'))}}for(const z of[.42,-3.5])box(Bd,1.5,2,.5,.75,1.14,z,0xd9c7a6);box(Bd,1.6,.025,1.2,.9,.155,2,0xe6d9bd,0);box(Bd,1.6,.025,1.2,.9,.155,-1.9,0xd8e0dc,0);")
# material por tipo
r("const wood=(a,b)" if "const wood=(a,b)" in s else "wood=(a,b)=>new T.MeshLambertMaterial({map:tex(128,128,woodD,a,b)})","wood=(a,b)=>{const m=new T.MeshLambertMaterial({map:tex(128,128,woodD,a,b)});m.userData.k='madera';return m}")
r("const brick=(a,b)=>new T.MeshLambertMaterial({map:tex(256,256,brickD,a,b)});","const brick=(a,b)=>{const m=new T.MeshLambertMaterial({map:tex(256,256,brickD,a,b)});m.userData.k='ladrillo';return m};")
r("tiles=(a,b,c=0xffffff)=>new T.MeshLambertMaterial({color:c,map:tex(128,128,tileD,a,b)});","tiles=(a,b,c=0xffffff)=>{const m=new T.MeshLambertMaterial({color:c,map:tex(128,128,tileD,a,b)});m.userData.k='baldosa';return m};")
r("new T.MeshLambertMaterial({color:0xcfcac0,map:tex(128,128,tileD,4,8)})","tiles(4,8,0xcfcac0)");r("new T.MeshLambertMaterial({color:0x9fd4e6,map:tex(128,128,tileD,5,5)})","(()=>{const m=tiles(5,5,0x9fd4e6);m.userData.k='azulejo';return m})()")
r("const lt=(o,k)","{const K={grass:'pasto',wall:'plaster',wt:'plaster',roofM:'techo',glass:'vidrio',wc:'cemento',cap:'cemento'};for(const[m,k]of[[grass,'pasto'],[wall,'plaster'],[wt,'plaster'],[roofM,'techo'],[glass,'vidrio'],[wc,'plaster'],[cap,'cemento'],[lfm[0],'hojas'],[lfm[1],'hojas'],[ink,'metalN'],[bpM,'luz']])m.userData.k=k;flood.material.userData.k=floodI.material.userData.k='agua';stain.material.userData.k='mancha';for(const d of[...smell,...steam,...dust])d.material.userData.k='humo';for(const d of lts)d.material.userData.k='foquito';flame.material.userData.k='foquito'}\nconst lt=(o,k)")
r("const pl=(x,z,w,d,c,o=.45)=>{","const pl=(x,z,w,d,c,o=.45)=>{");r("x,.03,z,0);m.rotation.x=-Math.PI/2;m.visible=false;return m}","x,.13,z,0);m.rotation.x=-Math.PI/2;m.visible=false;return m}")
r("const BP=G(S,0,.05,-8.5)","const BP=G(S,0,.1,-8.5)")
# exportador
r(" R.render(S,cam)};"," if(!window.NOR)R.render(S,cam);window.CUR={cam,sun,lamp,hemi,o,mc,mn,alt,HY,HZ,dz}};")
s+="""
// ===== puente a Blender
window.EXP={L:[],init(){const L=[];S.updateMatrixWorld(true);S.traverse(o=>{if(o.isMesh||o.isLineSegments)L.push(o)});this.L=L.filter(o=>!o.isInstancedMesh&&!o.isLineSegments);const gs=new Map(),G_=[],ms=new Map(),M_=[];const b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)};
 const gid=g=>{if(!gs.has(g)){gs.set(g,G_.length);const p=g.parameters||{};let q=g.index?g:g,idx=g.index?new Uint32Array(g.index.array):null;G_.push({t:g.type,p:{width:p.width,height:p.height,depth:p.depth,radius:p.radius,detail:p.detail},v:b64(new Float32Array(g.attributes.position.array)),i:idx?b64(idx):null,g:g.groups.map(a=>[a.start,a.count,a.materialIndex]),uv:g.attributes.uv?b64(new Float32Array(g.attributes.uv.array)):null})}return gs.get(g)};
 const mid=m=>{if(!ms.has(m)){ms.set(m,M_.length);M_.push({k:m.userData.k||null,b:!!m.isMeshBasicMaterial,c:m.color.getHex(),o:m.opacity,tr:m.transparent,flat:!!m.flatShading,ds:m.side==2,img:(m.userData.k=='mancha'||(m.map&&!m.userData.k))?m.map.image.toDataURL():null})}return ms.get(m)};
 const O=this.L.map(o=>({g:gid(o.geometry),m:Array.isArray(o.material)?o.material.map(mid):[mid(o.material)]}));this.M=[...ms.keys()];this.last=this.L.map(()=>'');this.lm=this.M.map(()=>'');return JSON.stringify({G:G_,M:M_,O})},
 frame(t){window.NOR=1;scene(t);S.updateMatrixWorld(true);const ch=[],mch=[];this.L.forEach((o,i)=>{let v=true;for(let p=o;p;p=p.parent)if(!p.visible){v=false;break}const e=o.matrixWorld.elements;const k=v?[0,1,2,4,5,6,8,9,10,12,13,14].map(j=>+e[j].toFixed(4)):0;const h=v?k.join():'0';if(h!==this.last[i]){this.last[i]=h;ch.push([i,k])}});this.M.forEach((m,i)=>{const a=[m.color.getHex(),+m.opacity.toFixed(3)],h=a.join();if(h!==this.lm[i]){this.lm[i]=h;mch.push([i,...a])}});const c=window.CUR,f=x=>+x.toFixed(4);return{t:f(t),c:ch,m:mch,cam:[...cam.matrixWorld.elements.map(f),cam.fov],sun:[c.sun.position.x-c.sun.target.position.x,c.sun.position.y-c.sun.target.position.y,c.sun.position.z-c.sun.target.position.z].map(f),si:f(c.sun.intensity),sc:c.sun.color.getHex(),hi:f(c.hemi.intensity),hc:c.hemi.color.getHex(),s0:c.mc(0).getHex(),s1:c.mc(1).getHex(),lp:[lamp.position.x,lamp.position.y,lamp.position.z,lamp.intensity].map(f),md:c.o.m,rain:!!c.o.rain,nr:!!c.o.nr,dt:!!c.o.dt,HY:f(c.HY),HZ:f(c.HZ)}}};
window.TT=t=>{const rw=RW.find(r=>t>=r[0]&&t<r[1]);return rw?L(rw[2],rw[3],P(t,rw[0],rw[1])):t};window.META=()=>({RW,TG:TG.map(g=>[g[0],g[1],g[2],g[3],g[4].x,g[4].y,g[4].z]),SH:SH.map(s=>[s[0],s[1]]),DUR,up:w0(15,2)});
"""
open('main5.js','w').write(s)
s=open('main5.js').read()
for k,(a,b) in {'dia':('#dcebf0','#6fb0d6'),'tar':('#f9bd74','#c9583f'),'inv':('#e3e9ec','#8fa5b5'),'noc':('#33406e','#0c1230'),'fie':('#7d5288','#1c1738'),'llu':('#a3afb7','#5b6974'),'man':('#fbdcb2','#8fbfd6')}.items(): s,n=re.subn(k+r":\['#\w+','#\w+'",f"{k}:['{a}','{b}'",s,count=1);assert n
r("const co=new T.Mesh(new T.ConeGeometry(Math.SQRT1_2,1,4,1),rf);co.rotation.y=Math.PI/4;","const cge=new T.ConeGeometry(Math.SQRT1_2,1,4,1);cge.rotateY(Math.PI/4);const co=new T.Mesh(cge,rf);")
r("[17.5,16,9,9,0xc9b79c,1.57]]){","[17.5,16,9,9,0xc9b79c,1.57],[-23,-23,9,8,0xb9ab96,0],[24,-24,9,8,0xc4b39a,0],[-9,-37,10,8,0xb9c0b4,0],[7,-38,10,8,0xc9b79c,0],[-26,-38,10,8,0xc7a48c,0],[24,-39,10,8,0xb7a994,0],[-31,-9,9,9,0xc4b39a,1.57],[-31,6,9,9,0xb9c0b4,1.57],[31,-9,9,9,0xc9b79c,1.57],[31,6,9,9,0xb9ab96,1.57],[-24,27,10,8,0xb9ab96,0],[23,27,10,8,0xc9b79c,0],[-6,41,10,8,0xc7a48c,0],[10,42,10,8,0xb9c0b4,0]]){")
r("wl(Bd,1,.22,-1.3,3.9);wl(Bd,1,.22,1.3,3.9);","wl(Bd,.8,.22,-1.4,3.9);wl(Bd,.8,.22,1.4,3.9);")
r("kPlug=box(Cn,2.2,1.24,.2,.1,1.72,-3.9,wall)","kPlug=box(Cn,2.19,1.195,.22,.1,1.72,-3.9,wall)")
open('main5.js','w').write(s)
s=open('main5.js').read()
r("const o=box(p,w,hh,d,x,y0+hh/2,z,m);if(y0+hh>BW)box(p,w+.02,.06,d+.02,x,y0+hh+.03,z,wt,0);return o","const o=box(p,w,hh,d,x,y0+hh/2,z,m);if(y0+hh>BW)box(p,w+.02+(wq%5)*.002,.06,d+.02+(wq%7)*.002,x,y0+hh+.03+(wq++%9)*.0016,z,wt,0);return o")
r("const wl=(p,w,d,x,z","let wq=0;const wl=(p,w,d,x,z")
r("wl(Ga,.22,8,-1.9,0);wl(Ga,.22,8,1.9,0);wl(Ga,4,.22,0,-3.9);","{const bk=brick(1,1);wl(Ga,.22,8,-1.9,0);wl(Ga,.22,7.98,1.9,0,BW,Y0,bk);wl(Ga,3.96,.22,0,-3.9,BW,Y0,bk);}")
r("wl(Ga,.5,.22,-1.7,3.9);wl(Ga,.5,.22,1.7,3.9);wl(Ga,3,.22,0,3.9,.45,2.37);","{const bk=brick(1,1);wl(Ga,.5,.22,-1.7,3.9,BW,Y0,bk);wl(Ga,.5,.22,1.7,3.9,BW,Y0,bk);wl(Ga,2.9,.22,0,3.9,.45,2.37,bk)}")
r("const l=new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(w,hh,d)),new T.LineBasicMaterial({color:c}));g.add(l);g.visible=false;return g}","const lm=B(c),e=.045;for(const a of[-1,1])for(const b of[-1,1]){box(g,w+e,e,e,0,a*hh/2,b*d/2,lm,0);box(g,e,hh+e,e,a*w/2,0,b*d/2,lm,0);box(g,e,e,d+e,a*w/2,b*hh/2,0,lm,0)}m.opacity=.1;g.visible=false;return g}")
for a,b in [("0xffd2ac,3.3,0xffa653","0xffe4cc,3.2,0xffbb7d"),("0xe6eefc,2.7,0xfff0da,0x97a070","0xe6eefc,3.5,0xfff0da,0xa3ad74"),("0xa09ef0,.7,0x8fa2ff","0x93a6dc,.8,0xaebcff"),("0xb59af0,.9,0xc79cff","0xa9a2e0,.9,0xc9b4ff")]:
    i=s.index("const MO=");j=s.index("};",i);q=s[i:j];assert a in q,a;s=s[:i]+q.replace(a,b)+s[j:]
open('main5.js','w').write(s)
s=open('main5.js').read()
r("g.material.opacity=.2+.12*Math.sin(t*6)","g.material.opacity=.07+.05*Math.sin(t*4)")
r("C(0xff6644)","C(0xe57c5c)")
r("const o=box(p,w,hh,d,x,y0+hh/2,z,m);if(y0+hh>BW)","const hq=y0+hh>BW?hh:hh+(wq++%9)*.002,o=box(p,w,hq,d,x,y0+hq/2,z,m);if(y0+hh>BW)")
open('main5.js','w').write(s)
