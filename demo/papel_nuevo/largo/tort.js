window.ready=(async()=>{for(const w of[500,600,700,800,900])await document.fonts.load(`${w} 40px M`);G.initTextures()})();
const VERDE='#5f9a56',VERDE2='#3f7044',CAP='#7a5a34',CAP2='#5a4024',ARENA='#d8b184',MAR='#1d4f86';
const rnd=(i,k=1)=>{const x=Math.sin(i*127.1*k+k*311.7)*43758.5453;return x-Math.floor(x)};
// tortuguita chica (la multitud): x,y apoyo, s escala, a direccion, f fase de aletas
function mini(x,y,s,a,f,sd,ojos){ctx.save();ctx.translate(x,y);ctx.scale(s,s);ctx.fillStyle='rgba(20,10,50,.28)';ctx.beginPath();ctx.ellipse(-4,12,46,15,0,0,7);ctx.fill();ctx.rotate(a);
 for(const[px,py,k,l]of[[20,-22,1,40],[20,22,-1,40],[-26,-16,.7,22],[-26,16,-.7,22]]){ctx.save();ctx.translate(px,py);ctx.rotate((k>0?-1:1)*(.9+.55*S(f+(k>0?0:PI))));G.shape(ctx,cat([[0,-8],[l*.6,-13],[l,-2],[l*.6,8],[0,8],[0,-8]],4),{fill:VERDE2,lw:3.4,seed:sd});ctx.restore()}
 G.ellipse(ctx,46,0,17,14,{fill:VERDE,lw:3.6,seed:sd+1});if(ojos)for(const e of[-7,7]){ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(52,e,6,0,7);ctx.fill();ctx.fillStyle='#0b0d18';ctx.beginPath();ctx.arc(54,e,3,0,7);ctx.fill()}
 G.ellipse(ctx,0,0,40,29,{fill:CAP,lw:4,seed:sd+2});ctx.strokeStyle='rgba(255,226,170,.55)';ctx.lineWidth=4;ctx.lineCap='round';ctx.beginPath();ctx.ellipse(0,0,29,19,0,PI*1.1,PI*1.6);ctx.stroke();ctx.strokeStyle='rgba(40,20,8,.5)';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(-28,0);ctx.lineTo(28,0);ctx.moveTo(-12,-24);ctx.lineTo(-12,24);ctx.moveTo(12,-24);ctx.lineTo(12,24);ctx.stroke();ctx.restore()}
