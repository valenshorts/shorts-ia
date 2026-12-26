exec(open('/home/claude/m/lib_cues.py').read())
ad('agua',0,-13,dur=1.4,fo=.3); ad('cuac',.12,-4); ar=K(0,'argentino')-.3; ad('fanfarria',ar+.05,-12,dur=.7,fo=.2); ad('popb_1',ar+.05,-7); la=K(0,'la')-.2; corte(la); ad('cinta',la+.1,-5,dur=1.1,fo=.2); ad('estira',la+.15,-13,dur=.9,fo=.2); ad('sting',K(0,'todo')+.25,-13)
corte(T[1]); ad('clinkv',T[1]+.2,-10); mi=K(1,'midieron')-.25; corte(mi); ad('cinta',mi+.05,-6,dur=.6,fo=.1); cu=K(1,'cuarenta')-.2; ad('campana',cu+.05,-9,r=1.5,dur=.6,fo=.2); ad('popb_2',cu+.05,-4); co=K(1,'concha')-.2; ad('grito',co+.1,-12,r=1.2,dur=.9,fo=.2); pum(co+.05,-7)
corte(T[2]); ad('click',T[2]+.25,-6); ad('cuac',T[2]+1.4,-9,r=.9); o=K(2,'sea')-.35; corte(o); ad('crujido',o+.2,-8,dur=.5,fo=.1); ad('crujido',o+1.2,-9,dur=.5,fo=.1,r=.9); ad('gota',o+.7,-8); c2=K(2,'colgando')-.15; ad('cuac',c2+.35,-6,r=1.2); fo=K(2,'muy')-.12; ad('risitas',fo+.1,-14,dur=.7,fo=.2)
corte(T[3]); po=K(3,'tirabuzon')+.3; ad('chirrido',T[3]+.25,-12,dur=.9,fo=.1,r=.8); ad('pop',po,1,pk=True); ad('chorro',po+.05,-13,dur=.5,fo=.2); es=K(3,'espinitas')-.35; corte(es); ad('pinches',es+.42,-2); ad('grito',es+.48,-9,r=1.3,dur=.6,fo=.15)
corte(T[4]); ad('brillo',K(4,'cepillo')-.1,-7); ba=K(4,'lo')-.25; corte(ba); de=K(4,'dejo')-.35; so=K(4,'sorete')-.35
t_=ba+.1
while t_<so: ad('cepillo' if 1 else '',t_,-6,dur=.26,fo=.06,r=1+.1*(int(t_*10)%2)); t_+=.29
ad('cuac',de+.1,-4,r=1.3); ad('caida',de+.15,-11,dur=.7,fo=.2); ad('patada',de+.02,-4,pk=True); corte(so); ad('slap',so+.2,-8,pk=True); ad('slap',so+.36,-8,pk=True)
corte(T[5]); ad('cuac',T[5]+.15,-7,r=1.4); gi=K(5,'gila')-.2; ad('sting',gi+.05,-11); ad('brillo',gi+.08,-7); ti=K(5,'tiene')-.2; corte(ti); ad('espacio',ti,-13,dur=1.7,fo=.3); ad('estira',ti+.2,-13,dur=.7,fo=.1,r=.8); ot=K(5,'para')-.15; ad('popb_1',ot+.03,-4); ad('popb_3',ot+.12,-5); ad('swish',ot,-8)
corte(T[6]); ad('puerta',T[6]+.2,-14); ad('cuac',T[6]+.5,-9); en=K(6,'no',1)-.2; ce=K(6,'cerrajera')-.25; t_=en+.225
while t_<ce-.05: pum(t_,-4); ad('puerta',t_,-5,pk=True); ad('metal',t_+.03,-13); t_+=.5
corte(ce)
for i in range(5): ad('metal',ce+.1+i*.17,-15,r=1.3+.12*i,dur=.25,fo=.08)
ad('candado',ce+.15,-4); ad('fanfarria',ce+.35,-15,dur=.6,fo=.2)
corte(T[7]); ad('cinta',T[7]+.1,-9,dur=.4,fo=.1); ad('ding',K(7,'metro')-.05,-8); no=K(7,'no')-.2; corte(no); un=K(7,'una')-.3; ad('cuac',un+.02,-3,r=1.4); ad('risa',un+.25,-13,r=1.3,dur=.6,fo=.2); pasos(un+.1,un+1.0,.16,-10,1.3); pe=K(7,'pelotudo')-.15; pum(pe+.03,-4); ad('baja',pe+.1,-7,dur=.6,fo=.2); ad('gota',pe+.5,-7); fin_(END-.75,-6)
