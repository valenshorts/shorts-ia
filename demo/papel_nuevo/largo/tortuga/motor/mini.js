window.ready=(async()=>{for(const w of[500,600,700,800,900])await document.fonts.load(`${w} 40px M`);G.initTextures()})();
window.dibuja=t=>{G.setTime(3);t=3;setcam(0,0,1);playa(t,{lunax:1500});multi(t,18,.05,60,500);
 cangrejo(1580,880,1.5,t);
 tortu(560,900,2.2,t,{mono:1,hs:.95,boca:'grito',ceja:0,sudor:1,look:[14,8]});
 ctx.save();ctx.textAlign='left';ctx.lineJoin='round';ctx.strokeStyle='#0a0a2a';
 ctx.font='900 112px M';ctx.lineWidth=34;ctx.strokeText('QUEDAN',75,140);ctx.fillStyle='#fff';ctx.fillText('QUEDAN',75,140);
 ctx.font='900 265px M';ctx.letterSpacing='-10px';ctx.lineWidth=50;ctx.strokeText('1.000',60,375);ctx.fillStyle='#ffd22e';ctx.fillText('1.000',60,375);ctx.restore()};
