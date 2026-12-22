// kit.js: papel nuevo. Personaje articulado, capas con profundidad, luz y texto. Reutilizable en otros videos.
const G=globalThis.G,cv=document.getElementById('c'),ctx=cv.getContext('2d'),W=1080,H=1920,PI=Math.PI,S=Math.sin,Co=Math.cos;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),L=(a,b,t)=>a+(b-a)*t,ss=x=>{x=cl(x);return x*x*(3-2*x)},out=x=>1-(1-cl(x))**3,inn=x=>cl(x)**3,bk=(x,k=2)=>{x=cl(x)-1;return 1+(k+1)*x**3+k*x*x},R=(t,a,d)=>cl((t-a)/d),hit=(t,a,k=8)=>t<a?0:Math.exp(-(t-a)*k);
const GY=1240,INK='#120803',BR='#8a4720',BD='#3A1A0A',BM='#5A2A12',YEL='#FFD22E';
let cam={x:0,y:0,z:1,r:0};
function setcam(x,y,z,r=0){cam={x,y,z,r}}
function layer(d,f,o={}){ctx.save();const k=1+(cam.z-1)*(o.zd??d);ctx.translate(W/2,960);ctx.rotate(cam.r);ctx.scale(k,k);ctx.translate(-W/2-cam.x*d,-960-cam.y*d);f();ctx.restore()}
function blur(n,f){ctx.save();ctx.filter=`blur(${n}px)`;f();ctx.restore()}
function sky(stops){const g=ctx.createLinearGradient(0,0,0,H);stops.forEach(([p,c])=>g.addColorStop(p,c));ctx.fillStyle=g;ctx.fillRect(-200,-200,W+400,H+400)}
function radial(x,y,r,c0,c1,op='source-over'){ctx.save();ctx.globalCompositeOperation=op;const g=ctx.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,c0);g.addColorStop(1,c1);ctx.fillStyle=g;ctx.fillRect(x-r,y-r,2*r,2*r);ctx.restore()}
function vig(a=.6,c='8,6,40'){const g=ctx.createRadialGradient(540,900,420,540,960,1250);g.addColorStop(0,`rgba(${c},0)`);g.addColorStop(1,`rgba(${c},${a})`);ctx.fillStyle=g;ctx.fillRect(0,0,W,H)}
function shade(p,ry,a=.55,hi='255,214,150'){ctx.save();ctx.beginPath();G.path(ctx,p,true);ctx.clip();const g=ctx.createLinearGradient(0,-ry,0,ry);g.addColorStop(0,`rgba(${hi},.42)`);g.addColorStop(.34,`rgba(${hi},0)`);g.addColorStop(.62,'rgba(20,6,40,0)');g.addColorStop(1,`rgba(20,6,40,${a})`);ctx.fillStyle=g;ctx.fillRect(-2000,-ry-40,4000,2*ry+80);ctx.restore()}
function ell(x,y,rx,ry,fill,seed,rot=0,lw=6,a=.55){ctx.save();ctx.translate(x,y);ctx.rotate(rot);const p=G.ellipse(ctx,0,0,rx,ry,{fill,lw,seed});if(a)shade(p,ry,a);ctx.restore()}
function sh(x,y,rx,ry=26,a=.5){blur(14,()=>{ctx.fillStyle=`rgba(12,4,34,${a})`;ctx.beginPath();ctx.ellipse(x,y,Math.max(1,rx),ry,0,0,7);ctx.fill()})}
// curva de ancho variable (colas, cuellos, patas de dinosaurio)
function cat(P,n=10){const o=[];for(let i=0;i<P.length-1;i++){const a=P[Math.max(0,i-1)],b=P[i],c=P[i+1],d=P[Math.min(P.length-1,i+2)];for(let k=0;k<n;k++){const t=k/n,f=j=>.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3);o.push([f(0),f(1)])}}o.push(P[P.length-1]);return o}
function tap(P,wf,o={}){const q=cat(P),n=q.length,A=[],B=[];q.forEach((p,i)=>{const a=q[Math.max(0,i-1)],b=q[Math.min(n-1,i+1)],d=Math.atan2(b[1]-a[1],b[0]-a[0]),w=(typeof wf==='function'?wf(i/(n-1)):wf)/2;A.push([p[0]-S(d)*w,p[1]+Co(d)*w]);B.unshift([p[0]+S(d)*w,p[1]-Co(d)*w])});return G.shape(ctx,[...A,...B],{lw:6,amp:1,...o})}
function ik(h,f,a,b,s){let dx=f[0]-h[0],dy=f[1]-h[1],d=Math.min(Math.hypot(dx,dy),a+b-2),A=Math.atan2(dy,dx),c=Math.acos(cl((a*a+d*d-b*b)/(2*a*d||1),-1,1));return[h[0]+a*Co(A+s*c),h[1]+a*S(A+s*c)]}
function leg(h,f,near,s,seed,bend=0){const k=ik(h,[f[0],f[1]-14],128,150,s),c=near?BD:'#231006',w=near?1:.85;
 G.limb(ctx,[h,[(h[0]+k[0])/2,(h[1]+k[1])/2-6],k],{color:c,lw:25*w,ink:INK,outline:3.5,seed});G.limb(ctx,[k,[f[0],f[1]-14]],{color:c,lw:15*w,ink:INK,outline:3,seed:seed+1});G.limb(ctx,[[f[0],f[1]-14],[f[0]+28,f[1]-3]],{color:c,lw:8*w,ink:INK,outline:2.5,seed:seed+2});
 if(near){ctx.strokeStyle='rgba(255,205,150,.32)';ctx.lineWidth=5;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(h[0]-4,h[1]-8);ctx.lineTo(k[0]-3,k[1]-6);ctx.stroke()}
 for(let i=1;i<4;i++){const q=i/4;G.line(ctx,[[L(k[0],f[0],q),L(k[1],f[1]-14,q)],[L(k[0],f[0],q)-20,L(k[1],f[1]-14,q)+7]],{color:INK,lw:4,seed:seed+3+i})}}
