// node minic.cjs [ids…] → fr/minic/<id>.jpg (todas si no se pasan ids)
const http=require('http'),fs=require('fs'),path=require('path'),P=require('puppeteer-core');
(async()=>{const src=fs.readFileSync('minic.js','utf8'),V={};for(const m of src.matchAll(/^(\d+):\{v:'(\w+)'/gm))V[m[1]]=m[2];
const ids=process.argv.slice(2).length?process.argv.slice(2):Object.keys(V);
const pag=id=>fs.readFileSync(V[id]+'.html','utf8').replace('body{',"@font-face{font-family:GA;src:url(assets/gabarito.woff2);font-weight:800}body{").replace(/<script src="(estilos|run)\.js"><\/script>/g,'').trimEnd()+'<script src="minic.js"></script>';
const srv=http.createServer((q,r)=>{const u=new URL(q.url,'http://x');if(u.pathname==='/mini'){r.writeHead(200,{'content-type':'text/html'});return r.end(pag(u.searchParams.get('id')))}fs.readFile(path.join(__dirname,decodeURIComponent(u.pathname)),(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':{'.js':'text/javascript','.ttf':'font/ttf'}[path.extname(u.pathname)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>srv.on('listening',r));
const b=await P.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--no-proxy-server'],headless:true});fs.mkdirSync('fr/minic',{recursive:true});
for(const id of ids){const p=await b.newPage();p.on('pageerror',e=>console.log(id,'ERR',e.message));try{await p.goto(`http://127.0.0.1:${srv.address().port}/mini?id=${id}`);const u=await p.evaluate(async()=>{await window.ready;window.dibuja();return document.getElementById('c').toDataURL('image/jpeg',.94)});fs.writeFileSync(`fr/minic/${id}.jpg`,Buffer.from(u.split(',')[1],'base64'))}catch(e){console.log(id,'FALLA',e.message.slice(0,200))}await p.close()}
await b.close();srv.close()})();
