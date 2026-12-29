// textos_nc.js <corto>: recorre el video cada 0,1 s SIN filmar, anota la caja de cada texto y avisa lo que se corta o se pisa.
// Sale por stdout un JSON: [{tipo:'cortado'|'pisado',a,b,textos,caja}]. Los textos de una letra y los que duran < 0,3 s no cuentan.
const fs=require('fs'),path=require('path'),vm=require('vm');const NC=require(process.env.NC||'/home/claude/nc/node_modules/@napi-rs/canvas');
NC.GlobalFonts.registerFromPath(__dirname+'/assets/Montserrat.ttf','M');
const page=process.argv[2],mk=(w,h)=>NC.createCanvas(w,h),C=mk(1080,1920);C.style={};
globalThis.window=globalThis;globalThis.document={getElementById:()=>C,createElement:()=>{const c=mk(8,8);c.style={};return c},fonts:{load:async()=>1,ready:Promise.resolve()},addEventListener(){}};globalThis.OffscreenCanvas=function(w,h){return mk(w,h)};globalThis.Path2D=NC.Path2D;
const cx=C.getContext('2d');let L=[],sub=false;
const alfa=()=>{const f=cx.fillStyle;let a=cx.globalAlpha;const m=typeof f==='string'&&/rgba\([^)]*,\s*([\d.]+)\)/.exec(f);if(m)a*=+m[1];return a};
for(const f of['fillText','strokeText']){const o=cx[f].bind(cx);cx[f]=(s,x,y,w)=>{s=String(s);if(s.trim().length>1&&alfa()>.5){const m=cx.measureText(s),T=cx.getTransform(),l=m.actualBoundingBoxLeft,r=m.actualBoundingBoxRight,u=m.actualBoundingBoxAscent,d=m.actualBoundingBoxDescent;
 const P=[[x-l,y-u],[x+r,y-u],[x+r,y+d],[x-l,y+d]].map(([a,b])=>[T.a*a+T.c*b+T.e,T.b*a+T.d*b+T.f]),X=P.map(p=>p[0]),Y=P.map(p=>p[1]);const c=[Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y)];
 if(c[3]-c[1]>26&&c.every(isFinite))L.push({s:s.trim(),c,sub})}return w===undefined?o(s,x,y):o(s,x,y,w)}}
const VAR=s=>s.replace(/^\s*(const|let) /gm,'var ').replace(/([;}])(const|let) (?=\w+=(\(|\w+=>))/g,'$1var '); // dos dibujos con el mismo nombre: arranca de nuevo con var y gana el último
const corre=(s,f)=>{try{vm.runInThisContext(process.env.VAR?VAR(s):s,f)}catch(e){if(process.env.VAR||!/already been declared/.test(e.message))throw e;const r=require('child_process').spawnSync('node',process.argv.slice(1),{env:{...process.env,VAR:'1'},stdio:'inherit'});process.exit(r.status)}};
const h=fs.readFileSync(path.join(__dirname,page+'.html'),'utf8');for(const m of h.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g))corre(m[1]?fs.readFileSync(path.join(__dirname,m[1]),'utf8'):m[2],{filename:m[1]||page+'.html'});
(async()=>{await globalThis.ready;const s0=globalThis.subs;globalThis.subs=(...a)=>{sub=true;try{return s0(...a)}finally{sub=false}};
const END=JSON.parse(fs.readFileSync(path.join(__dirname,`tl_${page}.json`))).total,abiertos={},O=[],PASO=.1;
const ver=(k,t,x)=>{const q=abiertos[k];if(q&&t-q.b<PASO*2.5){q.b=t;q.caja=x.caja}else{if(q)O.push(q);abiertos[k]={...x,a:t,b:t}}};
for(let i=0;i<Math.floor(END/PASO);i++){const t=+(i*PASO).toFixed(2);L=[];try{globalThis.dibuja(t)}catch(e){O.push({tipo:'error',a:t,b:t+1,textos:[e.message],caja:[0,0,1080,1920]});break}
 const V=new Map();for(const q of L)V.set(q.s+'|'+Math.round((q.c[0]+q.c[2])/90)+'|'+Math.round((q.c[1]+q.c[3])/90),q);const A=[...V.values()];
 for(const q of A){const[a,b,c,d]=q.c,w=c-a,al=d-b,vis=Math.max(0,Math.min(1080,c)-Math.max(0,a))*Math.max(0,Math.min(1920,d)-Math.max(0,b))/(w*al);if(vis>.25&&vis<.97)ver('c'+q.s,t,{tipo:'cortado',textos:[q.s],caja:q.c})}
 for(let m=0;m<A.length;m++)for(let n=m+1;n<A.length;n++){const p=A[m],q=A[n];if(p.s===q.s||(p.sub&&q.sub))continue;const w=Math.min(p.c[2],q.c[2])-Math.max(p.c[0],q.c[0]),al=Math.min(p.c[3],q.c[3])-Math.max(p.c[1],q.c[1]);if(w<=0||al<=0)continue;const ar=z=>(z[2]-z[0])*(z[3]-z[1]);if(w*al/Math.min(ar(p.c),ar(q.c))>.12)ver('p'+p.s+'|'+q.s,t,{tipo:'pisado',textos:[p.s,q.s],caja:[Math.min(p.c[0],q.c[0]),Math.min(p.c[1],q.c[1]),Math.max(p.c[2],q.c[2]),Math.max(p.c[3],q.c[3])]})}}
O.push(...Object.values(abiertos));
// consejos absurdos (absu.js): ninguna toma de más de 1,3 s
if(globalThis.ritmo){const R=globalThis.ritmo();for(let i=0;i<R.length-1;i++)if(R[i+1]-R[i]>1.3)O.push({tipo:'toma larga',a:R[i],b:R[i+1],textos:[(R[i+1]-R[i]).toFixed(2)+' s: partirla en dos'],caja:[0,0,1080,1920]});console.log('ritmo: '+(R.length-1)+' tomas, '+(R.at(-1)/(R.length-1)).toFixed(2)+' s cada una')}
console.log(JSON.stringify(O.filter(q=>q.tipo==='error'||q.b-q.a>=.3).sort((a,b)=>a.a-b.a)))})();
