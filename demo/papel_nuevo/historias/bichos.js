// Bichos para las historias de Instagram: mismos dibujos de los videos (2d/*.js), pero moviendose.
// clave: {v: video de 2d/ de donde sale el dibujo, f: t => dibujo centrado en 0,0}
const BICHOS={
cuca:{v:'cuc2',f:t=>roach({x:0,y:0,t,dist:40+90*t,mv:.8,s:1.45,cut:false,tilt:-.05})},
cucasin:{v:'cuc2',f:t=>{roach({x:0,y:0,t,dist:40+60*t,mv:.8,s:1.45,cut:true,tilt:-.05});vidr(410,70+6*S(t*3),.5+.06*S(t*2.4),1.75,()=>head(0,0,0,1,t,{look:[-7,-6],mouth:'mad',mad:1}))}},
panda:{v:'pand2',f:t=>pan(0,0,1.95,t,{look:[8*S(t*.8),-3],lid:.3,brow:16,brow2:4,boca:'side',rub:1,sha:0,hA:[70,-270+16*S(t*5)],hB:[-90,-150],enc:()=>vidr(40,84+16*S(t*5),1.15,.62,()=>bam(0,60,330,0,1,{hojas:1}))})},
toro:{v:'toro',f:t=>tor(0,0,1.4,t,{look:[4*S(t*.9),2],lid:.5,brow:16,brow2:2,boca:'flat'})},
torocal:{v:'toro',f:t=>tor(0,0,1.4,t,{look:[4,2],lid:.15,mad:1,brow:4,brow2:4,boca:'mad'})},
mosca:{v:'mosc',f:t=>{sang(160,252,1.55,t,.12,{plato:0});G.shape(ctx,cat([[20,22],[120,-38],[300,-48],[450,-8],[480,52],[450,212],[406,52],[370,312],[316,72],[260,162],[200,62],[120,112],[20,22]],6),{fill:VOM,stroke:'#75862a',lw:9,seed:71000});mos(0,0,1.62,t,{sha:0,look:[9,3],lid:.38,boca:'risa',brow:13+4*S(t*3),hr:.5+.5*S(t*9)})}},
moscasola:{v:'mosc',f:t=>mos(0,0,1.62,t,{sha:0,look:[9,3],lid:.38,boca:'risa',brow:13,hr:.5+.5*S(t*9)})},
perezoso:{v:'pere',f:t=>prz(0,410,1.5,t,{hA:[132,-250],hB:[-132,-250],fA:[120,250],fB:[-120,250],lid:.6+.3*ss((S(t*.9)-.6)/.3),boca:'sonr',bs:1.2,look:[2,2]})},
chinche:{v:'chin',f:t=>chi(0,0,1.5,t,{go:.35,look:[3*S(t),2],lid:.35,brow:14,boca:'grin'})},
vaca:{v:'vaca',f:t=>vaca(0,0,{t,s:1.1,mas:1,lid:.35,look:[2,3],brow:16,brow2:-2})},
hiena:{v:'hien',f:t=>hiena(0,0,{t,s:1.1,rie:1,look:[4,2],lid:.35,brow:14,brow2:0})},
bonobo:{v:'bono',f:t=>bon(0,0,1.5,t,{look:[2,2],lid:.35,boca:'grin',brow:16,brow2:4,hA:[170,-340+16*S(t*5)],hB:[-110,-120],sA:1,encima:()=>corazon(175,-440+16*S(t*5),.9,'#e8304f',.15)})},
jirafa:{v:'jira',f:t=>{jcue([[-60,520],[-40,300],[0,60]],150,120,t,{n:5});jcab(0,0,1.75,t,{look:[4*S(t*.8),6],lid:.35,brow:14,brow2:0,boca:'grin'})}},
zorro:{v:'zorr',f:t=>zor(0,0,1.3,t,{look:[4,-3],lid:.3,brow:16,brow2:2,boca:'side',enc:()=>ojota(92,78,.12,1.25,'#e23b3b',51041)})},
calamar:{v:'cala',f:t=>cal(0,0,1.3,t,{look:[2,2],lid:.35,boca:'grin',brow:14,brow2:4,rub:1,hA:[190,-150+14*S(t*4)],hB:[-190,-150-14*S(t*4)],enc:()=>{}})},
hormiga:{v:'horm',f:t=>hor(0,0,1.4,t,{look:[4,2],brow:16,brow2:-2,lid:.35,agu:1,boca:'risa'})},
mosquito:{v:'horm',f:t=>mosq(0,0,1.6,t,{})},
fulmar:{v:'fulm',f:t=>pich(0,0,{t,s:1.2,ez:1.2,rub:1,look:[2,2],ala:.5+.5*S(t*3)})},
perro:{v:'perr',f:t=>dog(0,0,1.5,t,{ez:1.15,look:[5*S(t*5),-4],pena:1,lid:0,boca:'triste',brow:16})},
};
if(typeof module!=='undefined'&&module.exports)module.exports=BICHOS;
