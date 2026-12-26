exec(open('/home/claude/m/lib_cues.py').read())
co=K(0,'corta')-.05; amb('olasr',0,T[2],-13); ad('slide',.05,-60); pasos(.15,co-.1,.33,-10,.8); ad('espada',co-.35,-14,dur=.3); ad('cuchillo',co,2,pk=True); pum(co,0); ad('grito',co+.1,-11,r=.9,dur=.8,fo=.3); pl=K(0,'playa'); corte(pl-.1,-8)
for i in range(4): ad('resorte',pl+.05+i*.2,-14,r=1.2,dur=.2,fo=.08)
la=K(0,'la',1)-.25; corte(la,-7); ad('cinta',la+.05,-4,dur=1.1,fo=.1,r=1.2); ad('sube',la+.05,-11); ad('ding',K(0,'todos')-.1,-8,dur=.8,fo=.4)
ad('burb_2',T[1]+.3,-8); ojos(T[1]+.5,-10); es=K(1,'esa')-.25; corte(es)
for i in range(18): ad('dados_%d'%(i%3+1),es+i*.036,-60); ad('popb_%d'%(i%3+1),es+i*.036,-10,r=1.1+.05*(i%9),pan=.6*np.sin(i))
mi=K(1,'Mirala')-.15; ad('sweep',mi,-6,pk=True); ad('vidrio',mi+.35,-7); ad('ding',mi+.4,-12,dur=.6,fo=.3)
oc=K(2,'ocho')-.4; corte(T[2]); ad('cinta',oc,-1,dur=1.05,fo=.08); 
for i in range(8): ad('madera',oc+.12+i*.115,-5,pk=True,r=.7*2**(i/9)); 
cc=K(2,'concha')-.2; pum(cc,0); ad('aah',cc+.1,-7); re=K(2,'Record')-.25; corte(re,-7); ad('timpani',re+.1,-5,dur=1,fo=.5); ad('hinchada',re+.05,-8,dur=1.4,fo=.5); ad('triadas',re+.15,-6); ad('elef',re+.5,-17,dur=.8,fo=.3)
po=K(3,'Porque')-.1; ojos(T[3]+.25,-10); corte(po); amb('bajoagua',po,K(3,'no')-.1,-8); ca=K(3,'cabeza')-.35; ad('barro_2',ca,-2,pk=True,r=.7); ad('goma',ca+.05,-11,r=.7,dur=.6,fo=.2); no=K(3,'no')-.1; corte(no,-9)
t=no;i=0
while t<T[4]-.1: ad('reloj',t,-6,r=1+.1*(i%2)); t+=.147; i+=1
amb('viento',no,T[4],-20); nu=K(3,'Nunca'); pum(nu,-2); ad('lechuza',no+.45,-14)
ta=K(4,'tantea')-.3; en_=K(4,'engancha')-.3; ci=K(4,'ciegas')-.35; amb('olasr',T[4],T[5],-18); ad('cinta',T[4]+.05,-3,dur=.65,fo=.06)
t=ta; 
while t<en_: ad('timbre' if 0 else 'madera',t,-3,pk=True,r=1.1); ad('chirri',t+.04,-13,r=1.3,dur=.15); t+=1/3.2
ad('sello',en_+.05,-2,pk=True); ad('triadas',en_+.1,-10); ad('besito',en_+.4,-5); globos(en_+.2,T[5],.27,-14); ad('risa',ci+.2,-14,r=.7,dur=.7,fo=.2)
corte(T[5]); ad('campana',T[5]+.2,-12,r=1.5,dur=.8,fo=.4); ojos(T[5]+.7,-11,.7); ojos(T[5]+1.1,-11,1.6); cu=K(5,'cualquier')-.3; corte(cu,-7); ad('cinta',cu+.05,-5,dur=.5,fo=.06,r=1.3); globos(cu,T[6],.2,-12); ad('besito',cu+.5,-6); ad('besito',cu+.85,-7,r=1.2); ad('risas',K(5,'turro')-.3,-13,dur=.8,fo=.3)
cr=K(6,'corta')-.3; go=K(6,'gorda')-.3; me=K(6,'medida')-.4; amb('viento',T[6],T[7],-13); ad('splash',T[6]+.25,0,pk=True); ad('olas',T[6],-4,dur=max(.8,cr-T[6]),fo=.3); ad('splash',T[6]+1.2,-3,pk=True,r=.8); ad('trueno',T[6]+.3,-13,dur=1.5,fo=.6); ad('cinta',cr,-4,dur=.35,fo=.05,r=1.5); ad('madera',cr+.35,-2,pk=True); ad('globo',go,-1,r=.7); ad('resorte',go+.25,-8,r=.7); 
for i in range(3): ad('tijera',me+i*.55,-5,dur=.5,fo=.1)
ad('aah',K(6,'puta')-.1,-13)
amb('olasr',T[7],K(7,'Y')-.15,-16); ad('sweep',T[7]+.3,-7,pk=True,r=.6); ad('sube',T[7]+.3,-12,r=.7); ad('ratonc',T[7]+1.5,-13,dur=.4,fo=.1); yy=K(7,'Y')-.15; corte(yy,-8); im=K(7,'importante')-.45; ad('cinta',im,-2,dur=.65,fo=.06); ad('errorr',im+.7,-8); ga=K(7,'gana')-.25; entra(ga,-4); ad('hinchada',ga,-15,dur=.7,fo=.3); sa=K(7,'salame')-.25; ad('sandia',sa+.05,-2,pk=True); pum(sa+.05,-2); fin_(END-1.02,-1)
