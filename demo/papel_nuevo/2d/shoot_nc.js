// shoot_nc.js: igual que shoot.js pero SIN Chrome (Skia con @napi-rs/canvas). OUT, FPS, A, B y tiempos sueltos funcionan igual.
const fs=require('fs'),path=require('path'),vm=require('vm');const NC=require(process.env.NC||'/home/claude/nc/node_modules/@napi-rs/canvas');
NC.GlobalFonts.registerFromPath(__dirname+'/assets/Montserrat.ttf','M');
const [,,page,...ts]=process.argv;const mk=(w,h)=>NC.createCanvas(w,h);const C=mk(1080,1920);C.style={};
globalThis.window=globalThis;globalThis.document={getElementById:()=>C,createElement:()=>{const c=mk(8,8);c.style={};return c},fonts:{load:async()=>1,ready:Promise.resolve()},addEventListener(){}};globalThis.OffscreenCanvas=function(w,h){return mk(w,h)};globalThis.Path2D=NC.Path2D;
const VAR=s=>s.replace(/^\s*(const|let) /gm,'var ').replace(/([;}])(const|let) (?=\w+=(\(|\w+=>))/g,'$1var '); // dos dibujos con el mismo nombre: arranca de nuevo con var y gana el último
const corre=(s,f)=>{try{vm.runInThisContext(process.env.VAR?VAR(s):s,f)}catch(e){if(process.env.VAR||!/already been declared/.test(e.message))throw e;const r=require('child_process').spawnSync('node',process.argv.slice(1),{env:{...process.env,VAR:'1'},stdio:'inherit'});process.exit(r.status)}};
const h=fs.readFileSync(path.join(__dirname,page+'.html'),'utf8');for(const m of h.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g))corre(m[1]?fs.readFileSync(path.join(__dirname,m[1]),'utf8'):m[2],{filename:m[1]||page+'.html'});
(async()=>{await globalThis.ready;const d=`${__dirname}/fr/${process.env.OUT||page}`;fs.mkdirSync(d,{recursive:true});
const L=ts.length?ts.map(x=>[`test_${(+x).toFixed(2)}`,+x]):(()=>{const F=+(process.env.FPS||24),a=+(process.env.A||0),b=+(process.env.B||120);return[...Array(b-a)].map((_,i)=>[String(i+a).padStart(4,'0'),(i+a)/F])})();
for(const[n,t]of L){try{globalThis.dibuja(t)}catch(e){console.log('ERR',t,e.message,e.stack.split('\n')[1]);if(ts.length)continue;process.exit(1)}fs.writeFileSync(`${d}/${n}.jpg`,await C.encode('jpeg',95))}})();
