window.ready=(async()=>{for(const w of[500,600,700,800,900])await document.fonts.load(`${w} 40px M`);G.initTextures()})();
const reset=()=>{ctx.setTransform(1,0,0,1,0,0);ctx.globalAlpha=1;ctx.filter='none';ctx.globalCompositeOperation='source-over';ctx.letterSpacing='0px'};
window.dibuja=t=>{G.setTime(t);reset();const T=VID.T;let i=0;while(i<T.length&&t>=T[i])i++;VID.ES[i](i?t-T[i-1]:t,t);reset();
 const a=VID.pie?VID.pie(t):1;if(a>0){ctx.save();ctx.globalAlpha=a;const g=ctx.createLinearGradient(0,1230,0,1700);g.addColorStop(0,`rgba(${VID.col||'10,6,24'},0)`);g.addColorStop(.55,`rgba(${VID.col||'10,6,24'},.5)`);g.addColorStop(1,`rgba(${VID.col||'10,6,24'},.62)`);ctx.fillStyle=g;ctx.fillRect(0,1230,W,700);ctx.restore()}
 for(const c of T){const q=t-c;if(q>=0&&q<.1){ctx.fillStyle=`rgba(255,255,255,${.22*(1-q/.1)})`;ctx.fillRect(0,0,W,H)}}
 ctx.save();ctx.font='800 24px M';ctx.letterSpacing='7px';ctx.textAlign='center';ctx.fillStyle='rgba(255,255,255,.42)';ctx.fillText('BOLUDATOS',543,120);ctx.restore();
 if(VID.marco){ctx.save();VID.marco(t);ctx.restore();reset()}window.subs(t,VID.est,VID.Y||1530)};
