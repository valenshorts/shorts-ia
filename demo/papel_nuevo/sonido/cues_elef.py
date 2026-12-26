exec(open('/home/claude/m/lib_cues.py').read())
amb('viento',0,T[1],-22); ad('elef',.1,-10,dur=1,fo=.3); ca=K(0,'caga')-.15; ad('goma',ca-.1,-9,r=.5,dur=.6,fo=.1); 
for i in range(3): ad('barro_%d'%(i+1),ca+.45+i*.22,0,pk=True,r=.55+.05*i)
pum(ca+.55,0); ma=K(0,'mas'); corte(ma-.1); ad('metal',ma+.2,-10,r=.7); ad('errorr',K(0,'pesas')-.1,-8)
corte(T[1]); ad('elef',T[1]+.2,-5,dur=1.7,fo=.4); ci=K(1,'ciento')-.2; corte(ci,-8)
for i in range(7): ad('barro_%d'%(i%3+1),ci+.2+i*.23,-5,pk=True,r=.6+.05*(i%3))
pum(K(1,'concha')-.1,-2); pl=K(1,'placard')-.45; ad('auto',pl+.35,-2,pk=True,r=.7); ad('madera',pl+.35,-2,pk=True,r=.5); amb('mosca',pl+.4,T[2],-13)
corte(T[2]); di=K(2,'digiere')-.4
for i in range(4): ad('pasto',T[2]+.2+i*.45,-9); ad('mordida',T[2]+.45+i*.45,-9,pk=True,r=.75)
for i in range(5): ad('reloj',T[2]+.1+i*.35,-16)
ad('desague',di,-9,dur=.9,fo=.2,r=.9); co=K(2,'Come'); corte(co-.1,-8); ad('barro_2',co+.3,-4,pk=True,r=.7)
cu=K(3,'cuarenta')-.2; ad('elef',T[3]+.1,-13,dur=.7,fo=.2,r=1.2); ad('globo',cu,-4,r=.6); ad('goma',cu+.1,-12,dur=.6,fo=.2); pum(cu+.35,-4); na=K(3,'levanta')-.3; corte(na,-9); ad('papas',na+.5,-4); chispas(K(3,'romperlo')-.2,T[4]-.3,.35,-13); ad('juguete_2',K(3,'fino')-.2,-9,r=1.5)
ojos(T[4]+.3,-10,.8); ab=K(4,'Abajo'); corte(ab-.12,-6); pum(ab,-3); ta=K(4,'Tambien')-.1; ad('resorte',ta,-7,r=.8); ra=K(4,'rasca')-.2
for i in range(4): ad('tiza',ra+i*.15,-8,r=.8)
es=K(4,'espanta')-.2; amb('mosca',es-.3,es+.9,-9); ad('whoosh',es+.25,-4,pk=True); ad('whoosh',es+.55,-4,pk=True,r=.8); ad('sarten2',es+.6,-10,dur=.3); ad('aah',K(4,'puta')-.1,-9)
ca=K(5,'cagazo')-.15; t=T[5]
while t<ca: ad('explo',t+.02,-6,r=.8,dur=.5,fo=.3); ad('golpe',t+.02,-3,pk=True,r=.5); t+=.28
ad('elef',T[5]+.2,-8,dur=1.4,fo=.4); ad('goma',ca-.05,-5,dur=.7,fo=.2,r=.8); amb('abeja',ca+.1,T[6],-10); ad('grito',ca+.3,-19,r=.8,dur=.7,fo=.3); ab=K(5,'abejas'); ad('errorr',ab,-9); a2=K(5,'A',1); corte(a2-.1,-7); pum(a2+.05,-5); ad('abeja',a2+.1,-8,dur=T[6]-a2-.1,r=1.2)
co=K(6,'corriendo')-.5; amb('abeja',T[6],co,-10); ad('corazon',T[6]+.2,-9,dur=co-T[6]-.2,r=1.5); corte(co,-6); ad('elef',co+.1,-3,r=1.2,dur=1.5,fo=.4); t=co; cg=K(6,'Cagones')
while t<cg: ad('golpe',t,-5,pk=True,r=.5+.1*(int(t*7)%3)); t+=.12
pum(cg-.05,-2); ad('mono',cg,-60); ad('risas',cg+.1,-13,dur=.7,fo=.3)
ad('elef',T[7]+.1,-10,dur=1,fo=.3); ad('metal',T[7]+.3,-12,r=.6); ad('caja',K(7,'dos')-.1,-60); ad('madera',K(7,'dos'),-5,pk=True); cz=K(7,'cagazo')-.15; ad('scratch',cz-.05,-7); amb('abeja',cz,K(7,'Vos')-.1,-11); ad('goma',cz+.1,-10,r=.7,dur=.5); vo=K(7,'Vos')-.1; corte(vo,-7); ad('ratonc',vo+.5,-9,r=1.2,dur=.7,fo=.2); ad('corazon',vo+.3,-11,dur=1,fo=.3); so=K(7,'sorete')-.3; ad('barro_1',so+.1,0,pk=True); ad('sweep',so,-8,pk=True); pum(so+.1,-3); fin_(END-1.02,-1)
