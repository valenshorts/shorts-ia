const {spawn}=require('child_process'),http=require('http'),fs=require('fs'),path=require('path');
const P=require(process.env.PP||'puppeteer-core');
(async()=>{const [,,page,...ts]=process.argv;const srv=http.createServer((q,r)=>{fs.readFile(path.join(__dirname,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{if(e){r.writeHead(404);return r.end()}const x=path.extname(q.url);r.writeHead(200,{'content-type':{'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.ttf':'font/ttf'}[x]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>srv.on('listening',r));
const b=await P.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--no-proxy-server'],headless:true,protocolTimeout:600000});const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log('LOG',m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/${page}.html`);await p.evaluate(()=>window.ready);
if(process.env.REV){console.log(await p.evaluate(()=>window.revisa()));await b.close();srv.close();return}
const d=`/home/claude/m/fr/${process.env.OUT||page}`;fs.mkdirSync(d,{recursive:true});const L=ts.length?ts.map(x=>[`test_${(+x).toFixed(2)}`,+x]):(()=>{const F=+(process.env.FPS||24),a=+(process.env.A||0),b=+(process.env.B||120);return[...Array(b-a)].map((_,i)=>[String(i+a).padStart(4,'0'),(i+a)/F])})();
for(const [n,t] of L){const u=await p.evaluate(t=>{window.dibuja(t);return document.getElementById('c').toDataURL('image/jpeg',.95)},t);fs.writeFileSync(`${d}/${n}.jpg`,Buffer.from(u.split(',')[1],'base64'))}
await b.close();srv.close()})().catch(e=>{console.log(e);process.exit(1)});
