exec(open('/home/claude/m/lib_cons.py').read())
amb('grillos',0,K(0,'no')-.2,-19); ad('crujido',.15,-5); ad('madera',.7,-7,r=.6); di=K(0,'divorcio')-.5; ad('papelr',di,-3); ad('triadas',di+.15,-11); ad('aah',di+.3,-12,r=.9); no=K(0,'no'); corte(no-.15,-7); ad('tiza',no+.1,-13,dur=.6,fo=.2); ad('tela',no+.3,-11,dur=.4); rem('cabeza','lata',-6)
corte(T[1]); pasos(T[1]+.05,K(1,'banadera')-.5,.33,-12); ba=K(1,'banadera')-.5; ad('golpe',ba,-5,pk=True,r=1.3); ad('ronca',ba+.1,-7,dur=1.3,fo=.3); ad('gota_1',T[1]+.4,-7); ad('gota_2',T[1]+1.0,-7); ad('gota_1',ba+.6,-7); tres_('Zapallos','madera',-4,.8); err()
corte(T[3],-9); to=K(3,'toro')-.35; 
for i in range(4): ad('trote_%d'%(i%3+1),to+i*.09,-5)
ad('vacaa',to+.35,-7,r=.7); pum(to+.3,-6); co=K(3,'corbata')-.4; ad('tela',co,-7,dur=.4); ad('ding',co+.15,-9)
corte(T[4],-9); pasos(T[4],K(4,'conoce')-.3,.36,-11); ad('perro',T[4]+.6,-10,r=1.2); ad('resorte',T[4]+1.1,-10); cn=K(4,'conoce')-.3; ad('arpa',cn,-9,dur=1.2,fo=.4); ad('resorte',cn+.35,-9,r=1.3); globos(cn+.3,T[5],.25,-13)
corte(T[5],-10); el=K(5,'elefante')-.3; ad('baja',el-.1,-7,dur=.4); pum(el+.35,2,.6); ad('crujido',el+.4,0); ad('resorte',el+.45,-4,r=.7); ad('elef',el+.75,-7,dur=1.1,fo=.3); op=K(5,'opine')-.4; entra(op,-5); ad('errorr',op+.25,-13)
for x in(.35,.95): 
    if T[6]+x<K(6,'todo')-.25: ad('martillo',T[6]+x,1,pk=True); ad('madera',T[6]+x,-3,pk=True,r=.7)
td=K(6,'todo')-.3; corte(td,-8); ad('vivas',td+.1,-13,dur=1.4,fo=.4); ad('monedas',td+.2,-8); vo=K(6,'Vos')-.15; ad('scratch',vo-.05,-4); amb('viento',vo,K(6,'visita')-.5,-14); ad('tela',vo+.3,-12,dur=.4); ad('gota_1',vo+.7,-9); vi=K(6,'visita')-.45; corte(vi,-9); ad('campana',vi+.1,-13,r=1.5,dur=1,fo=.4); fin2('gil')
