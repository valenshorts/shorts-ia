exec(open('/home/claude/m/lib_cons.py').read())
ojos(.2,-10,.8); ad('tela',.1,-10,dur=.4); fu=K(0,'fugo')-.35; corte(fu,-7); 
t=fu+.05;i=0
while t<K(0,'no')-.2: ad('patitas' if i%3 else 'popb_1',t,-9,r=1.1+.05*(i%4),dur=.25,fo=.05); t+=.17;i+=1
ad('auto',fu,-22,dur=1); globos(fu+.2,K(0,'no')-.2,.3,-14); ad('risa',fu+.5,-13,r=1.5,dur=.6,fo=.2); no=K(0,'no'); corte(no-.15,-8); ad('llanto',no,-9,dur=.8,fo=.2,r=1.0); rem('zapallo','madera',-3)
corte(T[1]); pasos(T[1]+.1,K(1,'Mamertos')-.2,.36,-7); ad('chiflido',T[1]+.3,-14,dur=1.2,fo=.3); ad('slide',T[1]+.2,-13); tres_('Mamertos','relincho',-11,1.2); err()
corte(T[3],-10); ca=K(3,'carteles')-.35; t=ca
for i in range(6): ad('martillo',t+i*.2,-5,r=1+.05*i)
for i in range(3): ad('papelr',ca+i*.28,-6)
corte(K(3,'pie')-.5,-12); ad('gota_1',K(3,'pie'),-10)
amb('desague',T[4],T[5],-15); la=K(4,'lavarropas')-.5; ad('metal',la,-4,pk=True,r=.6); entra(la,-5,.7); ad('burbujas',la+.2,-9,dur=1.2,fo=.4)
for i in range(4): ad('tick',K(4,'espera')-.1+i*.22,-5)
corte(T[5],-9); amb('bajo',T[5],T[6],-18); ad('lapiz',T[5]+.02,-12); ad('golpe',T[5]+.6,-4,pk=True); ad('golpe',T[5]+1.4,-4,pk=True,r=.9); ad('conteo',T[5]+.3,-20); ad('gota_1',T[5]+1.0,-7); ad('gota_2',T[5]+1.5,-7); ha=K(5,'hable')-.4; ad('grito',ha+.05,-11,r=1.4,dur=.6,fo=.2); entra(ha,-5)
corte(T[6]); ad('aah',T[6]+.2,-9); chispas(T[6]+.2,K(6,'tienen')-.4,.35,-14); ti=K(6,'tienen')-.35
for i in range(3): entra(ti+i*.14,-3,1.1+.2*i); ad('risa',ti+.2+i*.2,-13,r=1.6+.1*i,dur=.4,fo=.1)
vo=K(6,'vos')-.3; ad('scratch',vo-.05,-4); amb('viento',vo,END-1.1,-10); 
for i in range(4): ad('nievep_%d'%(i%4+1),vo+.2+i*.3,-9)
fin2('turro')