// aleta larga de la protagonista
function aleta(x,y,r,l,w,c,sd){ctx.save();ctx.translate(x,y);ctx.rotate(r);const p=G.shape(ctx,cat([[-6,-w*.5],[l*.45,-w*.72],[l*.9,-w*.35],[l,w*.1],[l*.72,w*.42],[l*.3,w*.55],[-6,w*.5],[-6,-w*.5]],7),{fill:c,lw:6,seed:sd});shade(p,w,.4,'190,225,160');ctx.fillStyle='rgba(30,60,34,.35)';for(let i=0;i<6;i++){ctx.beginPath();ctx.ellipse(l*(.18+.12*i),w*(-.18+.13*(i%3)),9-i*.6,6,0,0,7);ctx.fill()}ctx.restore()}
// protagonista, 3/4 hacia la derecha
function tortu(x,y,s,t,o={}){ctx.save();ctx.translate(x,y);sh(0,34,250*s,34*s,.5);ctx.scale(s,s);ctx.rotate(o.rot||0);const f=S(t*9);
 aleta(92,-34,-.62+.22*f,210,66,VERDE2,1);aleta(-150,-6,2.72+.1*f,104,48,VERDE2,2);
 // panza y caparazon
 G.shape(ctx,cat([[-196,-6],[-120,34],[20,44],[150,22],[176,-20],[-196,-20],[-196,-6]],7),{fill:'#e6cf96',lw:6,seed:3});
 const c=G.shape(ctx,cat([[-206,-14],[-190,-92],[-104,-170],[10,-188],[118,-146],[178,-66],[182,-16],[90,12],[-90,14],[-206,-14]],9),{fill:CAP,lw:7,seed:4});
 ctx.save();ctx.beginPath();G.path(ctx,c,true);ctx.clip();ctx.lineJoin='round';
 const pl=[[[-58,-178],[44,-184],[70,-112],[8,-70],[-76,-104]],[[-58,-178],[-76,-104],[-146,-84],[-210,-120],[-140,-190]],[[44,-184],[70,-112],[146,-92],[190,-140],[120,-190]],[[-76,-104],[8,-70],[4,20],[-110,20],[-146,-84]],[[70,-112],[8,-70],[4,20],[120,20],[146,-92]],[[-146,-84],[-110,20],[-220,20],[-220,-70]],[[146,-92],[120,20],[210,20],[200,-60]]];
 pl.forEach((p,i)=>G.shape(ctx,p,{fill:['#8f6a3c','#7f5c33','#86633a','#765430','#7d5a33','#6a4a29','#6e4e2c'][i],stroke:'rgba(50,28,10,.75)',lw:7,seed:10+i}));
 const g=ctx.createLinearGradient(0,-190,0,20);g.addColorStop(0,'rgba(190,220,255,.42)');g.addColorStop(.4,'rgba(190,220,255,0)');g.addColorStop(.62,'rgba(20,6,50,0)');g.addColorStop(1,'rgba(20,6,50,.55)');ctx.fillStyle=g;ctx.fillRect(-230,-200,460,240);ctx.restore();
 ctx.strokeStyle='rgba(225,240,255,.7)';ctx.lineWidth=9;ctx.lineCap='round';ctx.beginPath();ctx.ellipse(-12,-40,162,122,0,PI*1.18,PI*1.52);ctx.stroke();
 G.line(ctx,[[-202,-8],[-90,18],[90,16],[180,-12]],{lw:14,color:'#a37c49',seed:20});G.line(ctx,[[-204,2],[-90,28],[90,26],[182,-4]],{lw:6,seed:21});
 // cuello y cabeza mirando para atras
 G.limb(ctx,[[160,-56],[206,-84],[238,-108]],{color:VERDE,lw:74,ink:INK,outline:6,seed:22});
 ctx.save();ctx.translate(262,-150);ctx.rotate(o.head??-.06);const h=G.shape(ctx,cat([[-92,10],[-84,-62],[-20,-104],[52,-92],[92,-34],[84,30],[36,66],[-40,64],[-92,10]],8),{fill:VERDE,lw:7,seed:23});shade(h,100,.42,'200,235,170');
 ctx.fillStyle='rgba(30,64,36,.4)';for(const[a,b,r]of[[-52,-66,13],[-12,-84,10],[30,-80,12],[-74,-30,9],[66,-56,9]]){ctx.beginPath();ctx.ellipse(a,b,r*1.2,r,0,0,7);ctx.fill()}
 // ojos enormes mirando al cangrejo
 for(const[k,ex]of[[0,-38],[1,30]]){const R=k?35:39;G.ellipse(ctx,ex,-14,R,R*1.14,{fill:'#fff',lw:6,seed:24+k});ctx.save();ctx.beginPath();ctx.ellipse(ex,-14,R-3,R*1.14-3,0,0,7);ctx.clip();ctx.fillStyle='#0b0d18';ctx.beginPath();ctx.ellipse(ex-16,-6,10,13,0,0,7);ctx.fill();ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(ex-12,-11,4,0,7);ctx.fill();ctx.restore()}
 G.line(ctx,[[-78,-60],[-34,-78]],{lw:11,seed:27,color:'#234a2a'});G.line(ctx,[[66,-54],[26,-76]],{lw:11,seed:28,color:'#234a2a'});
 // boca apretada, dientes
 const b=G.shape(ctx,cat([[-46,36],[-20,30],[14,31],[40,34],[30,52],[-6,56],[-38,52],[-46,36]],6),{fill:'#fff',lw:6,seed:29});ctx.strokeStyle=INK;ctx.lineWidth=4;for(let i=0;i<4;i++){ctx.beginPath();ctx.moveTo(-26+i*18,31);ctx.lineTo(-25+i*18,55);ctx.stroke()}
 // gotas
 for(const[a,b2,r,z]of[[132,-92,-.62,1],[156,-38,-.2,.8],[96,-142,-1.02,.82]]){ctx.save();ctx.translate(a,b2);ctx.rotate(r-PI/2);ctx.scale(z,z);ctx.beginPath();ctx.moveTo(0,-30);ctx.bezierCurveTo(5,-14,15,-6,15,6);ctx.arc(0,6,15,0,PI);ctx.bezierCurveTo(-15,-6,-5,-14,0,-30);ctx.closePath();ctx.fillStyle='#a9dcff';ctx.fill();ctx.lineWidth=5;ctx.strokeStyle=INK;ctx.lineJoin='round';ctx.stroke();ctx.fillStyle='rgba(255,255,255,.9)';ctx.beginPath();ctx.ellipse(-5,5,3.4,6,.3,0,7);ctx.fill();ctx.restore()}
 ctx.restore();
 aleta(112,2,.5-.24*f,222,72,VERDE,5);aleta(-128,14,2.3-.1*f,112,50,VERDE,6);ctx.restore()}
