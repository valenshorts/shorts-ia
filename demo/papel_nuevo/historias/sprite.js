// sprite.js <bicho> <salida> <segundos> <fps> <ancho max> <alto max>: el bicho moviendose, con fondo transparente (PNG por cuadro).
// Un proceso por bicho, como minic_nc.js: cada video define sus propias funciones. Lee todo de /home/claude/m (papel.py taller).
const fs=require('fs'),path=require('path'),vm=require('vm');const M=process.env.M||'/home/claude/m';
const NC=require((process.env.NC||'/home/claude/nc')+'/node_modules/@napi-rs/canvas');NC.GlobalFonts.registerFromPath(M+'/assets/Montserrat.ttf','M');NC.GlobalFonts.registerFromPath(M+'/assets/gabarito.woff2','GA');
const[,,id,out,dur,fps,mw,mh]=process.argv,src=fs.readFileSync(__dirname+'/bichos.js','utf8').replace(/^if\(typeof module.*$/m,'');
const v=new RegExp(`^${id}:\\{v:'(\\w+)'`,'m').exec(src);if(!v){console.log(id,'no esta en bichos.js');process.exit(1)}
const mk=(w,h)=>NC.createCanvas(w,h),C=mk(1080,1920);C.style={};globalThis.window=globalThis;globalThis.location={search:'',href:'http://x/h'};
globalThis.document={getElementById:()=>C,createElement:()=>{const c=mk(8,8);c.style={};return c},fonts:{load:async()=>1,ready:Promise.resolve()},addEventListener(){}};globalThis.OffscreenCanvas=function(w,h){return mk(w,h)};globalThis.Path2D=NC.Path2D;
const h=fs.readFileSync(`${M}/${v[1]}.html`,'utf8').replace(/<script src="(estilos|run)\.js"><\/script>/g,'').trimEnd();
const VAR=s=>s.replace(/^\s*(const|let) /gm,'var ').replace(/([;}])(const|let) (?=\w+=(\(|\w+=>))/g,'$1var ');
const corre=(s,f)=>{try{vm.runInThisContext(process.env.VAR?VAR(s):s,f)}catch(e){if(process.env.VAR||!/already been declared/.test(e.message))throw e;const r=require('child_process').spawnSync('node',process.argv.slice(1),{env:{...process.env,VAR:'1'},stdio:'inherit'});process.exit(r.status)}};
for(const m of h.matchAll(/<script(?: src="([^"]+)")?>([\s\S]*?)<\/script>/g))corre(m[1]?fs.readFileSync(path.join(M,m[1]),'utf8'):m[2],{filename:m[1]||'html'});
corre(src+`
;globalThis.__f=BICHOS['${id}'].f;globalThis.__lim=()=>{ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.filter='none';ctx.shadowColor='transparent';ctx.letterSpacing='0px'};globalThis.__pinta=(t,k,x,y)=>{G.setTime(t);setcam(0,0,1);__lim();ctx.clearRect(0,0,W,H);ctx.save();ctx.translate(x,y);ctx.scale(k,k);__f(t);ctx.restore();__lim()};globalThis.__ctx=ctx;globalThis.__G=G`,{filename:'bichos.js'});
(async()=>{__G.initTextures();const N=Math.round(dur*fps),m=.3;let a=1e9,b=1e9,c=-1,e=-1;
 for(let i=0;i<10;i++){__pinta(i/10*dur,m,540,960);const d=__ctx.getImageData(0,0,1080,1920).data;for(let y=0;y<1920;y+=2)for(let x=0;x<1080;x+=2)if(d[(y*1080+x)*4+3]>10){if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>e)e=y}}
 if(c<0)throw Error('no dibuja nada');const w=(c-a)/m+24,hh=(e-b)/m+24,k=Math.min(mw/w,mh/hh),sw=Math.ceil(w*k),sh=Math.ceil(hh*k),ox=(540-a)/m+12,oy=(960-b)/m+12;
 fs.mkdirSync(out,{recursive:true});for(let i=0;i<N;i++){__pinta(i/fps,k,ox*k,oy*k);const s=mk(sw,sh);s.getContext('2d').drawImage(C,0,0,sw,sh,0,0,sw,sh);fs.writeFileSync(`${out}/${i}.png`,await s.encode('png'))}
 fs.writeFileSync(`${out}/m.json`,JSON.stringify({w:sw,h:sh,n:N}));console.log(id,sw+'x'+sh,N)})().catch(e=>{console.log(id,'FALLA',e.stack);process.exit(1)});
