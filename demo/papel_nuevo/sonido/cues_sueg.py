exec(open('/home/claude/m/lib_cons.py').read())
ad('crujido',.1,-3); ad('madera',.5,-6,r=.7); ad('madera',.8,-7,r=.75); pl=K(0,'placard')-.6; ad('crujido',pl,0,r=1.2); pum(pl+.15,-4); ad('triadas',pl+.2,-9); ad('grito',pl+.3,-12,dur=.7,fo=.2); no=K(0,'no'); corte(no-.15,-8)
t=no
while t<T[1]-.15: ad('madera',t,-7,r=.6+.1*R.random()); t+=.2
rem('gil'); corte(T[1],-10); amb('grillos',T[1],K(1,'Cagones')-.2,-17); ad('ronca',T[1]+.15,-6,dur=1.3,fo=.2); ad('ronca',T[1]+1.4,-7,dur=1,fo=.2,r=1.1); ojos(T[1]+.9); tres_('Cagones','quack',-8,1.3); err()
corte(T[3],-10); ti=K(3,'tigre')-.35; ad('leon',ti+.1,-6,dur=1.1,fo=.3); pasos(ti,ti+.4,.12,-6,.8); pr=K(3,'presentaselo')-.35; ad('crujido',pr,-1,r=1.2); ad('triadas',pr+.2,-11); ad('gato',pr+.55,-7)
corte(T[4],-10); ad('patitas',T[4]+.2,-8,dur=.6,fo=.1); sa=K(4,'sanguchito')-.4; ad('goma',sa,-5,r=.7); pum(sa+.1,-5,.7); ad('risa',sa+.5,-13,dur=.5,fo=.2); ojos(sa+.8); ojos(sa+1.4,-14)
cu=K(5,'cumbia')-.3; corte(cu,-8)
t=cu;i=0
while t<T[6]-.05: ad('shaker',t,-11); ad(['kick','tambor','cluck','tambor'][i%4],t,-6,dur=.25,fo=.08,r=[1,1.6,1,1.8][i%4]); t+=.242;i+=1
ba=K(5,'baile')-.55; ad('crujido',ba,-6); ad('madera',ba+.5,-5,r=.7); ad('crujido',ba+.9,-7,r=1.2)
corte(T[6],-9); ad('llanto',T[6]+.1,-6,r=.8,dur=1.8,fo=.4); pasos(T[6],K(6,'suegra')-.6,.17,-10); ad('gato',T[6]+.8,-9); su=K(6,'suegra')-.55; ad('risas',su+.1,-10,dur=1.2,fo=.4); ad('sirvo',su+.2,-14,dur=.6,fo=.2); ah=K(6,'Ahora')-.15; corte(ah,-9); ad('madera',ah+.3,-8,r=.7); ad('madera',ah+.6,-8,r=.75); vo=K(6,'vos')-.3; ad('crujido',vo,0,r=1.2); ad('quack',K(6,'cagon')-.1,-5,r=1.3); fin2('cagon')