// cangrejo asomando
function cangrejo(x,y,s,t){ctx.save();ctx.translate(x,y);ctx.scale(s,s);const R='#d8433a',R2='#a92c2c';
 for(const e of[-1,1])for(let i=0;i<3;i++)G.limb(ctx,[[e*(110-i*6),-50+i*16],[e*(196-i*8),-92+i*34+5*S(t*8+i)],[e*(226-i*6),-10+i*20]],{color:R2,lw:19,ink:INK,outline:5,seed:40+i+e});
 for(const e of[-1,1]){const up=6*S(t*5+e);G.limb(ctx,[[e*104,-86],[e*190,-150],[e*(168+20*(e>0)),-236+up]],{color:R,lw:38,ink:INK,outline:6,seed:50+e});ctx.save();ctx.translate(e*(168+20*(e>0)),-262+up);ctx.scale(e,1);ctx.rotate(.15+.1*S(t*7));
  const p=G.shape(ctx,cat([[-34,30],[-66,-26],[-40,-104],[10,-140],[2,-84],[14,-46],[42,-92],[74,-116],[78,-46],[46,18],[8,42],[-34,30]],7),{fill:R,lw:7,seed:52+e});shade(p,130,.4,'255,200,180');ctx.restore()}
 const b=G.shape(ctx,cat([[-150,-60],[-120,-122],[0,-146],[120,-122],[150,-60],[96,2],[0,18],[-96,2],[-150,-60]],8),{fill:R,lw:7,seed:55});ctx.save();ctx.translate(0,-62);shade(b.map(p=>[p[0],p[1]+62]),86,.5,'255,205,185');ctx.restore();
 for(const e of[-1,1]){G.limb(ctx,[[e*36,-128],[e*44,-196]],{color:R,lw:17,ink:INK,outline:5,seed:58+e});G.ellipse(ctx,e*44,-222,35,38,{fill:'#fff',lw:6,seed:60+e});ctx.fillStyle='#0b0d18';ctx.beginPath();ctx.ellipse(e*44+15,-218,11,14,0,0,7);ctx.fill();ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(e*44+19,-224,4,0,7);ctx.fill();ctx.save();ctx.beginPath();ctx.ellipse(e*44,-222,33,36,0,0,7);ctx.clip();ctx.fillStyle=R2;ctx.beginPath();ctx.moveTo(e*44-40,-264);ctx.lineTo(e*44+40,-264);ctx.lineTo(e*44+40,-236-e*9);ctx.lineTo(e*44-40,-236+e*9);ctx.fill();ctx.strokeStyle=INK;ctx.lineWidth=6;ctx.beginPath();ctx.moveTo(e*44+40,-236-e*9);ctx.lineTo(e*44-40,-236+e*9);ctx.stroke();ctx.restore()}
 G.shape(ctx,cat([[-58,-74],[-20,-58],[30,-60],[66,-86],[52,-40],[10,-24],[-34,-36],[-58,-74]],7),{fill:'#fff',lw:6,seed:63});ctx.strokeStyle=INK;ctx.lineWidth=4;for(let i=0;i<5;i++){ctx.beginPath();ctx.moveTo(-34+i*20,-62-(i>3?8:0));ctx.lineTo(-30+i*17,-33);ctx.stroke()}ctx.restore()}
