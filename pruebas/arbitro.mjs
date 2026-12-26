// Árbitro independiente: juega partidos bot contra bot con motor.js y recalcula aparte cada punto y cada baza.
import fs from 'fs'; import vm from 'vm';
const [,, dir, N='2000', ...sem] = process.argv;
const src = fs.readFileSync(dir + '/motor.js', 'utf8') + ';globalThis.Truco=Truco;';
vm.runInThisContext(src);
const F = c => c.n===1&&c.p==='e'?14:c.n===1&&c.p==='b'?13:c.n===7&&c.p==='e'?12:c.n===7&&c.p==='o'?11:({3:10,2:9,1:8,12:7,11:6,10:5,7:4,6:3,5:2,4:1})[c.n];
const v = c => c.n>=10?0:c.n;
const env = m => { let b=0; for(const a of m){b=Math.max(b,v(a));for(const c of m) if(a!==c&&a.p===c.p) b=Math.max(b,20+v(a)+v(c));} return b; };
const err = {}; const E = (k,x) => { (err[k] ||= []).push(x); };
let manos=0, cuenta={}; const ini=Date.now(); let fines=0, pasos=0;
const RIV = [{bluff:1.6,envido:1.5},{bluff:.6,envido:0}];
for (let g=0; g<+N; g++) {
  const meta = g%2?15:30, flor = g%4>1;
  const P = new Truco.Partida({ meta, flor, nombres:['A','B'] });
  let M; const nueva = () => { M = { ini: P.inicial.map(m=>m.map(c=>({...c}))), base:[...P.pts], envP:[0,0], cad:null, por:null, truco:0, pend:null, fl:false, jug:[[],[]], maz:null, noq:null }; manos++;
    const ids=new Set(M.ini.flat().map(c=>c.n+c.p)); if(ids.size!==6) E('cartas repetidas',g); };
  nueva();
  P.on(ev => {
    cuenta[ev.tipo+(ev.txt?':'+ev.txt:'')] = (cuenta[ev.tipo+(ev.txt?':'+ev.txt:'')]||0)+1;
    if (ev.tipo==='mano') nueva();
    if (ev.tipo==='jugada') { M.jug[ev.j].push(ev.c); if(!M.ini[ev.j].some(c=>c.id===ev.c.id)) E('carta que no tenia',g); }
    if (ev.tipo==='canto') { const t=ev.txt.replace('PRIMERO ','');
      if (/ENVIDO/.test(t)) { if (M.jug[ev.j].length&&!M.cad) E('envido tras tirar',[g,ev]); if(/PRIMERO/.test(ev.txt)) M.pend=null; (M.cad ||= []).push(t); M.por=ev.j; M.enEnv=true; if (M.ini[ev.j].every(c=>c.p===M.ini[ev.j][0].p)&&flor) E('envido con flor',g); }
      if (/^(TRUCO|RETRUCO|VALE)/.test(t)) { const n={'TRUCO!':1,'RETRUCO!':2,'VALE CUATRO!':3}[t]; if (n!==(M.pend?M.pend.n:M.truco)+1) E('canto fuera de orden',[g,t,M.truco,M.pend]); if(M.pend) M.truco=M.pend.n; 
        const o=1-ev.j; if (M.jug[o].length===3&&M.jug[o][2].n===4) E('truco al ultimo 4',g); if(M.truco>0&&M.ult===ev.j&&!M.pend) E('sube el que no puede',g); M.pend={n,por:ev.j}; M.ult=ev.j; }
      if (t==='QUIERO') { if(M.enEnv){M.enEnv=false;M.envQ=true;} else {M.truco=M.pend.n;M.pend=null;} }
      if (t==='NO QUIERO') { if(M.enEnv){M.enEnv=false; const c=M.cad; let p=0; for(const x of c.slice(0,-1)) p+=x==='ENVIDO!'?2:3; M.envP[M.por]+=Math.max(1,p); M.envHecho=true;} else M.noq=1-ev.j; }
      if (t==='ME VOY AL MAZO') M.maz=ev.j;
      if (/FLOR/.test(t)) { M.enEnv=false; M.cad=null; M.fl=true; }
    }
    if (ev.tipo==='flor') { const f=M.ini.map(m=>flor&&m.every(c=>c.p===m[0].p)?20+m.reduce((s,c)=>s+v(c),0):-1); const w=f[0]>f[1]?0:f[1]>f[0]?1:P.manoDe; if(ev.gana!==w) E('flor mal ganada',g); const p=f[0]>=0&&f[1]>=0?6:3; if(ev.p!==p) E('flor mal pagada',g); M.envP[w]+=p; }
    if (ev.tipo==='envido') { const e=M.ini.map(env); const w=e[0]>e[1]?0:e[1]>e[0]?1:P.manoDe; if(ev.gana!==w) E('envido mal ganado',[g,e,ev]); let q=0; for(const x of M.cad) q+=x==='ENVIDO!'?2:x[0]==='R'?3:0; if(M.cad.includes('FALTA ENVIDO!')) q=meta-Math.max(...M.base); if(ev.q!==q) E('envido mal pagado',[g,M.cad,ev.q,q]); M.envP[w]+=q; }
    if (ev.tipo==='finmano') {
      let w,p;
      if (M.maz!==null) { w=1-M.maz; p=M.truco+1; const sinEnv=!M.cad&&!M.fl&&!M.jug[M.maz].length; if (sinEnv&&M.truco===0) p+=1; }
      else if (M.noq!==null) { w=M.noq; p=M.pend.n; }
      else { const r=[0,1,2].filter(k=>M.jug[0][k]&&M.jug[1][k]).map(k=>{const a=F(M.jug[0][k]),b=F(M.jug[1][k]);return a>b?0:b>a?1:'p'}); const c0=r.filter(x=>x===0).length,c1=r.filter(x=>x===1).length;
        w = c0>c1?0:c1>c0?1:(r.find(x=>x!=='p')??P.manoDe); if (c0===c1&&r.length===2) E('termino antes',g); p=M.truco+1; }
      if (w!==ev.gana) E('mano mal ganada',[g,ev.gana,w]); if (p!==ev.p) E('mano mal pagada',[g,ev.p,p,M.truco,M.maz,M.jug.map(x=>x.length)]);
      M.manoP={w,p};
    }
  });
  let n=0;
  while(!P.fin && n++<5000) { pasos++;
    if (P.manoTerminada) { const e=[0,1].map(j=>M.base[j]+M.envP[j]+(M.manoP.w===j?M.manoP.p:0)); if(e[0]!==P.pts[0]||e[1]!==P.pts[1]) E('puntaje',[g,e,P.pts]); P.siguiente(); continue; }
    const j=P.quienActua(), op=P.opciones(j); if(!op.length){E('trabado',g);break;}
    if (!op.includes('jugar')&&P.turno===undefined) E('turno',g);
    if(op.includes('mejores')) op.splice(op.indexOf('buenas'),1);
    let d = Math.random()<.35 ? (o=>o==='jugar'?{tipo:o,arg:Math.floor(Math.random()*P.cartas[j].length)}:{tipo:o})(op[Math.floor(Math.random()*op.length)]) : Truco.bot(P,j,1,RIV[j]);
    if(!d||!P.accion(j,d.tipo,d.arg)) { E('accion rechazada',[g,d,op]); break; }
  }
  if(P.fin) { fines++; const e=[0,1].map(j=>M.base[j]+M.envP[j]+(M.manoP&&M.manoP.w===j?M.manoP.p:0)); if(e[0]!==P.pts[0]||e[1]!==P.pts[1]) E('puntaje final',[g,e,P.pts]); if(P.pts[P.fin.gana]<meta) E('fin sin llegar',g); if(P.pts[1-P.fin.gana]>=meta) E('los dos llegaron',[g,P.pts]); } else E('sin fin',g);
}
console.log({partidos:fines,manos,seg:(Date.now()-ini)/1000}); console.log(cuenta);
for (const k in err) console.log('ERROR',k,err[k].length,JSON.stringify(err[k].slice(0,3)));
