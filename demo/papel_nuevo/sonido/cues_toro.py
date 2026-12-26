exec(open('/home/claude/m/lib_cues.py').read())
fo=K(0,'forro')-.25; amb('hinchada',0,T[1],-20); ad('tela',.1,-7,dur=.7); ad('tela',.9,-9,dur=.6); ad('silbato',fo,-60); to=K(0,'toro')-.2; corte(fo,-8); ad('trote_1',to,-4); ad('trote_2',to+.18,-4); ad('vacaa',to+.1,-6,r=.7,dur=1,fo=.3); pum(to+.4,-3); ro=K(0,'rojo'); ad('errorr',ro,-4); ojos(ro+.3,-11,.8)
corte(T[1]); ojos(T[1]+.25,-11,.7); ad('vacaa',K(1,'puta')-.2,-11,r=.75,dur=.9,fo=.3); pa=K(1,'Para'); ad('baja',pa-.1,-9); ad('tela',pa+.3,-9,dur=.6); cu=K(1,'cualquiera')-.35; corte(cu,-8,1.3); ad('resorte',cu+.05,-6); ad('risas',cu+.2,-14,dur=.8,fo=.3)
mo=K(2,'movimiento')-.4; qu=K(2,'Quieto'); co=K(2,'corres')-.25; ad('vacaa',T[2]+.1,-12,r=.7,dur=.7,fo=.2)
for i in range(4): ad('tela',mo+i*.2,-6,dur=.18,fo=.05,r=1.3+.1*(i%2)); 
ad('oso',mo+.1,-7,r=1.2,dur=.9,fo=.3); ad('scratch',qu-.12,-6); ad('grillos',qu,-9,dur=co-qu-.1,fo=.1); ad('mordida',qu+.4,-11,r=.7); ad('mordida',qu+.8,-11,r=.75)
corte(co,-6); 
for i in range(5): ad('trote_%d'%(i%3+1),co+i*.26,-2,r=1.2)
ad('oso',co+.1,-6,r=1.1,dur=1,fo=.2); bo=K(2,'boleta')-.2; pum(bo,3); ad('whoosh',bo+.05,-4,pk=True); ad('chiflido',bo+.05,-10,r=1.3,dur=.7,fo=.3)
ti=K(3,'tipo')-.3; ad('cup',T[3]+.05,-60); ad('corcho_1',T[3]+.05,-10); amb('chicharras',T[3],ti+1.6,-24); ad('chipmon',T[3]+.2,-17); pasos(T[3]+.1,ti,.32,-9,.6); ni=K(3,'ni'); ojos(ni,-9,.8); c2=K(3,'corria')-1.0; corte(c2,-7)
for i in range(6): ad('trote_%d'%(i%3+1),c2+i*.24,-3,r=1.2)
po=K(3,'Pobre'); pum(po-.05,2); ad('grito',c2+.4,-15,r=1.3,dur=.8,fo=.2); ad('risa',po+.2,-13,dur=.8,fo=.3)
ad('tela',T[4]+.1,-7,dur=.8); ojos(T[4]+.6,-10); pa=K(4,'Para'); corte(pa-.1,-8); sa=K(4,'sangre')-.2
for i in range(6): ad('barro_%d'%(i%3+1),sa+i*.12,-4,pk=True,r=1.2)
ad('aah',sa+.3,-9); ad('oso',K(4,'hijos')-.1,-8,r=1.1,dur=.9,fo=.3)
to=K(5,'Toy')-.2; qu=K(5,'quinientos')-.2; me=K(5,'Medio'); ad('vacaa',T[5]+.1,-8,r=.75,dur=1.2,fo=.4); entra(to,-3); ad('triadas',to+.05,-8); chispas(to+.3,qu,.3,-14)
for i in range(26): ad('popb_%d'%(i%3+1),qu+i*.062,-7,r=.8*2**(i/26),pan=.6*np.sin(i))
for i in range(4): ad('oveja',qu+.3+i*.35,-12,r=1.3+.15*(i%3),dur=.4,fo=.1)
pum(me,-3); ad('oveja',me+.2,-8,r=1.5,dur=.5); ad('aah',K(5,'concha')-.2,-9)
ojos(T[6]+.3,-10,.8); tu=K(6,'tubito')-.35; ad('corcho_2',tu,-1); ad('hielo',tu+.1,-10); ad('vapor',tu+.1,-9,dur=.8,fo=.3); si=K(6,'Sin'); corte(si-.1,-8); ad('cucharita',si+.05,-10,dur=.9,fo=.2); ca=K(6,'cafe')-.3; ad('whoosh',ca+.05,-6,pk=True); ad('vidrior',ca+.45,-5,dur=.6,fo=.2); ad('vacaa',ca+.1,-10,r=1.1,dur=.8,fo=.3); ta=K(6,'turro')-.3; pasos(ta,ta+.4,.12,-8,.8); ad('risa',ta+.2,-14,r=.7,dur=.5,fo=.2)
ad('baja',T[7]+.2,-12); de=K(7,'dejo')-.2; corte(de,-7); ad('hinchada',de,-12,dur=1.4,fo=.4); 
for i in range(6): ad('popb_%d'%(i%3+1),de+i*.07,-8,r=1+.1*i)
ad('oveja',de+.5,-12,r=1.4,dur=.4); vo=K(7,'Vos'); corte(vo-.1,-7); amb('calle',vo,END-1.2,-14); pasos(vo,K(7,'nadie'),.27,-13); na=K(7,'nadie')-.2; ad('baja',na,-7); ca=K(7,'cabeza')-.1; ad('lata',ca,-1); ad('vapor',ca+.1,-13,dur=.8,fo=.4); pum(ca+.05,-4); fin_(END-1.02,-1)