// cabeza. o: mad 0-1, look [x,y], lid 0-1, mouth, brow, puff, drag (viento en antenas), sq
function head(x,y,r,s,t,o={}){const m=o.mad||0,lk=o.look||[8,3],drag=o.drag||0;ctx.save();ctx.translate(x,y);ctx.rotate(r);ctx.scale(s*(1+(o.sq||0)*.35),s*(1-(o.sq||0)*.35));
 if(!o.sinant)for(const k of[0,1]){const w=S(t*(o.af||7)+k*1.3)*(o.aa??1),pts=[];for(let i=0;i<=9;i++){const u=i/9;pts.push([12+k*16+(200-40*k)*u-drag*230*u*u,-46-190*S(u*1.7)*(1-.25*Math.abs(drag))+w*34*u*u])}G.line(ctx,pts,{color:o.dark?'#000':BD,lw:8,seed:60+k,amp:.8})}
 if(!o.dark){ell(0,0,66+8*(o.puff||0),62+4*(o.puff||0),BD,70);ctx.strokeStyle='rgba(255,215,165,.4)';ctx.lineWidth=7;ctx.lineCap='round';ctx.beginPath();ctx.ellipse(0,0,50,47,0,PI*1.12,PI*1.4);ctx.stroke();
 if(o.puff){ell(-24,30,30*o.puff,25*o.puff,'#6b3517',84,0,4,.2);ell(66,26,25*o.puff,23*o.puff,'#6b3517',85,0,4,.2)}}
 const lid=o.lid||0;for(const[k,ex]of[[0,2],[1,42]]){ctx.save();G.ellipse(ctx,ex,-14,25,29*Math.max(.08,1-(lid>=1?1:0)),{fill:'#fff',lw:5,seed:72+k});ctx.beginPath();ctx.ellipse(ex,-14,24,28*Math.max(.08,1-(lid>=1?1:0)),0,0,7);ctx.clip();if(lid<1){ctx.fillStyle='#0a0505';ctx.beginPath();ctx.ellipse(ex+lk[0],-14+lk[1],11,14,0,0,7);ctx.fill();ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(ex+lk[0]+4,-20+lk[1],4,0,7);ctx.fill();if(lid>0){ctx.fillStyle=o.dark?'#000':'#4a2411';ctx.fillRect(ex-30,-48,60,62*lid);ctx.fillStyle=INK;ctx.fillRect(ex-30,-48+62*lid,60,5)}}ctx.restore()}
 if(!o.dark){const b=o.brow||0,b2=o.brow2??b;G.line(ctx,[[-26,-50-5*m-b],[22,-38+6*m-b*.7]],{lw:10,seed:80});G.line(ctx,[[74,-52-5*m-b2],[36,-38+6*m-b2*.7]],{lw:10,seed:81});
 const mo=o.mouth||'flat';if(mo==='mad')G.ellipse(ctx,26,35,19,9+7*Math.abs(S(t*18)),{fill:'#3a0508',lw:4,seed:82});else if(mo==='grin'){G.shape(ctx,cat([[0,27],[24,40],[52,22],[44,42],[22,52],[4,40],[0,27]],5),{fill:'#fff',lw:5,seed:82})}else if(mo==='o')G.ellipse(ctx,28,35,10,12,{fill:'#3a0508',lw:4,seed:82});else if(mo==='eat')G.ellipse(ctx,30,34,15,3+9*Math.abs(S(t*15)),{fill:'#3a0508',lw:4,seed:82});else if(mo==='puff')G.line(ctx,[[18,32],[27,29],[36,32]],{lw:6,seed:83});else if(mo==='side')G.line(ctx,[[8,38],[28,37],[50,24]],{lw:7,seed:83});else G.line(ctx,[[6,32],[26,37],[48,27]],{lw:6,seed:83})}ctx.restore()}
