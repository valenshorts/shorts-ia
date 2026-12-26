exec(open('/home/claude/m/lib_cons.py').read())
to=K(0,'toca')-.3; pasos(.02,to,.33,-3,.6); ad('suspiro',.3,-9,dur=1,fo=.3)
t=to
while t<K(0,'escondete')-.5: ad('timbre',t,-5,dur=.42,fo=.05); t+=.45
es=K(0,'escondete')-.3; corte(es,-6); ad('cortina',es,-3); ad('tela',es+.2,-8,dur=.4); rem('gil'); corte(T[1],-10); 
for i in range(6): ad('papelr' if i%2 else 'moneda',T[1]+.2+i*.17,-8)
ad('caja',K(1,'cuota'),-5); nu=K(1,'nunca')-.5; ad('mordida',nu,-5); ad('mordida',nu+.35,-6,r=.9); ad('llanto',nu+.2,-14,r=.7,dur=.7,fo=.2); tres_('Mamertos','relincho',-11,1.2); err()
corte(T[3],-10); ad('lobito',T[3]+.4,-4); ad('barro_1',T[3]+.1,-7,r=.7); ca=K(3,'carnet')-.45; entra(ca,-4); ad('ding',ca+.2,-5); ad('metal',ca+.3,-6); ad('metal',ca+.55,-8,r=1.2); ad('lobito',ca+.6,-8,r=1.1)
corte(T[4],-10); sa=K(4,'sanguche')-.4; entra(sa,-3); entra(sa+.08,-3,1.2)
t=sa+.2
while t<T[5]-.2: ad('jadeo',t,-8,dur=.4,fo=.1,r=.9); ad('tela',t+.35,-12,dur=.2); t+=.72
amb('motor',T[5],K(5,'siente')-.4,-20); 
t=T[5]
while t<K(5,'siente')-.5: ad('ratonc' if False else 'tick',t,-10,r=.7); t+=.14
si=K(5,'siente')-.45; ad('baja',si,-7,dur=.4); ad('crujido',si+.35,-3); pum(si+.35,-6); ad('suspiro',si+.5,-6,dur=1.2,fo=.4)
corte(T[6]); ad('ding',T[6]+.05,-10); qu=K(6,'quedo')-.4; corte(qu,-10); ad('lobito',qu+.2,-5); globos(qu+.1,K(6,'Y')-.2,.28,-13); y_=K(6,'Y')-.15; pum(y_,-6); ad('goma',y_+.2,-6,r=.7); ad('goma',y_+.8,-6,r=.75); ad('lobito',y_+.5,-8); vo=K(6,'vos')-.3; ad('popb_1',vo,-4,r=.7); fin2('sorete')
