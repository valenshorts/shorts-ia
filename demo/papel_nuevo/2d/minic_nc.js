// minic_nc.js <id…>: miniatura estilo C sin Chrome (Skia). Un proceso por id porque cada video define sus propias funciones.
const fs=require('fs'),path=require('path'),vm=require('vm'),cp=require('child_process');
if(!process.env.UNA){for(const id of process.argv.slice(2)){const r=cp.spawnSync('node',[__filename,id],{env:{...process.env,UNA:'1'},encoding:'utf8'});process.stdout.write(r.stdout+r.stderr)}process.exit(0)}
const NC=require(process.env.NC||'/home/claude/nc/node_modules/@napi-rs/canvas');NC.GlobalFonts.registerFromPath(__dirname+'/assets/Montserrat.ttf','M');NC.GlobalFonts.registerFromPath(__dirname+'/assets/gabarito.woff2','GA');
const id=process.argv[2],src=fs.readFileSync(__dirname+'/minic.js','utf8'),m0=new RegExp(`^${id}:\\{v:'(\\w+)'`,'m').exec(src);if(!m0){console.log(id,'no está en minic.js');process.exit(1)}
const mk=(w,h)=>NC.createCanvas(w,h),C=mk(1080,1920);C.style={};globalThis.window=globalThis;globalThis.location={search:'?id='+id,href:'http://x/mini?id='+id};
globalThis.document={getElementById:()=>C,createElement:()=>{const c=mk(8,8);c.style={};return c},fonts:{load:async()=>1,ready:Promise.resolve()},addEventListener(){}};globalThis.OffscreenCanvas=function(w,h){return mk(w,h)};globalThis.Path2D=NC.Path2D;
const h=fs.readFileSync(path.join(__dirname,m0[1]+'.html'),'utf8').replace(/<script src="(estilos|run)\.js"><\/script>/g,'').trimEnd()+'<script src="minic.js"></script>';
const VAR=s=>s.replace(/^\s*(const|let) /gm,'var ').replace(/([;}])(const|let) (?=\w+=(\(|\w+=>))/g,'$1var '); // dos dibujos con el mismo nombre: arranca de nuevo con var y gana el último
const corre=(s,f)=>{try{vm.runInThisContext(process.env.VAR?VAR(s):s,f)}catch(e){if(process.env.VAR||!/already been declared/.test(e.message))throw e;const r=require('child_process').spawnSync('node',process.argv.slice(1),{env:{...process.env,VAR:'1'},stdio:'inherit'});process.exit(r.status)}};
for(const m of h.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g))corre(m[1]?fs.readFileSync(path.join(__dirname,m[1]),'utf8'):m[2],{filename:m[1]||'html'});
(async()=>{await globalThis.ready;globalThis.dibuja();fs.mkdirSync(__dirname+'/fr/minic',{recursive:true});fs.writeFileSync(`${__dirname}/fr/minic/${id}.jpg`,await C.encode('jpeg',94))})().catch(e=>{console.log(id,'FALLA',e.message);process.exit(1)});
