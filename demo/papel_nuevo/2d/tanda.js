// tanda.js (tanda 27-31/12): tiempos atados a las PALABRAS de la voz + cuadrupedo articulado + decorados
const nrm=s=>s.toLowerCase().replace(/ñ/g,'n').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9ñ]/g,'');
// k(escena,'palabra',n): segundo (relativo a la escena) en que arranca esa palabra
function k(i,w,n=0){const a=TL.T[i],l=TL.W.filter(q=>q[0]===i&&q[2]===nrm(w));if(!l.length)throw Error('no esta '+w+' en '+i);return l[Math.min(n,l.length-1)][1]-a}
const dur=i=>(TL.T[i+1]??TL.END)-TL.T[i];
const en=(q,a,d=.3,p=1.3)=>q<a?0:Math.max(.001,bk((q-a)/d,p)); // entrada con rebote
const sac=(q,a,f=26,v=6)=>{const s=f*hit(q,a,v);return[s*S(q*85),s*Co(q*77)]};
function rayos(c='rgba(255,255,255,.16)',t=0,x=540,y=760,n=14){for(let i=0;i<n;i++){ctx.save();ctx.translate(x,y);ctx.rotate(i*2*PI/n+t*.25);ctx.fillStyle=c;ctx.beginPath();ctx.moveTo(0,0);ctx.lineTo(-100,-1800);ctx.lineTo(100,-1800);ctx.fill();ctx.restore()}}
function confeti(t,n=30,C=['#ff5f86','#5fb0e2','#fff','#8fdc3a','#ffd22e']){for(let i=0;i<n;i++){const u=(t*.45+i*.0417)%1;ctx.save();ctx.translate((i*173%1080)+30*S(t*3+i),-60+1500*u);ctx.rotate(t*5+i);ctx.fillStyle=C[i%C.length];ctx.fillRect(-11,-6,22,12);ctx.restore()}}
function piso(y,c,o={}){G.shape(ctx,cat([[-2600,y-6],[-900,y-14],[300,y-4],[1300,y-12],[3400,y-6]],5).concat([[3400,3400],[-2600,3400]]),{fill:c,lw:o.lw??7,seed:o.sd||40010,stroke:o.st||'rgba(20,10,6,.55)'})}
function sol(x,y,r=70,c='#fff4b8',h='rgba(255,250,210,.9)'){radial(x,y,r*5,h,'rgba(255,245,200,0)');ell(x,y,r,r,c,40020,0,0,.06)}
function luna(x,y,r=70){radial(x,y,r*4,'rgba(220,230,255,.5)','rgba(200,215,255,0)');ell(x,y,r,r,'#f2f0de',40022,0,0,.1);for(const[a,b,c]of[[-.3,-.2,.2],[.25,.3,.15],[.3,-.35,.12]])ell(x+a*r,y+b*r,c*r,c*r,'#d8d6c2',40023,0,0,0)}
function nubes(t,y=280,a=.85,c='255,255,255'){ctx.fillStyle=`rgba(${c},${a})`;for(let i=0;i<4;i++){const x=(i*430+t*22)%1700-280,yy=y+(i%2)*130;ctx.beginPath();ctx.ellipse(x,yy,120,32,0,0,7);ctx.ellipse(x+50,yy-26,72,40,0,0,7);ctx.ellipse(x-46,yy-14,54,28,0,0,7);ctx.fill()}}
function estrellas(t,n=46,h=760){for(let i=0;i<n;i++){ctx.fillStyle=`rgba(255,255,255,${.3+.5*Math.abs(S(t*2+i))})`;ctx.beginPath();ctx.arc(i*197%1080,(i*113)%h,2+i%3,0,7);ctx.fill()}}
function cuarto(t,o={}){const a=o.a||'#f2d9b8',b=o.b||'#dcae86';sky([[0,a],[1,b]]);layer(1,()=>{for(let i=-3;i<12;i++){ctx.fillStyle=o.r||'rgba(180,110,80,.13)';ctx.fillRect(i*200,-900,90,900+(o.y||1230))}piso(o.y||1230,o.p||'#8a5a34');G.rrect(ctx,-1600,(o.y||1230)-34,4400,30,4,{fill:o.z||'#f4e6cf',lw:6,seed:40030})})}
function ventana(x,y,s,t,noche=1){vidr(x,y,0,s,()=>{G.rrect(ctx,-150,-170,300,340,10,{fill:'#7a4a2a',lw:10,seed:40040});ctx.save();ctx.beginPath();ctx.rect(-126,-146,252,292);ctx.clip();const g=ctx.createLinearGradient(0,-146,0,146);g.addColorStop(0,noche?'#0c1638':'#8fd0f2');g.addColorStop(1,noche?'#3a3a78':'#e8f6fb');ctx.fillStyle=g;ctx.fillRect(-126,-146,252,292);if(noche){ell(50,-60,34,34,'#f2f0de',40041,0,0,.1);for(let i=0;i<9;i++){ctx.fillStyle='rgba(255,255,255,.8)';ctx.fillRect(-110+i*61%230,-130+i*83%240,4,4)}}ctx.restore();G.line(ctx,[[0,-146],[0,146]],{lw:14,color:'#7a4a2a',seed:40042});G.line(ctx,[[-126,0],[126,0]],{lw:14,color:'#7a4a2a',seed:40043})})}
// gotas/sudor/zeta
function gota(x,y,s=1,c='#8fd4f2',r=0,sd=40050){vidr(x,y,r,s,()=>G.shape(ctx,cat([[0,-26],[16,2],[12,20],[0,26],[-12,20],[-16,2],[0,-26]],5),{fill:c,lw:5,seed:sd}))}
function zetas(t,x,y,s=1){for(let i=0;i<3;i++){const u=(t*.5+i*.33)%1;ctx.save();ctx.translate(x+120*u*s+20*S(t*2+i),y-260*u*s);ctx.rotate(.2*S(t*2+i));ctx.globalAlpha=S(u*PI);const z=(26+34*u)*s;G.line(ctx,[[-z/2,-z/2],[z/2,-z/2],[-z/2,z/2],[z/2,z/2]],{lw:9*s,color:'#fff',seed:40060+i});ctx.restore()}}
function tapa(x,y,w,h,c,r=0,sd=40070,rr=12,lw=9){vidr(x,y,r,1,()=>G.rrect(ctx,-w/2,-h/2,w,h,rr,{fill:c,lw,seed:sd}))}
// cara generica: o={ex:[x1,x2],ey,rx,ry,pu,bx,by,bs,par,iris,cc}; e=expresion {look,lid,mad,pena,brow,brow2,boca,ez}
function cara(t,p,e={},sd=40100){const ez=e.ez||1;p.ex.forEach((x,i)=>{ojo(x,p.ey,{rx:p.rx*ez,ry:(p.ry||p.rx*1.1)*ez,look:(e.look||[5,2]).map(v=>v*(p.rx/28)),lid:e.lid||0,pu:p.pu||p.rx*.4,sd:sd+i,par:p.par,iris:p.iris,lw:p.lw||6});if(e.mad||e.pena||e.brow||p.cj)ceja(x,p.ey-p.rx*1.25-(ez-1)*p.rx,p.rx*.95,(e.mad||0)-(e.pena||0),(i?(e.brow2??e.brow):e.brow)||0,i?-1:1,{lw:p.cl||11,sd:sd+4+i,c:p.cc||INK})});if(p.bx!==undefined)boca(p.bx,p.by,e.boca||'side',t,p.bs||1,sd+8)}
// cuadrupedo mirando a la derecha. pies en (x,y). d:{rx,ry,col,pl(largo pata),pw,pc,pc2,pie,cola(fn),lomo(fn sobre cuerpo recortado),hx,hy,cab(fn),sep}
function cua(x,y,s,t,d,o={}){vidr(x,y,o.rot||0,s,()=>{ctx.scale((o.dir||1)*(1+.12*(o.sq||0)),1-.3*(o.sq||0));if(o.sha!==0)sh(0,6,d.rx*1.25,24,.38);const w=o.w||0,mv=o.mv||0,ech=o.ech||0,b=-9*Math.abs(S(w))*mv+3*S(t*2.6),pl=d.pl*(1-.78*ech),cy=-pl-d.ry*.62+b,se=d.sep||.62;
 const pata=(px,n,ph)=>{const hx=px,hy=cy+d.ry*.35,off=o.pf?o.pf(n,px>0):null,fx=off?off[0]:px+(n?8:-10)+mv*pl*.55*S(w+ph)+(ech?(px>0?70:50)*ech:0),fy=off?off[1]:-mv*pl*.28*Math.max(0,Co(w+ph));const kx=(hx+fx)/2+(px>0?10:-14)*(1+mv),ky=(hy+fy-10)/2;G.limb(ctx,[[hx,hy],[kx,ky],[fx,fy-14]],{color:n?d.pc:d.pc2,lw:d.pw*(n?1:.92),ink:INK,outline:6,seed:40200+n+(px>0?2:0)});if(d.pie)d.pie(fx,fy,n);else ell(fx+8,fy-12,d.pw*.62,d.pw*.38,n?d.pc:d.pc2,40204+n,0,6,.2)};
 const A=-d.rx*se,B=d.rx*se;if(d.cola){ctx.save();ctx.translate(-d.rx*.92,cy-d.ry*.25);d.cola(t,o);ctx.restore()}
 pata(A+24,0,PI);pata(B+20,0,0);
 const P=d.forma?d.forma(cy):cat([[-d.rx,cy],[-d.rx*.82,cy-d.ry*.78],[-d.rx*.3,cy-d.ry],[d.rx*.35,cy-d.ry*.95],[d.rx*.86,cy-d.ry*.8],[d.rx,cy],[d.rx*.8,cy+d.ry*.75],[d.rx*.2,cy+d.ry],[-d.rx*.45,cy+d.ry*.95],[-d.rx*.86,cy+d.ry*.7],[-d.rx,cy]],7);
 const Q=G.shape(ctx,P,{fill:o.col||d.col,lw:9,seed:40210});ctx.save();ctx.beginPath();G.path(ctx,Q,true);ctx.clip();if(d.lomo){ctx.translate(0,cy);d.lomo(t,o);ctx.translate(0,-cy)}ctx.restore();ctx.save();ctx.translate(0,cy);shade(Q.map(p=>[p[0],p[1]-cy]),d.ry,.42);ctx.restore();
 pata(A,1,0);pata(B,1,PI);if(o.panza)o.panza(cy);
 ctx.save();ctx.translate(d.hx+(o.hx||0),cy+d.hy+(o.hy||0)+4*S(t*2.6+1));ctx.rotate(o.hr||0);d.cab(t,o);if(o.enc)o.enc();ctx.restore();if(o.after)o.after(cy)})}