// cucaracha entera. x en el mundo; dist = camino recorrido (mueve las patas); mv 0-1
function roach(o){const t=o.t,mv=o.mv||0,st=(o.dist||0)/250,sq=o.sq||0,cut=o.cut,q=o.q||0,by=o.by||0;ctx.save();ctx.translate(o.x,o.y??GY);if(o.shadow!==false)sh(10,6,330*(1+sq*.1),30,(o.sha??.55));ctx.scale((o.s||1)*(o.flip?-1:1),o.s||1);
 const bob=-9*Math.abs(S(st*PI*2))*mv+by+1.5*S(t*3),tilt=(o.tilt||0)+.035*S(st*PI*4)*mv;
 const hips=[[128,-66],[34,-58],[-62,-62]],home=o.home||[250,48,-215],feet=[];
 for(const n of[0,1])for(let i=0;i<3;i++){const u=(((st+((i+n)%2)*.5)%1)+1)%1;let r,l;if(u<.5){r=L(62,-62,u*2);l=0}else{const p=(u-.5)*2;r=L(-62,62,ss(p));l=58*S(p*PI)}let f=[home[i]*(1+sq*.25)+(n?0:26)+r*mv,-(n?0:16)-l*mv];if(o.feet)f=o.feet(n,i,f)||f;feet.push([n,i,f])}
 const c=Co(tilt),s=S(tilt),M=p=>[p[0]*c-p[1]*(1-sq)*s,-26+bob+p[0]*s+p[1]*(1-sq)*c];
 for(const[n,i,f]of feet)if(!n)leg(M([hips[i][0]+18,hips[i][1]-6]),f,0,i===2?1:-1,100+i*10);
 ctx.save();ctx.translate(0,-26+bob);ctx.rotate(tilt);ctx.scale(1+sq*.12,1-sq);const br=1+.02*S(t*(o.bf||6));
 ell(-60,-104,222,68*br,'#7a4a24',90);for(let i=0;i<7;i++)G.line(ctx,[[-235+i*50,-92+(i<2?-10:0)],[-226+i*50,-54+(i<1?-16:0)]],{color:'rgba(30,10,4,.6)',lw:6,seed:91+i});
 ctx.save();ctx.translate(-70,-128);ctx.rotate(-.02+.03*S(t*30)*mv);const p=G.ellipse(ctx,-10,0,236,52,{fill:BR,lw:6,seed:99});shade(p,52,.4);for(let i=0;i<5;i++)G.line(ctx,[[190-i*10,-20+i*9],[40-i*30,-26+i*11],[-205+i*14,-8+i*7]],{color:'rgba(50,18,5,.45)',lw:4,seed:101+i});ctx.strokeStyle='rgba(255,226,170,.75)';ctx.lineWidth=9;ctx.lineCap='round';ctx.beginPath();ctx.ellipse(-10,6,200,42,0,PI*1.18,PI*1.62);ctx.stroke();ctx.restore();
 ell(158,-122,88,64,BM,104,.12);ctx.strokeStyle='rgba(255,226,170,.6)';ctx.lineWidth=7;ctx.beginPath();ctx.ellipse(158,-120,62,46,.12,PI*1.2,PI*1.6);ctx.stroke();
 if(cut)ell(238,-112,20,30,'#c9e86a',105,0,5,.3);if(o.after)o.after();ctx.restore();
 for(const[n,i,f]of feet)if(n)leg(M(hips[i]),f,1,i===2?1:-1,130+i*10);
 if(!cut){const h=M([262,-104]),e=o.head||{};head(h[0]+(e.dx||0),h[1]+(e.dy||0)-0,tilt+(e.r||0)+.05*S(t*20)*mv,1,t,{sq:sq*.6,drag:mv*.8,...e})}
 ctx.restore();return M}
// numero o palabra integrada en la escena
function big(s,x,y,z,o={}){ctx.save();ctx.globalAlpha*=o.a??1;ctx.font=`${o.w||900} ${z}px M`;ctx.textAlign='center';ctx.textBaseline='alphabetic';ctx.letterSpacing=(o.ls??-z*.03)+'px';ctx.fillStyle=o.c||'#fff';ctx.translate(x,y);ctx.scale(o.sx||1,o.sy||1);ctx.fillText(s,0,0);ctx.restore()}
function puffs(t,a,x,y,n,c,sp=300,s=1){const q=t-a;if(q<0||q>.9)return;for(let i=0;i<n;i++){const g=PI+PI*(i+.5)/n,v=sp*(.6+.5*((i*37%10)/10)),k=out(q/.9);ctx.globalAlpha=(1-q/.9)*.75;ctx.fillStyle=c;ctx.beginPath();ctx.arc(x+Co(g)*v*k,y+S(g)*v*k*.45,(16+(i*13%22))*(.5+k)*s,0,7);ctx.fill()}ctx.globalAlpha=1}
