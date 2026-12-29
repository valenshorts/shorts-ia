// variante.js: variante de estilo de un video YA hecho (29/12, Valentín: "cada viral una vez por mes, animación levemente distinta, mismo guion").
// papel.py lo agrega al final del html solo si la carpeta es una variante. Los dibujos y la voz no se tocan: cambia el color, el borde,
// el paso entre escenas, el movimiento de cámara y el subtítulo. Estilo nuevo = una línea en E (y que lo vea Valentín antes de publicar).
(()=>{const v=globalThis.VARIANTE;if(!v)return;
const E={
 tarde:{f:'sepia(.30) saturate(1.28) hue-rotate(-10deg)',luz:['rgba(255,196,92,.42)','rgba(255,120,40,0)',980,120],borde:'#f7ead0',paso:['#f2b33d','#e8743b'],est:'D',cam:.016,gir:.006},
 noche:{f:'saturate(1.05) contrast(1.06)',tinte:'#a9b4f2',luz:['rgba(140,170,255,.30)','rgba(30,40,120,0)',120,160],borde:'#1b2147',paso:['#3a4bb0','#141a3c'],est:'A',cam:.022,gir:-.007,motas:1},
 imprenta:{f:'saturate(1.42) contrast(1.12)',borde:'#fdf6e6',paso:['#ff5a4e','#2a5bd7'],est:'D',cam:.012,gir:.005,puntos:1},
 album:{f:'saturate(1.1) brightness(1.04)',borde:'#ffffff',paso:['#7ed0b2','#f6d458'],est:'A',cam:.02,gir:.009,cinta:1}
}[v.estilo];if(!E)throw Error('variante: no existe el estilo '+v.estilo);
let ahora=0;const lienzo=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
const az=(()=>{let s=7;return()=>(s=(s*16807)%2147483647)/2147483647})();
// cámara: respira distinto que el original. Va por setcam para que los textos se sigan midiendo bien
const sc=globalThis.setcam;globalThis.setcam=(x,y,z,r=0)=>sc(x,y,z*(1+E.cam*(1+S(ahora*.55))),r+E.gir*S(ahora*.42));
const copia=lienzo(W,H),cc=copia.getContext('2d');
// borde de papel cortado a mano (4 versiones que se alternan, como todo lo demás que "hierve")
const bordes=[0,1,2,3].map(()=>{const c=lienzo(W,H),x=c.getContext('2d'),q=[];const m=()=>17+az()*13;for(let i=54;i<=W-54;i+=54)q.push([i,m()]);for(let i=54;i<=H-54;i+=54)q.push([W-m(),i]);for(let i=W-54;i>=54;i-=54)q.push([i,H-m()]);for(let i=H-54;i>=54;i-=54)q.push([m(),i]);
 x.shadowColor='rgba(0,0,0,.45)';x.shadowBlur=14;x.fillStyle=E.borde;x.beginPath();x.rect(-60,-60,W+120,H+120);q.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.closePath();x.fill('evenodd');return c});
const trama=E.puntos&&(()=>{const c=lienzo(W,H),x=c.getContext('2d');x.fillStyle='rgba(30,20,60,.13)';for(let j=0,y=0;y<H;y+=14,j++)for(let i=j%2*7;i<W;i+=14){x.beginPath();x.arc(i,y,2.6,0,7);x.fill()}return c})();
const motas=[...Array(26)].map(()=>[az()*W,az()*H,2+az()*4,az()*6]);
const limpia=()=>{ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.filter='none';ctx.globalCompositeOperation='source-over';ctx.shadowColor='transparent';ctx.shadowBlur=0};
function paso(t){for(const c of VID.T){const p=(t-c+.16)/.36;if(p<=0||p>=1)continue;E.paso.forEach((col,i)=>{const u=cl(p*1.25-i*.2),x=L(-W*1.5,W*1.5,u*u*(3-2*u));ctx.save();ctx.translate(x,0);ctx.rotate(-.1);ctx.shadowColor='rgba(0,0,0,.4)';ctx.shadowBlur=26;ctx.fillStyle=col;ctx.beginPath();for(let k=0;k<=24;k++)ctx.lineTo(-W*.42+(k%2?16:-10),-300+k*110);for(let k=24;k>=0;k--)ctx.lineTo(W*.42+(k%2?-12:14),-300+k*110);ctx.fill();ctx.restore()})}}
const dib=globalThis.dibuja,sub=globalThis.subs;
globalThis.dibuja=t=>{ahora=t;dib(t)};
// run.js llama a subs al final: justo antes se le da el acabado al cuadro, así el subtítulo queda siempre limpio y arriba de todo
globalThis.subs=(t,est,Y)=>{limpia();cc.clearRect(0,0,W,H);cc.drawImage(cv,0,0);ctx.filter=E.f;ctx.drawImage(copia,0,0);limpia();
 if(E.tinte){ctx.globalCompositeOperation='multiply';ctx.fillStyle=E.tinte;ctx.fillRect(0,0,W,H);limpia()}
 if(E.luz){const[a,b,x,y]=E.luz,g=ctx.createRadialGradient(x,y,0,x,y,1500);g.addColorStop(0,a);g.addColorStop(1,b);ctx.globalCompositeOperation='screen';ctx.fillStyle=g;ctx.fillRect(0,0,W,H);limpia()}
 if(E.motas)for(const[x,y,r,s]of motas){ctx.fillStyle=`rgba(225,232,255,${.25+.25*S(t*1.7+s)})`;ctx.beginPath();ctx.arc(x+24*S(t*.6+s),(y-t*16+H*9)%H,r,0,7);ctx.fill()}
 if(trama){ctx.globalCompositeOperation='multiply';ctx.drawImage(trama,0,0);limpia()}
 paso(t);limpia();ctx.drawImage(bordes[Math.floor(t*6)%4],0,0);
 if(E.cinta)for(const[x,y,r]of[[70,64,-.7],[W-70,64,.7]]){ctx.save();ctx.translate(x,y);ctx.rotate(r);ctx.fillStyle='rgba(246,212,88,.86)';ctx.fillRect(-90,-24,180,48);ctx.restore()}
 limpia();sub(t,E.est,Y)}
})();
