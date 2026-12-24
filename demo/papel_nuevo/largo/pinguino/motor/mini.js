window.ready=(async()=>{for(const w of[500,600,700,800,900])await document.fonts.load(`${w} 40px M`);G.initTextures()})();
window.dibuja=t=>{G.setTime(3);t=3;ctx.setTransform(1,0,0,1,0,0);sky(CIE.tormenta);hielo(t,'tormenta',{h:470});
 for(let i=0;i<5;i++)mp(70+i*95,610+(i%2)*22,1.25,i,{dorso:i%2,lid:1});ventisca(t,1.3);
 // patas y panza del padre, gigantes
 ctx.save();ctx.translate(1330,1130);emp(0,0,2.55,t,{sin:1,al:[.03,.03]});ctx.restore();
 ctx.save();ctx.translate(1330,1075);poll(0,0,1.72,t,{gorro:1,boca:'grito',look:[-10,-4],al:[.9,.9],ceja:1,sin:1});ctx.restore();
 ventisca(t+.7,.35);
 ctx.save();ctx.textAlign='left';ctx.lineJoin='round';ctx.font='900 400px M';ctx.letterSpacing='-18px';ctx.lineWidth=66;ctx.strokeStyle='#0a1236';ctx.strokeText('-40°',40,400);ctx.fillStyle='#ffd22e';ctx.fillText('-40°',40,400);ctx.restore();
 ctx.save();ctx.textAlign='left';ctx.lineJoin='round';ctx.font='900 120px M';ctx.letterSpacing='-3px';ctx.lineWidth=36;ctx.strokeStyle='#0a1236';for(const[s,y]of[['4 MESES',850],['SIN COMER',980]]){ctx.strokeText(s,60,y);ctx.fillStyle='#fff';ctx.fillText(s,60,y)}ctx.restore()};
