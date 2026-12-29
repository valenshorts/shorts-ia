exec(open('/home/claude/m/lib_cues.py').read())
# c1
ad('timbre',.05,-7,dur=.7,fo=.2); ad('timbre',.62,-9,dur=.6,fo=.2,r=1.12); de=K(0,'deja')-.12; corte(de); ad('llanto',de+.1,-14,dur=1.0,fo=.3); pasos(de+.35,de+1.15,.11,-12,1.3); ad('papel',K(0,'pibes')-.08,-9,dur=.25,fo=.08)
yy=K(0,'y')-.12; corte(yy); ad('cremallera',yy+.05,-11); ad('mosq',yy+.3,-15,dur=.6,fo=.2); ma=K(0,'mango')-.12; corte(ma); ad('plop',ma+.03,-5,pk=True); ad('brillo',ma+.15,-12)
# c2
corte(T[1]); amb('tribuna',T[1],K(1,'okupa')-.2,-19); ok=K(1,'okupa')-.12; corte(ok); ad('sello',ok+.05,-3,pk=True); ad('risas',ok+.25,-16,dur=.6,fo=.2)
no=K(1,'no')-.12; corte(no); amb('robin',no,K(1,'nunca')-.2,-18); ad('tronco',no+.15,-11); ad('cuac',no+.6,-13); nu=K(1,'nunca')-.12; corte(nu); ad('errorr',nu+.12,-10); ad('grillos',nu+.35,-15,dur=.6,fo=.2); el=K(1,'el')-.1; corte(el); amb('olasr',el,T[2]-.15,-19); ad('hielos',el+.35,-11)
# c3
corte(T[2]); ad('golpe',T[2]+.05,-7); ad('papel',T[2]+.35,-11,dur=.3,fo=.1); ad('sello',K(2,'abandono')-.02,-3,pk=True)
la=K(2,'la')-.12; corte(la); amb('robin',la,K(2,'y')-.2,-18); ad('tensa',la+.15,-13,dur=.6,fo=.15); ad('corcho_2',K(2,'huevo')-.05,-4,pk=True); ad('risa_bebe',K(2,'huevo')+.35,-14,dur=.5,fo=.2)
yy=K(2,'y')-.12; corte(yy); ad('aleteo',yy+.02,-8,dur=1.1,fo=.3); ad('whoosh',yy+.05,-9); ad('risitas',K(2,'turra')-.1,-13,dur=.5,fo=.2); en_=K(2,'en',1)-.12; corte(en_); ad('ticks',en_+.05,-9,dur=.8,fo=.1); ad('campana',en_+.9,-8)
# c4
corte(T[3]); ad('chipup',T[3]+.2,-13); an=K(3,'antes')-.12; corte(an); ad('tension',an+.02,-12,dur=.9,fo=.2); le=K(3,'le')-.12; corte(le)
for i in range(3): ad('crack',le+.14+i*.25,-6,r=1.0+.08*i); ad('pique',le+.12+i*.25,-9)
al=K(3,'al')-.12; corte(al); ad('punch',al+.1,-4,pk=True); ad('gemido',al+.2,-11,dur=.7,fo=.25); la=K(3,'la')-.12; corte(la); amb('fuego',la,T[4]-.15,-13); ad('trueno',la+.05,-11,dur=.9,fo=.3)
# c5
corte(T[4])
for i in range(4): ad('golpe',K(4,'tres')-.08+i*.13,-10,r=.9+.08*i)
ad('sello',K(4,'reincidente')-.02,-3,pk=True); de=K(4,'dejo')-.12; corte(de)
for i in range(4): ad('popb_%d'%(i%3+1),de+.09+i*.22,-7,r=.8+.12*i)
mm=K(4,'mas')-.12; corte(mm); ad('conteo',mm+.05,-11,dur=.6,fo=.1); ad('moneda',K(4,'doscientas')-.05,-7); la=K(4,'la')-.14; corte(la); ad('cacareo',la+.12,-9,dur=.8,fo=.2,r=1.5); ad('aleteo',la+.35,-11,dur=.6,fo=.2)
# c6
corte(T[5]); ad('robin',T[5]+.1,-13,dur=.6,fo=.2,r=1.3); ad('ding',K(5,'quince')-.08,-9); yy=K(5,'y')-.12; corte(yy); amb('selva',yy,K(5,'que')-.2,-19); ad('cuac',yy+.12,-8,r=1.3); ad('cuac',yy+.42,-9,r=1.45)
qu=K(5,'que')-.12; corte(qu); ad('infla',qu+.05,-9,dur=.6,fo=.15); el=K(5,'el')-.12; corte(el); ad('boom',el+.05,-7,dur=.5,fo=.2); ad('ding',el+.12,-9); q2=K(5,'quince',1)-.12; corte(q2); ad('jadeo',q2+.1,-11,dur=1.2,fo=.3)
for i in range(3): ad('cuac',q2+.2+i*.38,-11,r=1.4+.08*i)
# c7
corte(T[6]); ad('fanfarria',T[6]+.05,-13,dur=.7,fo=.3); le=K(6,'le')-.12; corte(le); amb('robin',le,K(6,'hijo')-.2,-19); ad('cucharita',le+.15,-10); ad('masticar',le+.35,-10,dur=.5,fo=.15); hi=K(6,'hijo')-.12; corte(hi); ad('papel',hi+.04,-9,dur=.25,fo=.08); ad('trago',hi+.4,-11)
ni=K(6,'y',1)-.12; corte(ni); ad('foto_1',ni+.05,-7); ad('grillos',ni+.3,-14,dur=.6,fo=.2); el=K(6,'el',1)-.12; corte(el); ad('papas',el+.05,-7,dur=.6,fo=.2); ad('sarten',el+.1,-15,dur=.8,fo=.3)
# c8
corte(T[7]); ad('lechuza',T[7]+.1,-10,dur=.7,fo=.2); cu=K(7,'culpable')-.12; ad('martillo',cu-.06,-4); corte(cu); ad('metal',cu+.14,-5,pk=True); ad('sello',cu+.26,-7); ad('abucheo2',cu+.35,-17,dur=.4,fo=.15)
yy=K(7,'y')-.12; corte(yy); ad('risa',yy+.05,-11,dur=.42,fo=.08); ad('scratch',K(7,'rias')-.05,-9); qu=K(7,'que')-.1; corte(qu); ad('silbido',qu+.05,-13,dur=.4,fo=.1); ad('fuegop',qu+.3,-13,dur=.4,fo=.1)
y2=K(7,'y',1)-.12; corte(y2); amb('robin',y2,K(7,'gil')-.25,-19); ad('vieja',y2+.15,-11,dur=.7,fo=.2); ad('cucharita',y2+.5,-11); ad('slurp',y2+.8,-12,dur=.4,fo=.1); gi=K(7,'gil')-.12; corte(gi)
for i in range(3): ad('boing',gi+.05+i*.35,-6-3*i,r=1+.12*i)
fin_(END-.7,-8)
