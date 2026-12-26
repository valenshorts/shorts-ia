exec(open('/home/claude/m/lib_cues.py').read())
amb('grillos',0,T[1],-22); ad('crujido',.35,-9,dur=.6,fo=.2); ad('ronquido',K(0,'hijo')-.1,-13,dur=.6,fo=.15); va=K(0,'mas')-.2; corte(va); ad('fanfarria',va+.05,-10,dur=.8,fo=.3); ad('ronquido',va+.45,-12,dur=.7,fo=.2); se=K(0,'selva')-.35; corte(se)
for i in range(4): ad('whoosh',se+.1+i*.28,-7,r=1+.1*i,pan=(-.5,.5)[i%2])
corte(T[1]); ad('slime',T[1]+.15,-10); ad('sting',T[1]+.1,-16); cr=K(1,'crecen')-.45; corte(cr); li=K(1,'literalmente')-.2
for i in range(6): ad('popb_%d'%(i%3+1),cr+.2+i*.27,-8,r=.8+.1*i)
ad('estira',cr+.1,-12,dur=1.2,fo=.2,r=.7); ad('tictac',cr+.1,-11,dur=1.6,fo=.2,r=1.6); corte(li); ad('chorro',li+.1,-12,dur=1.8,fo=.4); ad('brillo',li+.1,-9); ad('popb_2',K(1,'pelotudo')-.4,-8)
corte(T[2]); di=K(2,'en')-.2
for i in range(7): ad('papel',T[2]+.05+i*.12,-6,dur=.13,fo=.04,r=1+.05*(i%3))
corte(di); ad('masticar',di+.05,-6,dur=.5,fo=.1); ad('trago',di+.5,-7); un=K(2,'un',1)-.2; corte(un); ad('tictac',un+.05,-7,dur=.6,fo=.1); co=K(2,'concha')-.2; pum(co+.05,-6); ad('grito',co+.12,-12,r=1.2,dur=.9,fo=.2)
corte(T[3]); ad('crujido',T[3]+.15,-9,dur=.7,fo=.2); ad('crujido',T[3]+1.1,-10,dur=.7,fo=.2,r=.9); pq=K(3,'para',0)-.2; corte(pq); ad('juguete_2',K(3,'que')-.02,-5); cg=K(3,'para',1)-.15; corte(cg); ad('estira',cg+.1,-10,dur=.5,fo=.1,r=.7); ad('pedito',K(3,'cagar')+.02,-3,dur=.45,fo=.1)
corte(T[4]); c_=K(4,'cagada')-.1; pum(c_,-3); ad('splat',c_+.03,-1,pk=True); ad('moscas',c_+.3,-14,dur=.6,fo=.2); pu=K(4,'puede')-.25; corte(pu); pe=K(4,'perder')-.1; ad('desinfla',pe,-6,dur=.6,fo=.15); ad('ding',K(4,'tercio')-.05,-7); mu=K(4,'el')-.2; corte(mu); ad('fanfarria',mu+.05,-13,dur=.8,fo=.3); chispas(mu+.1,T[5]-.1,.28,-14)
corte(T[5]); de=K(5,'de')-.15
for i in range(3): ad('splash',T[5]+.08+i*.35,-6,r=1+.08*i,dur=.4,fo=.12)
corte(de); ad('slime',de+.15,-11); ag=K(5,'aguanta')-.2; corte(ag); ad('inflado',ag+.05,-7,dur=.5,fo=.1); ad('burbujas',ag+.3,-13,dur=1,fo=.3); cu=K(5,'cuarenta')-.25; corte(cu)
for i in range(6): ad('tictac',cu+.1+i*.25,-8,dur=.22,fo=.05,r=1.5)
ad('burbujas',cu+.3,-10,dur=1.4,fo=.4); ad('grito',cu+.6,-19,r=.8,dur=.6,fo=.2)
corte(T[6]); di=K(6,'te')-.2; ad('vieja',di+.1,-8,dur=.8,fo=.2); de=K(6,'deciles')-.2; corte(de); ad('crujido',de+.15,-9,dur=.6,fo=.2); ad('risitas',de+.5,-15,dur=.6,fo=.2); fo=K(6,'forro')-.25; ad('ronquido',fo+.12,-7,dur=.9,fo=.3); ad('ronquido',END-1.0,-9,dur=.9,fo=.3,r=.8); fin_(END-.8,-7)
