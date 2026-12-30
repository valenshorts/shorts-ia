// Miniatura estilo C (Valentin, 26/12): fondo crema, circulo de color, bicho dibujado a proposito y una palabra chica.
// sale:1 = el bicho asoma desde abajo, recortado por el circulo
// MINI[id] = {v: video de 2d/, w: palabra, c: color del circulo, f: dibujo (cualquier lugar: se mide y se centra solo), z: ajuste, fijo: transform}
const tq=.4;
const MINI={
208:{v:'cast',w:'¿vainilla?',c:'#ffc93c',f:()=>{castor(0,0,{t:tq,s:1,look:[0,2],lid:.35,brow:16,brow2:0,boca:.25,hA:[150,-250],hB:[-40,-150]});helado(168,-250,.62,tq)}},
209:{v:'lamp',w:'abuelita',c:'#ff8fa8',f:()=>lamp([[-420,300],[-330,170],[-190,130],[-90,60],[0,0]],2,tq,{look:[5,2],lid:.3,brow:16})},
210:{v:'fulm',w:'abrazame',c:'#7cc7f2',f:()=>pich(0,0,{t:tq,s:1.2,ez:1.2,rub:1,look:[2,2],ala:1})},
212:{v:'equi',w:'¿mamífero?',c:'#8fd08a',f:()=>equi(0,0,{t:tq,s:1.1,look:[4,2],lid:.35,brow:16,brow2:-2,leng:.6})},
213:{v:'term',w:'majestad',c:'#8d7bf2',f:()=>rei(0,0,1.1,tq,{l:760,r:190,look:[-4,3],lid:.4,brow:14,boca:'risa'})},
214:{v:'hien',w:'jefa',c:'#ff6b4a',f:()=>{hiena(0,0,{t:tq,s:1.1,rie:1,look:[4,2],lid:.35,brow:14,brow2:0})}},
215:{v:'bobb',w:'¿lombriz?',c:'#4cc3c0',f:()=>gus(0,0,[[-20,200],[-60,40],[50,-130],[-30,-300],[0,-430]],tq,{w:150,cs:1.6,man:.6,look:[2,2],lid:.25,brow:16,brow2:-2,boca:'risa'})},
216:{v:'ball',w:'respirá',c:'#ffb65c',f:()=>bal(0,0,1,tq,{sha:0,look:[4,4],lid:.35,risa:1,brow:16,rub:1})},
217:{v:'vaca',w:'perdón',c:'#8fd08a',f:()=>vaca(0,0,{t:tq,s:1.1,mas:1,lid:.35,look:[2,3],brow:16,brow2:-2})},
218:{v:'horm',w:'¿pica?',c:'#ffc93c',f:()=>hor(0,0,1.4,tq,{look:[4,2],brow:16,brow2:-2,lid:.35,agu:1,boca:'risa'})},
219:{v:'leop',w:'¿otra vez?',c:'#7a6cf0',f:()=>leo(0,0,{t:tq,s:1.1,look:[2,2],lid:.5,brow:18,brow2:4,hy:10})},
220:{v:'somb',w:'chau',c:'#ffc93c',f:()=>sil(0,0,{t:tq,s:1.2,corb:'#c8323c',look:[3,2],lid:.3,boca:'risa',hA:[130,-430],hB:[-100,-250]})},
221:{v:'micr',w:'contame',c:'#ff8f6b',f:()=>micro(0,0,1.3,tq,{lentes:1,look:[-3,3],lid:.35,brow:14,boca:'grin',hA:[190,60],hB:[-190,60]})},
224:{v:'chin',w:'¿dormís?',c:'#7a6cf0',f:()=>chi(0,0,1.5,tq,{go:.35,look:[2,2],lid:.35,brow:14,boca:'grin'})},
225:{v:'bono',w:'¿un besito?',c:'#ff8fa8',f:()=>bon(0,0,1.5,tq,{look:[2,2],lid:.35,boca:'grin',brow:16,brow2:4,hA:[170,-340],hB:[-110,-120],sA:1,encima:()=>corazon(175,-440,.9,'#e8304f',.15)})},
226:{v:'zorr',w:'inocente',c:'#8fd08a',f:()=>zor(0,0,1.3,tq,{look:[4,-3],lid:.3,brow:16,brow2:2,boca:'side',enc:()=>{ojota(92,78,.12,1.25,'#e23b3b',51041)}})},
227:{v:'cone',w:'¿chocolate?',c:'#ffb3cf',f:()=>con(0,0,1.5,tq,{look:[2,4],lid:.35,boca:'grin',brow:16,brow2:4,md:1,hA:[34,-210],hB:[-34,-210],encima:()=>{caca(0,-196,.62,tq,{v:0});for(const e of[-1,1])ell(e*42,-204,25,22,CB,57092+e,0,6,.2)}})},
228:{v:'wojt',w:'¡salud!',c:'#6fae5c',f:()=>oso(0,0,1.15,tq,{casco:1,look:[2,2],lid:.35,boca:'risa',rub:1,brow:12,hA:[190,-420],hB:[-150,-250],encima:()=>{chopp(215,-400,.95,tq,.8,.05);ell(190,-418,36,34,OS,56083,0,7,.25)}})},
229:{v:'tigr',w:'invisible',c:'#5fb65a',f:()=>tig(0,0,1.3,tq,{look:[2,2],lid:.35,boca:'grin',brow:6,brow2:16})},
230:{v:'elef',w:'¡socorro!',c:'#ffc93c',f:()=>{ele(0,0,1.15,tq,{look:[7,-5],ez:1.2,pena:1,boca:'o',brow:14});abeja(480,-640,1.1,tq,{dir:-1})}},
231:{v:'lobo',w:'gratis',c:'#5cc0ee',f:()=>lob(0,0,1.3,tq,{gafas:1,look:[2,2],lid:.25,boca:'grin',brow:14,brow2:4})},
232:{v:'toro',w:'daltónico',c:'#ff5a4e',f:()=>tor(0,0,1.4,tq,{look:[2,2],lid:.5,brow:16,brow2:2,boca:'flat'})},
233:{v:'chan',w:'gamer',c:'#7a6cf0',f:()=>{cha(0,0,1.3,tq,{look:[2,3],lid:.3,boca:'grin',brow:14});joy(500,-20,1.35,.2,0)}},
234:{v:'paul',w:'vidente',c:'#5cc0ee',f:()=>pul_(0,0,1.35,tq,{look:[2,2],lid:.35,boca:'grin',brow:16,brow2:4,b:{7:[180,-120]}})},
235:{v:'bala',w:'¿cuánto?',c:'#ff8f6b',f:()=>bal(0,0,1.9,tq,{look:[2,2],lid:.35,boca:'grin',brow:16,brow2:2})},
236:{v:'noel',w:'okupa',c:'#6fc08a',f:()=>{sillon(0,46,1.3);noel(0,0,tq,{s:1.25,sha:0,look:[3,2],lid:.35,brow:14,boca:'grin',fA:[120,-10],fB:[-120,-10],hA:[150,-300],hB:[-150,-300]})}},
237:{v:'perr',w:'jefe',c:'#5cc0ee',f:()=>dogj(0,0,tq,{s:1.35,look:[3,1],lid:.35,boca:'risa',brow:14,hA:[105,-200],hB:[-90,-220],enc2:()=>malet(105,-130,.95)})},
238:{v:'pand',w:'hola',c:'#ff6b5a',f:()=>pandu(0,0,1.4,tq,{look:[2,2],lid:.3,brow:14,brow2:4,boca:'risa',hA:[230,-260],hB:[-210,-60]})},
239:{v:'cama',w:'me voy',c:'#ffc93c',f:()=>cam_a(0,0,1.1,tq,{look:[-3,2],mad:.8,lid:.35,brow:6,boca:'flat',hB:[-250,-120],hA:[250,-130]})},
240:{v:'medi',w:'infiel',c:'#ff8fa8',f:()=>media(0,0,1.5,tq,{c2:'#e23b3b',look:[4,1],lid:.35,boca:'grin',brow:16,brow2:4})},
241:{v:'sueg',w:'¡sorpresa!',c:'#b48cf0',f:()=>SG(0,0,tq,{s:1.2,look:[2,2],lid:.35,mad:.5,brow:8,boca:'side',hA:[120,-360],hB:[-90,-230],enc2:()=>palo(124,-370,.25)})},
242:{v:'gps',w:'recalculando',c:'#ff8f6b',f:()=>gp(0,0,1.35,tq,{fl:0,cruz:1,enojo:.12,look:[-6,-3],mad:1,lid:.35,brow:6,boca:'flat'})},
243:{v:'gimn',w:'¿venís?',c:'#ffc93c',f:()=>gy(0,0,1.05,tq,{look:[2,3],lid:.35,brow:16,brow2:6,boca:'risa',hA:[320,-480],hB:[-270,-280]})},
244:{v:'espe',w:'ocupado',c:'#6fc08a',f:()=>espej(0,0,1.2,tq,()=>galan(0,40,1.05,tq,{look:[2,0],lid:.45}))},
245:{v:'anio',w:'me quedo',c:'#7a6cf0',f:()=>anio(0,0,1.5,tq,'2026',{look:[2,2],lid:.35,hA:[222,-120],hB:[-250,-90],enc:()=>sidra(218,-84,.5,.12)})},
246:{v:'mosc',w:'provecho',c:'#ffc93c',fijo:[-540,-1130],f:()=>{sang(560,1330,1.55,.4,.12,{plato:0});G.shape(ctx,cat([[420,1100],[520,1040],[700,1030],[850,1070],[880,1130],[850,1290],[806,1130],[770,1390],[716,1150],[660,1240],[600,1140],[520,1190],[420,1100]],6),{fill:VOM,stroke:'#75862a',lw:9,seed:71000});mos(400,1078,1.62,.4,{sha:0,look:[9,3],lid:.38,boca:'risa',brow:13,hr:.02})}},
247:{v:'cuc2',w:'¿muerta?',c:'#7a6cf0',fijo:[-600,-1130],f:()=>{roach({x:420,y:1330,t:.4,dist:60,mv:.5,s:1.45,cut:true,tilt:-.05});vidr(830,1400,.5,1.75,()=>head(0,0,0,1,.4,{look:[-7,-6],mouth:'mad',mad:1}))}},
248:{v:'pand2',w:'carnívoro',c:'#ff6b4a',fijo:[-540,-1010],f:()=>pan(540,1500,1.95,.4,{look:[8,-3],lid:.3,brow:16,brow2:4,boca:'side',rub:1,sha:0,hA:[70,-270],hB:[-90,-150],enc:()=>{vidr(40,84,1.15,.62,()=>bam(0,60,330,0,1,{hojas:1}))}})},
249:{v:'cala',w:'enamorado',c:'#5cc0ee',f:()=>cal(0,0,1.3,tq,{look:[2,2],lid:.35,boca:'grin',brow:14,brow2:4,rub:1,hA:[190,-150],hB:[-190,-150],enc:()=>{}})},
250:{v:'paya',w:'¿mamá?',c:'#4cc3c0',f:()=>pp(0,0,1.75,tq,{f:1,look:[2,2],lid:.35,boca:'grin',brow:14,enc:()=>peluca(96,-84,.95)})},
251:{v:'angu',w:'misterio',c:'#ffb65c',sale:1,fijo:[-20,90],k:.78,f:()=>an([[-160,1000],[-60,760],[110,560],[120,360],[30,180],[-6,60],[0,-60]],190,tq,{hs:1.55,look:[3,2],lid:.35,boca:'side',brow:14,brow2:-2,enc:()=>som(26,-78,1.02,-.08)})},
252:{v:'esca',w:'calentito',c:'#ff8f6b',f:()=>esb(0,0,1.4,tq,{sha:0,look:[4,2],lid:.35,mad:.4,brow:12,boca:'grin',ca:.06,hum:1})},
253:{v:'estr',w:'brillante',c:'#5cc0ee',f:()=>est(0,0,1.5,tq,{look:[2,2],lid:.3,boca:'risa',brow:14,rub:1})},
254:{v:'pato',w:'cordobés',c:'#8fd08a',f:()=>pat(0,0,1.5,tq,{look:[4,2],lid:.35,brow:14,brow2:-2,boca:.2,enc:()=>boina()})},
255:{v:'zang',w:'te amo',c:'#ff8fa8',f:()=>abe(0,0,1.5,tq,{vuela:0,look:[2,2],lid:.3,boca:'risa',brow:12,hA:[150,-60],hB:[-130,90],after:()=>corazon(175,-90,.8,'#e8303a',.15)})},
256:{v:'pere',w:'mañana',c:'#6fc08a',f:()=>{prz(0,410,1.5,tq,{hA:[132,-250],hB:[-132,-250],fA:[120,250],fB:[-120,250],lid:.6,boca:'sonr',bs:1.2,look:[2,2]})}},
257:{v:'jira',w:'petisa',c:'#ffc93c',sale:1,fijo:[0,-60],k:.85,f:()=>{jcue([[-90,1000],[-60,520],[0,60]],180,130,tq,{n:7});jcab(0,0,1.75,tq,{look:[2,6],lid:.35,brow:14,brow2:0,boca:'grin'})}},
258:{v:'ura',w:'inquilino',c:'#b48cf0',f:()=>urf(0,0,1.6,tq,{e:{look:[2,2],lid:.35,brow:14,brow2:2,boca:'grin'},hA:[150,-130],hB:[-150,-130]})},
259:{v:'pepi',w:'¿hay lugar?',c:'#4cc3c0',f:()=>pep(0,0,1.4,tq,{r:-.04,e:{lid:.35,look:[-4,2],boca:'side',brow:14,brow2:0}})},
260:{v:'gota',w:'divino',c:'#ffb3cf',f:()=>got(0,0,1.8,tq,{der:.55,e:{look:[2,3],lid:.35,brow:10}})},
261:{v:'poll',w:'cabezón',c:'#ff6b4a',f:()=>pol(0,0,1.6,tq,{w:1,mv:.2,ala:-.4})},
262:{v:'chic',w:'¿mamá?',c:'#ff9ac0',f:()=>obeb(0,0,1.6,tq,{gorro:1,look:[4,-7],ez:1.15,boca:'o'})},
263:{v:'cuna',w:'defectuoso',c:'#7fc0f0',f:()=>cajaC(0,0,1.4,tq,()=>cun(0,30,tq,{s:1,sha:0,look:[3,2],lid:.35,boca:'grin',hA:[190,-420],hB:[-190,-420]}))},
264:{v:'mila',w:'culpable',c:'#f2c84a',f:()=>milaP(0,0,1.3,tq,{mad:1,pena:-1.2,look:[2,0],boca:'side',hA:[320,-90],hB:[-320,40]})},
265:{v:'geor',w:'soltero',c:'#7fd0b0',f:()=>tor(0,0,1.4,tq,{sha:0,hx:270,hy:-320,e:{look:[2,3],lid:.45,boca:'side',brow:14,brow2:0}})},
266:{v:'tord',w:'mal padre',c:'#b48cf0',f:()=>paj(0,0,1.6,tq,{sha:0,pico:.4,e:{look:[3,3],lid:.4,brow:14,brow2:-2,boca:undefined}})},
267:{v:'lune',w:'¿feriado?',c:'#f2b82e',f:()=>dia(0,0,1.3,tq,'LUN',{mudo:1,len:1,ojo:1,sha:0,boca:'risa',hA:[230,-560],hB:[-240,-200]})},
268:{v:'rube',w:'gerente',c:'#7fb6d6',f:()=>vidr(0,0,0,2.2,()=>hcab(tq,{vin:1,look:[3,2],lid:.3,brow:10,boca:'grin'}))},
269:{v:'estu',w:'calentito',c:'#ffc93c',f:()=>{vosCara(tq,{col:'#ff6a2e',look:[0,-8],ez:1.12,pena:1,boca:'triste'});vidr(0,-138,-.06,.8,()=>{G.shape(ctx,cat([[-110,0],[-120,-90],[-70,-150],[70,-150],[120,-90],[110,0],[-110,0]],5),{fill:'#c9ccd6',lw:9,seed:78245});G.shape(ctx,cat([[108,-100],[170,-130],[190,-160],[204,-148],[180,-90],[112,-50]],4),{fill:'#c9ccd6',lw:8,seed:78246});G.limb(ctx,cat([[-80,-150],[-60,-230],[60,-230],[80,-150]],4),{color:'#22222c',lw:18,ink:INK,outline:4,seed:78247});ell(0,-156,20,16,'#22222c',78248,0,5,.2)})}},
};
const ID=+new URLSearchParams(location.search).get('id'),M_=MINI[ID];
const fit=(s,f,mx,z0)=>{let z=z0;do{ctx.font=f.replace('Z',z);if(ctx.measureText(s).width<=mx)break;z-=2}while(z>40);return z};
window.ready=(async()=>{for(const f of['800 40px GA','800 40px M','900 40px M'])await document.fonts.load(f);G.initTextures()})();
window.dibuja=()=>{G.setTime(tq);setcam(0,0,1);const lim=()=>{ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.filter='none';ctx.shadowColor='transparent';ctx.letterSpacing='0px'};lim();
 let T=M_.fijo&&{k:M_.k||.74,x:M_.fijo[0],y:M_.fijo[1]};
 if(!T){ctx.clearRect(0,0,W,H);const m=.3;ctx.save();ctx.translate(540,960);ctx.scale(m,m);M_.f();ctx.restore();lim();const d=ctx.getImageData(0,0,W,H).data;let a=W,b=H,c=0,e=0;for(let y=0;y<H;y+=2)for(let x=0;x<W;x+=2)if(d[(y*W+x)*4+3]>215){if(x<a)a=x;if(x>c)c=x;if(y<b)b=y;if(y>e)e=y}
  T={k:Math.min(900/((c-a)/m),850/((e-b)/m))*(M_.z||1),x:-((a+c)/2-540)/m+(M_.dx||0),y:-((b+e)/2-960)/m+(M_.dy||0)}}
 sky([[0,'#fbf3e4'],[1,'#f3e4c8']]);ctx.fillStyle=M_.c;ctx.beginPath();ctx.arc(540,1010,440,0,7);ctx.fill();
 ctx.save();if(M_.sale){ctx.beginPath();ctx.rect(0,0,W,1010);ctx.arc(540,1010,440,0,PI);ctx.clip()}ctx.translate(540,1010);ctx.scale(T.k,T.k);ctx.translate(T.x,T.y);M_.f();ctx.restore();lim();
 ctx.textAlign='center';ctx.textBaseline='alphabetic';ctx.letterSpacing='-3px';fit(M_.w,'800 Zpx GA',760,150);ctx.fillStyle='#231a26';ctx.fillText(M_.w,540,430);
 ctx.font='800 22px M';ctx.letterSpacing='7px';ctx.fillStyle='rgba(35,26,38,.45)';ctx.fillText('BOLUDATOS',543,1650);ctx.letterSpacing='0px'};
