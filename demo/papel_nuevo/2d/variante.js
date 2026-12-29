// variante.js: la vuelta mensual de un video YA hecho, con OTRA ANIMACIÓN (29/12, Valentín: "animaciones levemente distintas", mismo guion).
// No cambia colores ni bordes: cambia cómo se mueven los personajes, los gestos, para qué lado miran y cómo filma la cámara.
// papel.py lo agrega al final del html solo si la carpeta es una variante. Los dibujos originales no se tocan.
// Anda con cualquier personaje escrito como f(x,y,s,t,o) (casi todos), con vos(x,y,o) y con roach(o). Versión nueva = una línea en E.
(()=>{const v=globalThis.VARIANTE;if(!v)return;
const E={
 espejo:   {espejo:()=>true,cam:['abre','lado','cierra'],z:.20,cuerpo:'balanceo'},
 cerca:    {espejo:i=>i%2===1,cam:['cara','cierra','cara','lado'],z:.28,cuerpo:'nervioso'},
 baile:    {espejo:()=>true,cam:['pulso'],z:.10,cuerpo:'baile'},
 exagerado:{espejo:i=>i%2===0,cam:['golpe','abre','golpe'],z:.18,cuerpo:'salto'}
}[v.estilo];if(!E)throw Error('variante: no existe '+v.estilo);
const ESC=typeof ES!=='undefined'?ES:VID.ES,CORTE=typeof ES!=='undefined'?T:VID.T,FIN=TL.END||CORTE[CORTE.length-1]+6,P=v.pulso||.55;
// golpes = cuándo empieza cada puteada (las palabras con asterisco del subtítulo); las pegadas cuentan una sola vez
const GOL=[];for(const c of SUB)for(const w of c.w)if(/\*/.test(w[0])&&w[1]-(GOL[GOL.length-1]??-9)>1.1)GOL.push(w[1]);
const golpe=(t,d)=>{for(const g of GOL)if(t>=g&&t<g+d)return(t-g)/d;return-1};
let ahora=0,esc=0,hondo=0,mide=null;
// ---- cuerpo: gira, salta y se aplasta alrededor de los pies
const CUERPO={
 balanceo:(t,i)=>({r:.05*S(t*2.3+i*2),dy:0,k:1+.022*S(t*4.6+i)}),
 nervioso:(t,i)=>{const g=golpe(t,.5);return{r:.022*S(t*6+i),dx:(g<0?1.2:9*(1-g))*S(t*46+i),dy:0,k:1+.028*S(t*7.5+i)}},
 baile:(t,i)=>{const b=t/P+i*.5,f=b%1;return{r:.07*S(PI*b),dx:12*S(PI*b),dy:-26*Math.abs(S(PI*f)),k:1-.055*Co(2*PI*f)}},
 salto:(t,i)=>{const g=golpe(t,.55);if(g<0)return{r:.02*S(t*2+i),dy:0,k:1+.03*S(t*3.4+i)};return g<.18?{dy:0,r:0,k:1-.17*S(PI/2*g/.18)}:g<.75?{dy:-78*S(PI*(g-.18)/.57),r:.09*S(PI*(g-.18)/.57)*(i%2?-1:1),k:1.09}:{dy:0,r:0,k:1-.10*S(PI*(g-.75)/.25)}}
}[E.cuerpo];
const FIJOS=/^(calen|celu|urna|jerin|tele|sudam|ventana|saca|copa|micro|subm|cua|coraz|anem|esto|alme|globoT|sate|dona|bam|carac|tortu|tresC|vampi)$/;
let n=0;const mueve=(x,y,s,f)=>{if(hondo||!esc_viva)return f();if(mide){const m=ctx.getTransform();mide.push([m.a*x+m.c*(y-210*s)+m.e,m.b*x+m.d*(y-210*s)+m.f])}
 const c=CUERPO(ahora,n++);hondo++;ctx.save();ctx.translate(x+(c.dx||0)*s,y+c.dy*s);ctx.rotate(c.r);ctx.scale(2-c.k,c.k);ctx.translate(-x,-y);try{return f()}finally{ctx.restore();hondo--}};
let esc_viva=false;
for(const k of Object.keys(globalThis)){let f;try{f=globalThis[k]}catch(e){continue}if(typeof f!=='function'||FIJOS.test(k))continue;const a=/^function \w+\(([^)]*)/.exec(Function.prototype.toString.call(f).slice(0,80));if(!a)continue;
 if(/^x,y,s,t\b/.test(a[1]))globalThis[k]=(x,y,s,...r)=>mueve(x,y,s,()=>f(x,y,s,...r));
 else if(k==='vos'&&/^x,y,/.test(a[1]))globalThis[k]=(x,y,o={},...r)=>mueve(x,y,o.s||1,()=>f(x,y,o,...r));
 else if(k==='roach')globalThis[k]=(o,...r)=>mueve(o.x||0,o.y||0,o.s||1,()=>f(o,...r))}
// ---- gestos: mira para otro lado, parpadea a destiempo y pone otra cara en cada puteada
if(typeof cara==='function'){const c0=globalThis.cara;globalThis.cara=(t,p,e={},sd)=>{const g=golpe(ahora,.6),q=(ahora*.37+(sd||0)*.13)%1,l=e.look||[5,2];
 const m={...e,look:[cl(l[0]+7*S(ahora*1.15+(sd||0)),-13,13),cl(l[1]+4*S(ahora*.8+1),-10,10)]};if(q<.035)m.lid=1;
 if(g>=0){const u=S(PI*g);m.ez=(e.ez||1)*(1+(E.cuerpo==='salto'?.3:.16)*u);m.lid=0;if(p.bx!==undefined&&u>.35)m.boca={balanceo:'risa',nervioso:'o',baile:'grin',salto:'o'}[E.cuerpo];m.brow=(e.brow||0)+10*u}
 return c0(t,p,m,sd)}}
// ---- cámara y espejo, escena por escena. Donde hay texto dibujado o un mapa no se espeja ni se acerca
const INFO=ESC.map(()=>({texto:false,foco:[540,1000]}));
const mira=()=>{const o=ctx.fillText;let hay=false;ctx.fillText=()=>{hay=true};esc_viva=true;ESC.forEach((f,i)=>{const a=i?CORTE[i-1]:0,b=CORTE[i]??FIN;hay=/mapa\(|sudam\(|bandera\(/.test(f.toString());const F=[];
 for(let t=a+.05;t<b;t+=.3){mide=[];n=0;ahora=t;ctx.save();G.setTime(t);try{f(t-a,t)}catch(e){}ctx.restore();const c=mide.filter(p=>p[0]>60&&p[0]<1020&&p[1]>300&&p[1]<1350);if(c.length)F.push(c[0])}
 INFO[i].texto=hay;if(F.length){F.sort((p,q)=>p[0]-q[0]);INFO[i].foco=F[F.length>>1]}});mide=null;esc_viva=false;ctx.fillText=o;ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,W,H)};
const lista=window.ready;window.ready=(async()=>{await lista;mira()})();
const suave=x=>{x=cl(x);return x*x*x*(x*(6*x-15)+10)};
function camara(i,q,t){const a=i?CORTE[i-1]:0,b=CORTE[i]??FIN,u=cl(q/(b-a)),I=INFO[i];let z=E.z,fx=I.foco[0],fy=1160,r=0,k=1; // el punto fijo queda cerca del piso: lo que se agranda sube y no se mete atrás del subtítulo
 const c=E.cam[(i+(v.n||0))%E.cam.length];
 if(c==='abre')k=1+z*(1-suave(q/1.1));
 else if(c==='cierra')k=1+z*suave(u*1.05);
 else if(c==='cara'){k=1+z*(1-suave((q-.9)/.9))+.10*suave((u-.5)*2)}
 else if(c==='lado'){k=1+z*.75;fx=I.texto?fx:L(120,960,suave(u*1.1))}
 else if(c==='pulso'){const f=(t/P)%1;k=1.05+z*.45*(1-f)**3;r=.014*S(PI*t/P/2)}
 else if(c==='golpe'){const g=golpe(t,.5);k=1.03+(g<0?0:z*(g<.12?g/.12:(1-(g-.12)/.88)**2));if(g>=0){r=.018*S(g*34)*(1-g)}}
 if(I.texto)return; // los carteles quedan donde estaban
 k+=2.2*Math.abs(r);ctx.translate(W/2,H/2);ctx.rotate(r);ctx.translate(-W/2,-H/2);ctx.translate(fx,fy);ctx.scale(k,k);ctx.translate(-fx,-fy);}
ESC.forEach((f,i)=>{ESC[i]=(q,t)=>{const g=t??q+(i?CORTE[i-1]:0);ahora=g;n=0;esc_viva=true;ctx.save();if(E.espejo(i)&&!INFO[i].texto){ctx.translate(W,0);ctx.scale(-1,1)}camara(i,q,g);try{return f(q,g)}finally{ctx.restore();esc_viva=false}}})
})();