// carpincho escondido con mate
function carpi(x,y,s){ctx.save();ctx.translate(x,y);ctx.scale(s,s);const C='#8a6242',C2='#6d4b31';G.shape(ctx,cat([[-74,0],[-84,-80],[-50,-140],[6,-140],[44,-86],[50,0],[-74,0]],7),{fill:C,lw:7,seed:70});G.shape(ctx,cat([[-34,-126],[-30,-196],[16,-216],[84,-204],[104,-164],[86,-132],[14,-118],[-34,-126]],7),{fill:C,lw:7,seed:71});G.ellipse(ctx,-14,-206,13,13,{fill:C2,lw:5,seed:72});ctx.fillStyle=INK;ctx.beginPath();ctx.arc(28,-178,6,0,7);ctx.fill();G.line(ctx,[[14,-190],[40,-188]],{lw:6,seed:73});ctx.fillStyle=INK;ctx.beginPath();ctx.ellipse(96,-176,8,6,0,0,7);ctx.fill();G.limb(ctx,[[14,-84],[62,-78],[88,-104]],{color:C,lw:24,ink:INK,outline:5,seed:74});G.ellipse(ctx,100,-112,19,22,{fill:'#5d3a1c',lw:5,seed:75});G.line(ctx,[[100,-130],[96,-150]],{lw:6,color:'#cfd6de',seed:76});G.rrect(ctx,74,-62,34,64,8,{fill:'#c2323f',lw:5,seed:77});G.rrect(ctx,80,-76,22,16,4,{fill:'#e9e9e9',lw:4,seed:78});ctx.restore()}
function aletaTib(x,y,s,sd){ctx.save();ctx.translate(x,y);ctx.scale(s,s);G.shape(ctx,cat([[-46,6],[-18,-52],[26,-86],[22,-30],[44,6],[-46,6]],6),{fill:'#26385f',lw:6,seed:sd});ctx.strokeStyle='rgba(255,255,255,.75)';ctx.lineWidth=7;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(-74,10);ctx.quadraticCurveTo(0,-4,74,12);ctx.stroke();ctx.restore()}
window.dibuja=t=>{G.setTime(t);ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.filter='none';setcam(0,0,1);
 sky([[0,'#0b0f36'],[.24,'#1b2a6b'],[.41,'#5b77b6'],[1,'#5b77b6']]);
 for(let i=0;i<70;i++){ctx.fillStyle=`rgba(255,255,255,${.25+.6*rnd(i,3)})`;ctx.beginPath();ctx.arc(rnd(i)*1920,rnd(i,2)*330,1.3+2.2*rnd(i,4),0,7);ctx.fill()}
 radial(980,212,300,'rgba(255,246,214,.42)','rgba(255,240,200,0)');radial(980,212,760,'rgba(190,205,255,.26)','rgba(170,190,255,0)');G.ellipse(ctx,980,212,98,98,{fill:'#fff4cf',lw:6,seed:80,stroke:'rgba(90,80,110,.55)'});for(const[a,b,r]of[[-34,-26,20],[28,20,15],[-10,42,11],[44,-34,9]]){ctx.fillStyle='rgba(214,196,150,.6)';ctx.beginPath();ctx.ellipse(980+a,212+b,r,r*.85,0,0,7);ctx.fill()}
 // mar
 ctx.fillStyle=MAR;ctx.fillRect(-20,430,1960,470);G.line(ctx,[[-40,431],[480,430],[960,432],[1440,430],[1960,431]],{lw:6,color:'rgba(10,16,50,.7)',seed:81});
 {const g=ctx.createLinearGradient(0,430,0,700);g.addColorStop(0,'rgba(140,180,230,.5)');g.addColorStop(.35,'rgba(60,110,170,0)');ctx.fillStyle=g;ctx.fillRect(-20,433,1960,300)}
 for(let i=0;i<26;i++){const y=444+i*8.2,w=(40+150*rnd(i,5))*(.55+i/26);ctx.fillStyle=`rgba(255,244,205,${.62-.013*i})`;ctx.beginPath();ctx.ellipse(980+(rnd(i,6)-.5)*(60+i*7)+8*S(t*2+i),y,w,2.6+i*.1,0,0,7);ctx.fill()}
 for(let i=0;i<16;i++){const x=rnd(i,7)*1900,y=470+rnd(i,8)*130;ctx.strokeStyle='rgba(200,225,250,.4)';ctx.lineWidth=5;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(x-34,y);ctx.quadraticCurveTo(x,y-10,x+34,y);ctx.stroke()}
 aletaTib(1500,524,.86,82);aletaTib(1660,556,1.05,83);aletaTib(1330,494,.55,84);
 // orilla: espuma y arena mojada
 const O=x=>578+58*(x/1920)+13*S(x/150+t*1.2)+7*S(x/61);
 const lin=(dy)=>{const p=[];for(let x=-40;x<=1960;x+=40)p.push([x,O(x)+dy]);return p};
 G.shape(ctx,[...lin(-16),[1960,1200],[-40,1200]],{fill:'#eaf5fb',lw:5,seed:85,stroke:'rgba(40,70,120,.5)'});
 G.shape(ctx,[...lin(8),[1960,1200],[-40,1200]],{fill:'#a68a78',lw:0,seed:86});
 G.shape(ctx,[...lin(50),[1960,1200],[-40,1200]],{fill:ARENA,lw:0,seed:87});
 {const g=ctx.createLinearGradient(0,600,0,1080);g.addColorStop(0,'rgba(60,60,130,0)');g.addColorStop(.16,'rgba(60,60,130,.3)');g.addColorStop(.5,'rgba(60,50,120,.1)');g.addColorStop(1,'rgba(40,16,70,.5)');ctx.fillStyle=g;ctx.fillRect(-20,600,1960,500)}
 // medano con carpincho
 carpi(352,596,.56);{const D=cat([[-60,546],[90,554],[250,572],[400,590],[560,632],[700,700],[800,770]],8),g=ctx.createLinearGradient(0,560,0,770);g.addColorStop(0,'#c29c77');g.addColorStop(.5,'rgba(194,156,119,.85)');g.addColorStop(1,'rgba(194,156,119,0)');ctx.fillStyle=g;ctx.beginPath();D.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.lineTo(-60,770);ctx.fill();const n=Math.floor(D.length*.8);G.line(ctx,D.slice(0,n),{lw:6,color:'rgba(70,40,50,.55)',seed:88,amp:1})}{const g=ctx.createLinearGradient(0,690,0,800);g.addColorStop(0,'rgba(184,148,111,0)');g.addColorStop(1,'rgba(184,148,111,0)')}
 for(let i=0;i<46;i++){const x=rnd(i,9)*1920,y=700+rnd(i,10)*360;ctx.fillStyle=i%3?'rgba(110,70,60,.28)':'rgba(255,236,200,.4)';ctx.beginPath();ctx.ellipse(x,y,6+8*rnd(i,11),3+2*rnd(i,12),0,0,7);ctx.fill()}
 // multitud
 const M=[];for(let i=0;i<900&&M.length<112;i++){const u=rnd(i,13),v=rnd(i,14);const y=650+350*Math.pow(v,1.5),x=300+1640*u;const k=(y-600)/400;if(Math.abs(x-1010)<350*(.6+k)&&y>690)continue;if(x<700&&y>720)continue;if(y>898)continue;if(y>905&&x>520&&x<1480)continue;if(M.some(q=>Math.hypot((q[0]-x),(q[1]-y)*1.25)<62*(q[2]+.26+.62*k)))continue;M.push([x,y,.26+.62*k,i])}
 M.sort((a,b)=>a[1]-b[1]);for(const[x,y,s,i]of M){ctx.fillStyle='rgba(90,55,60,.26)';for(let j=1;j<6;j++)for(const e of[-1,1]){ctx.beginPath();ctx.ellipse(x-(26+j*20)*s*1.2+e*0,y+(6+j*15)*s+e*13*s,5*s+1,3*s+.8,0,0,7);ctx.fill()}mini(x,y,s,-.62+.35*(rnd(i,15)-.5),t*9+i,100+i%40,s>.5)}
 // cangrejo + protagonista
 blur(16,()=>{ctx.fillStyle='rgba(20,8,40,.5)';ctx.beginPath();ctx.ellipse(360,902,300,40,0,0,7);ctx.fill()});cangrejo(352,912,1.1,t);
 {const D=cat([[20,984],[90,912],[190,922],[300,900],[420,918],[540,902],[650,936],[730,990]],8),g=ctx.createLinearGradient(0,900,0,1000);g.addColorStop(0,'#cfa980');g.addColorStop(1,'#a5806f');ctx.fillStyle=g;ctx.beginPath();D.forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();ctx.fill();G.line(ctx,D,{lw:6,color:'rgba(70,40,50,.6)',seed:90,amp:1})}
 {const g=ctx.createLinearGradient(0,930,0,1040);g.addColorStop(0,'rgba(132,98,98,0)');g.addColorStop(.5,'rgba(126,92,96,1)');g.addColorStop(1,'rgba(96,66,92,1)');ctx.fillStyle=g;ctx.fillRect(-20,930,1960,170)}
 tortu(1010,842,1.04,t,{rot:-.05});
 vig(.62,'8,6,40');
 // contador
 ctx.save();ctx.textAlign='right';ctx.shadowColor='rgba(4,4,30,.55)';ctx.shadowBlur=22;ctx.font='700 40px M';ctx.letterSpacing='10px';ctx.fillStyle='#fff';ctx.fillText('QUEDAN',1852,96);ctx.font='900 176px M';ctx.letterSpacing='-7px';ctx.fillStyle=YEL;ctx.fillText('1.000',1836,246);ctx.restore();
 ctx.save();ctx.font='800 25px M';ctx.letterSpacing='7px';ctx.fillStyle='rgba(255,255,255,.5)';ctx.fillText('BOLUDATOS',74,92);ctx.restore();
 // subtitulo documental
 ctx.save();ctx.font='600 58px M';ctx.letterSpacing='-1.2px';ctx.textAlign='left';const A='Naciste tortuga. De mil, llega ',B='una',Z='.';const wa=ctx.measureText(A).width,wb=ctx.measureText(B).width,wz=ctx.measureText(Z).width,x0=960-(wa+wb+wz)/2,y=1028;ctx.shadowColor='rgba(4,4,20,.85)';ctx.shadowBlur=18;ctx.fillStyle='#fff';ctx.fillText(A+B+Z,x0,y);ctx.shadowColor='transparent';ctx.fillStyle=YEL;ctx.fillRect(x0+wa,y+16,wb,6);ctx.restore()};
