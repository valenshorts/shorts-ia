exec(open('/home/claude/m/lib_cues.py').read())
ad('grillos',.0,-20,dur=1.1,fo=.3); ad('popb_1',.08,-8); ch=K(0,'chorro')-.15; pum(ch,-6); ad('gas',ch,-5,dur=.95,fo=.15); ad('manguera',ch+.03,-9,dur=.9,fo=.15,r=1.4); ad('grito',ch+.12,-13,r=1.5,dur=.6,fo=.2); o=K(0,'orto')-.2; corte(o); ad('pedito',o+.12,-1,dur=.45,fo=.1); bo=K(0,'boludo')-.12; corte(bo); ad('parrilla',bo+.05,-13,dur=.7,fo=.3)
corte(T[1]); qi=K(1,'quimicos')-.35; ad('papel',qi,-5); ad('burbujas',qi+.1,-12,dur=1,fo=.3); se=K(1,'separados')-.1; ad('puerta',se+.12,-3,pk=True,r=1.2); mo=K(1,'molestas')-.45; corte(mo)
for i in range(3): ad('juguete_%d'%(i+1),mo+.1+i*.36,-3,r=.9+.1*i)
mz=K(1,'mezcla')-.25; corte(mz)
for i in range(6): ad('ticks',mz+.08+i*.19,-3,dur=.15,fo=.04,r=.8); ad('clinkv',mz+.12+i*.19,-17,dur=.12,fo=.04,r=1.3)
ad('sting',K(1,'forro')-.1,-13)
corte(T[2]); ex=K(2,'explota')-.12; ad('tension',ex-.4,-8,dur=.4,fo=.03); pum(ex,1); ad('bomba',ex,-4,dur=.9,fo=.4); ad('vidrio',ex+.04,-6); ad('splat',ex+.06,-5,pk=True); ci=K(2,'cien')-.55; corte(ci); ad('infla',ci+.05,-7,dur=.5,fo=.05,r=1.3); ad('ding',ci+.55,-5,pk=True); ad('gas',ci+.25,-15,dur=.7,fo=.2); pa=K(2,'pava')-.35; corte(pa); ad('silbido',pa+.05,-13,dur=1.0,fo=.3,r=1.4); ad('chorro',pa+.05,-10,dur=1.1,fo=.3); co=K(2,'concha')-.15; corte(co); ad('silbido',co,-10,dur=1.0,fo=.25,r=1.7); ad('gas',co,-9,dur=1.1,fo=.3); ad('grito',co+.1,-15,r=1.3,dur=.7,fo=.2)
corte(T[3]); ad('gas',T[3],-11,dur=.9,fo=.1); x=K(3,'chorro')-.05; ad('buzzer',x,-9,dur=.45,fo=.1); c2=K(3,'cientos')-.25; corte(c2); a2=K(3,'como')-.12
t_=c2+.15; i=0
while t_<a2: ad('popb_%d'%(i%3+1),t_,-6,r=.8+.13*(i%4)); ad('disparo',t_,-17,dur=.12,fo=.04,r=1.3); t_+=.17; i+=1
corte(a2); am=K(3,'ametralladora')-.12; pe=K(3,'pedos')-.18; t_=am; i=0
while t_<pe-.05: ad('disparo',t_,-10,dur=.1,fo=.03,r=1.1+.06*(i%3)); t_+=.088; i+=1
for i in range(3): ad('lata',am+.05+i*.16,-7,r=.9+.12*i)
corte(pe); ad('pedo_agua',pe+.02,0,dur=.7,fo=.2); ad('moscas',pe+.1,-14,dur=.9,fo=.3)
corte(T[4]); ap=K(4,'apunta'); ad('click',ap-.02,-3); ad('notif',ap+.3,-15,dur=.25,fo=.1); gi=K(4,'gira')-.25; la=K(4,'la',2)-.3; corte(gi); st=(la-gi)/4
for i in range(4): ad('estira',gi+i*st,-13,dur=.2,fo=.05,r=1.5)
for i in range(3): ad('gas',gi+i*st+st*.3,-6,dur=st*.6,fo=.08,r=1+.1*i); ad('manguera',gi+i*st+st*.3,-12,dur=st*.6,fo=.08,r=1.4)
ad('parrilla',gi+st*.4,-14,dur=.3,fo=.1); ad('pop',gi+st*1.38,-1,pk=True); ad('cuac',gi+st*2.38,-7); corte(la); ca=K(4,'cara')-.2; ad('silbido',la+.05,-16,dur=.4,fo=.1); pum(ca,-3); ad('gas',ca,-5,dur=.6,fo=.15); ad('grito',ca+.1,-13,r=1.5,dur=.5,fo=.15); tu=K(4,'turro')-.2; corte(tu); ad('latigo',tu+.12,-6,pk=True); ad('viento',tu+.1,-17,dur=.9,fo=.3)
corte(T[5]); ad('croac',T[5]+.05,-6); ad('lengua',T[5]+.40,-2); ad('slap',T[5]+.52,-4,pk=True); tr=K(5,'tragan'); ad('trago',tr-.03,-1); hi=K(5,'hijo')-.3; corte(hi); ad('panza',hi+.1,-8,dur=.5,fo=.15); ex=K(5,'explota')-.12; vo=K(5,'vomita')-.28; i=0; t_=ex
while t_<vo-.05: pum(t_,-5+i); ad('pedito',t_+.03,-7,dur=.2,fo=.05,r=.8+.1*i); ad('infla',t_+.05,-13,dur=.22,fo=.05,r=1+.15*i); t_+=.32; i+=1
corte(vo); ad('vomito',vo,-1,dur=.7,fo=.2); ad('splat',vo+.12,-3,pk=True); ad('slime',vo+.3,-7)
corte(T[6]); vi=K(6,'vivo')-.2; pasos(T[6]+.15,vi,.2,-7,1.2); ad('slime',T[6]+.25,-12); ad('brillo',vi+.08,-6); ad('sting',vi+.05,-13); de=K(6,'despues')-.15; corte(de); ad('panza',de+.1,-13,dur=.9,fo=.3)
for i in range(7): ad('tictac',de+.1+i*.29,-6,dur=.25,fo=.05,r=1.5)
ad('papel',de+.9,-8); gu=K(6,'el',0)-.12; corte(gu); ad('puerta',gu+.05,-6); ad('croac',gu+.2,-12,r=.8); pasos(gu+.2,T[7]-.1,.19,-9,1.2)
corte(T[7]); vv=K(7,'vos')-.15; ad('campana',T[7]+.05,-10,r=1.6,dur=.7,fo=.3); ad('tribuna',T[7]+.1,-15,dur=2.8,fo=.5); ad('croac',T[7]+.8,-13,r=.7); ti=K(7,'tirandose')-.15
for i in range(5): ad('pedito',ti+.05+i*.24,-7,dur=.2,fo=.05,r=.85+.1*i)
corte(vv); ad('peine',vv+.25,-10); cx=K(7,'chinchon')-.2; pum(cx+.05,-5)
for i in range(7): ad('naipe' if False else 'papel',cx+.02+i*.04,-6,dur=.12,fo=.04,r=1+.06*i)
ab=K(7,'abuela')-.1; ad('vieja',ab+.15,-6,dur=.9,fo=.3); ad('swish',ab,-10); g=K(7,'gil')-.12; pum(g+.03,-2); ad('gas',g,-4,dur=.9,fo=.35); ad('grito',g+.15,-13,r=1.5,dur=.6,fo=.2); fin_(END-.8,-6); ad('pedito',END-.62,-3,dur=.4,fo=.1,r=.7)
