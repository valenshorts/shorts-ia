exec(open('/home/claude/m/lib_cons.py').read())
pasos(.05,T[0]+1.5,.34,-10); ad('perro',.35,-5); ad('perro',1.0,-8,r=1.1); vo=K(0,'vos')-.35; ad('scratch',vo-.05,-6); amb('mosca',vo+.4,K(0,'felicitalo')-.4,-13); ad('papas',vo+.3,-8); fe=K(0,'felicitalo')-.35; corte(fe,-8); ad('aplauso',fe+.1,-13,dur=1.2,fo=.5); ad('perro',fe+.25,-8,r=.9); rem('sorete'); ad('gota_1',K(0,'sorete')+.2,-9)
corte(T[1]); ad('jadeo',T[1]+.1,-11,dur=1.2,fo=.3); ad('moneda',K(1,'plata')-.3,-4); ad('papelr',K(1,'plata')-.25,-8); tres_('Mamertos','relincho',-11,1.2); err()
amb('pasto',T[3],T[4],-20); mu=K(3,'muerto')-.55; ad('perro',T[3]+.3,-8); ad('slide',mu,-5,r=.8); ad('golpe',mu+.3,-1,pk=True); amb('mosca',mu+.4,T[4],-12); ad('organo',mu+.45,-15,dur=1,fo=.4); ad('risa',mu+.6,-14,dur=.6,fo=.2)
ca=K(4,'cartero')-.5; pasos(T[4],K(4,'respeto')-.4,.16,-9,1.2); ad('gato',ca+.1,-90); ad('mordida',ca+.3,0,pk=True); ad('mordida',ca+.5,-4,r=.8); ad('grito',ca+.4,-10,dur=.8,fo=.2); ad('perro',ca+.05,-6,r=1.2); re=K(4,'respeto')-.4; corte(re,-8); ad('arpa',re+.05,-9,dur=1,fo=.4)
a=T[5]; ha=K(5,'hasta')-.1; rr=K(5,'recursos')-.9; t=a;i=0
while t<rr: ad('whoosh',t,-11,r=1.1+.04*i); t+=max(.17,.34-.02*i); i+=1
ad('perro',a+.2,-7,r=1.3); chispas(ha,rr,.2,-14)
for i in range(3): ad('timbre',rr+i*.45,-9,r=1.3,dur=.32,fo=.05)
ad('click' if False else 'tick',K(5,'recursos')+.2,-3)
corte(T[6]); ad('vivas',T[6]+.05,-13,dur=1.1,fo=.3); de=K(6,'De'); pum(de-.1,-3); ad('perro',de,-4,r=1.1); je=K(6,'Y')-.1; corte(je,-9); ad('rugido',je+.2,-13,r=1.6,dur=.6,fo=.2); ad('perro',je+.3,-5,r=.8); ad('perro',je+.7,-6,r=.85); ad('golpe',je+.45,-5,pk=True); sa=K(6,'te')-.2; corte(sa,-9); me=K(6,'mear')-.2; ad('chorrito',me,-3,dur=2.0,fo=.3); amb('grillos',me,END-1.1,-19); fin2('infeliz')