// chispas de asombro, lineas de velocidad
function vel(t,n=16,c='rgba(255,255,255,.5)',d=1){for(let i=0;i<n;i++){const y=160+(i*137)%1150,u=((t*2.6+i*.27)%1),x=d>0?1300-1700*u:-300+1700*u;ctx.strokeStyle=c;ctx.lineWidth=5+i%3*2;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+(180+i%4*50)*d,y);ctx.stroke()}}
function calor(t,x,y,n=3,c='rgba(255,255,255,.8)'){for(let i=0;i<n;i++){const u=(t*.9+i/n)%1;ell(x+30*S(i*2+t*2),y-170*u,16+22*u,14+20*u,c.replace(/[\d.]+\)$/,(.8*(1-u)).toFixed(2)+')'),40300+i,0,0,.03)}}
const bandera=(x,y,s,cs,sd=40320,v=0,sol_=0)=>vidr(x,y,0,s,()=>{const h=120/cs.length;cs.forEach((c,i)=>{ctx.fillStyle=c;v?ctx.fillRect(-90+i*180/cs.length,-60,180/cs.length+1,120):ctx.fillRect(-90,-60+i*h,180,h+1)});if(sol_)ell(0,0,14,14,'#f2b83a',sd+3,0,3,0);G.shape(ctx,G.polyPts([[-90,-60],[90,-60],[90,60],[-90,60]]),{lw:7,seed:sd})});
var VID;const pel=(ES,o={})=>({T:TL.T.slice(1),END:TL.END,ES,est:'A',col:'20,12,10',...o});
