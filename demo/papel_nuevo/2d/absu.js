// absu.js (29/12): motor de los CONSEJOS ABSURDOS, versión rápida. Va después de cons.js, wojt.js, chan.js, cons2.js y perz.js.
// Una escena = lista de TOMAS atadas a palabras: tomas(q,[[segundo,dibujo,{e:entrada}],…]). Ninguna dura más de 1,3 s (lo mide papel.py controlar).
// {c:[…]} = cortes que la toma hace adentro (ruleta, personaje que envejece): cuentan como tomas nuevas. Usarlo solo si cambia TODO el cuadro.
// Entradas: 'w' barrido a la derecha, 'v' a la izquierda, 'z' golpe de zoom, 'b' desde abajo, 'g' giro, 'c' corte seco.
let TM={u:0,e:'c'};
const RITMO=[];                                  // [inicio de cada toma en segundos]: lo llena reg() y lo lee ritmo_nc.js
const reg=(i,L)=>{L.forEach(x=>{for(const c of[0,...(x[2]?.c||[])])RITMO.push(+(TL.T[i]+x[0]+c).toFixed(3))});return q=>{let j=0;while(j<L.length-1&&q>=L[j+1][0])j++;const[a,f,o={}]=L[j],u=Math.max(0,q-a);TM={u,e:o.e||'c'};const t=TL.T[i]+q+j*3.7;f(u,t,(L[j+1]?.[0]??dur(i))-a);
 if(o.e==='w'||o.e==='v'){const k=1-u/.12;if(k>0)vel(t,26,`rgba(255,255,255,${.55*k})`,o.e==='w'?1:-1)}
 if(o.e==='z'&&u<.16)lineas(u,'255,255,255',22,.5*(1-u/.16),540,820,560)}};
// cámara de la toma: de z0 a z1 en d segundos, más la entrada, el temblor (f) y un vaivén para que nunca quede quieta
function cm(z0,z1=z0,x=0,y=0,o={}){const u=TM.u,e=1-out(u/.17),s=(o.f??12)*Math.exp(-u*9),k=o.paso?Math.min(1,Math.floor(u/o.paso)*(o.salto||.5)):ss(u/(o.d||1));let X=x+s*S(u*88)+6*S(u*3.1),Y=y+s*Co(u*79)+5*S(u*2.3),z=L(z0,z1,k),r=(o.r||0)+.012*S(u*2.7);
 if(TM.e==='w')X-=1000*e;if(TM.e==='v')X+=1000*e;if(TM.e==='b')Y-=850*e;if(TM.e==='z')z*=1+.55*e;if(TM.e==='g'){r+=.9*e;z*=1+.5*e}setcam(X,Y,z,r)}
// el especialista, solo la cabeza (radio ~100): sale de cualquier lado menos de donde corresponde. neg = cuánto niega
function espCab(t,o={}){vosCara(t,{look:[4*S(t*3),2],lid:.3,mad:.7,brow:2,boca:'flat',pu:10,...o});G.shape(ctx,cat([[-58,42],[-26,30],[0,40],[26,30],[58,42],[42,58],[14,56],[0,52],[-14,56],[-42,58],[-58,42]],5),{fill:'#5a3a28',lw:5,seed:71000});
 for(const s of[-1,1]){ctx.strokeStyle='#14122e';ctx.lineWidth=8;ctx.fillStyle='rgba(200,235,255,.2)';ctx.beginPath();ctx.roundRect(s*39-37,-50,74,72,22);ctx.fill();ctx.stroke()}G.line(ctx,[[-3,-20],[3,-20]],{lw:8,color:'#14122e',seed:71001});
 G.shape(ctx,cat([[-104,-88],[0,-124],[104,-88],[104,-70],[0,-104],[-104,-70],[-104,-88]],5),{fill:'#3a3f55',lw:4,seed:71002});ell(0,-118,30,30,'#dfe8ee',71003,0,5,.2);ell(0,-118,11,11,'#8fa2ae',71004,0,4,.1)}
// dedo que dice que no; (x,y) = punta de la mano
const dedo=(x,y,s,t)=>vidr(x,y,.25*S(t*19),s,()=>{G.limb(ctx,[[10,30],[30,420]],{color:'#e3e9ec',lw:104,ink:INK,outline:7,seed:71010});ell(0,0,66,62,PIEL,71011,0,7,.25);G.limb(ctx,[[-14,-30],[-16,-150]],{color:PIEL,lw:40,ink:INK,outline:6,seed:71012});for(let i=0;i<3;i++)ell(8+i*22,-28+i*9,17,23,PIEL,71013+i,.2,5,.15)});
// n cosas en fila que laten desfasadas
const fila_=(n,f)=>{for(let i=0;i<n;i++)f(i,n>1?i/(n-1):.5)};
// llamas simples en (x,y), base abajo
function llama(x,y,s,t,sd=71030){for(const[k,c]of[[1,'#f0522a'],[.66,'#ffa62e'],[.36,'#ffe87a']]){const h=(150+26*S(t*23+sd))*k,w=60*k;G.shape(ctx,cat([[x-w*s,y],[x-w*.9*s,y-h*.45*s],[x-14*k*s+12*S(t*17)*s,y-h*s],[x+w*.5*s,y-h*.6*s],[x+w*s,y],[x-w*s,y]],5),{fill:c,lw:k===1?7:0,seed:sd})}}
// bañadera: lo que se dibuja en f queda metido adentro
function bania(x,y,s,t,f,o={}){vidr(x,y,o.r||0,s,()=>{sh(0,8,380,24,.35);if(f){ctx.save();ctx.beginPath();ctx.rect(-900,-2000,1800,1960);ctx.clip();f();ctx.restore()}for(const e of[-1,1])ell(e*260,-4,34,26,'#c9963a',71040+e,0,8,.2);G.shape(ctx,cat([[-370,-230],[370,-230],[330,-60],[240,-14],[-240,-14],[-330,-60],[-370,-230]],5),{fill:'#f7fafc',lw:13,seed:71042});G.rrect(ctx,-396,-262,792,44,22,{fill:'#fff',lw:11,seed:71043});for(let i=0;i<11;i++)ell(-340+i*68,-262-14*Math.abs(S(i*2+t*2)),46+i%3*8,40,'#fff',71044+i%4,0,6,.12)})}
// planeta visto desde el espacio
const espacio=t=>{sky([[0,'#0a0b2c'],[1,'#2a1c5a']]);estrellas(t,60,1500);layer(.4,()=>{ell(820,1500,430,430,'#3f8fd0',71050,0,10,.4);ell(720,1330,120,70,'#6fb84a',71051,.3,0,0);ell(930,1440,150,80,'#6fb84a',71052,-.3,0,0)})};
// lo usa papel.py controlar: cuánto dura cada toma
globalThis.ritmo=()=>[...RITMO.sort((a,b)=>a-b),TL.END];
