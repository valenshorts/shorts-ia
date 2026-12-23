ad('grillos',0,-13,bus=BED,dur=1.26,fo=.05); ad('vientod',1.3,-25,bus=BED,dur=5.5,fo=.3); ad('chicharras',11.3,-26,bus=BED,dur=5.4,fo=.3); ad('chicharras',30.92,-27,bus=BED,dur=5.5,fo=.3)
def risa(a,b,g=-7,r=1.25,p=0):   # risita: cloqueo + juguete, bien finito
    t=a;i=0
    while t<b: ad('juguete_%d'%(i%3+1),t,g,r=r*(1+.10*((i*3)%4)),dur=.13,fo=.05,pan=p); t+=.145; i+=1
for i in range(7): ad('tick',.08+i*.13,-7,r=1.5-.08*i,pan=(-.6,.6)[i%2]); ad('popb_1',.08+i*.13,-19,r=.8)
ad('sube',1.24,-7,pk=True,r=1.5); ad('oso',1.26,4,r=1.1,dur=.8,fo=.2); ad('golpe',1.26,-2,pk=True,r=.6); ad('sweep',1.95,-9,pk=True); risa(2.1,3.2,-9); ad('tick',3.55,-11)
ad('cortina',4.45,-6); risa(4.6,5.3,-7); ad('llave',4.5,-8,pk=True); ad('chiflido',5.35,-20,dur=.6,fo=.2) ; ad('grillos',5.85,-6,dur=1.9,fo=.2); ad('metal',6.0,-22,r=1.8,dur=.5,fo=.2); ad('trago',6.4,-8,r=1.1); ad('gota_1',7.0,-9)
risa(8.02,8.8,-8,1.5)
for i in range(8): ad('dados_%d'%(i%3+1),8.05+i*.1,-17,r=1.5,dur=.1,fo=.03)
ad('golpe',8.94,-5,pk=True); ad('oso',9.0,0,r=1.2,dur=.9,fo=.2,pan=-.5); ad('oso',9.4,-2,r=1.35,dur=.9,fo=.2,pan=.5)
for i in range(4): ad('tela',9.0+i*.42,-5,r=.8+.1*(i%2))
risa(10.4,10.95,-10,1.5)
ad('sweep',11.3,-13,pk=True); ad('campana',12.54,-8,dur=.9,fo=.5); ad('vivas',12.56,-17,dur=1.4,fo=.6)
for i,m in enumerate((0,4,7,12)): ad('arpa',12.54+i*.06,-12,r=2**(m/12)*.8,dur=.9,fo=.5)
ad('sube',13.5,-9,pk=True,r=1.4); ad('golpe',13.52,-5,pk=True,r=.6); ad('rugido',14.42,-2,r=1.3,dur=.7,fo=.2); 
for i in range(3): ad('juguete_1',14.7+i*.12,-10,r=1.9+.1*i)
for i in range(3): ad('ojota',15.8+i*.08,-7,pk=True,r=1.2)
ad('popb_1',17.4,-13); ad('boing',18.62,-7,r=.7); ad('corcho_1',19.2,2,pk=True,r=.7); ad('slide',19.18,-8,pk=True); ad('foto_1',19.24,-5,pk=True); ad('sweep',20.05,-8,pk=True); ad('chiflido',20.25,-15,r=.9,dur=.8,fo=.2)
ad('llave',21.16,-4,pk=True); ad('respiro',21.3,-7,r=1.2,dur=.5,fo=.1); ad('oso',21.85,-3,r=1.5,dur=1.2,fo=.3); ad('globo',21.85,-22,r=.5)
for i in range(9): ad('vidrio',21.86+i*.18,-10,r=.6+.05*i,dur=.17,fo=.05); ad(f'barro_{i%3+1}',21.9+i*.18,-10,r=.8)
ad('corcho_2',23.58,4,pk=True,r=.55); ad('barro_2',23.6,-4,pk=True,r=.7); ad('boing',23.62,-8); ad('juguete_2',23.95,-5,r=1.6)
for i in range(3): ad('juguete_1',24.3+i*.3,-9,r=1.7+.1*i)
for i in range(6): ad('mordida',25.6+i*.42,0,pk=True,r=.8+.06*(i%3),dur=.3,fo=.1); ad('crujido',25.63+i*.42,-3,r=.9,dur=.25,fo=.08); ad('papas',25.78+i*.42,-7,dur=.14,fo=.04)
ad('cup',27.16,-4,pk=True); 
for i in range(5): ad('dados_%d'%(i%3+1),27.17+i*.07,-13,r=1.3)
ad('vapor',28.0,-13,r=1.7,dur=.4,fo=.05)
for i in range(6): ad('corcho_%d'%(i%3+1),28.42+i*.16,-3,pk=True,r=.6+.05*i); ad('madera',28.53+i*.16,-5,pk=True,r=1.5+.05*i)
for i in range(3): ad('brillo',29.5+i*.22,-6,r=1.3+.2*i)
ad('laser',31.0,-28,r=.4,dur=.9,fo=.1); ad('sweep',31.2,-13,pk=True,r=1.5); ad('sweep',31.6,-13,pk=True,r=1.5)
t=32.85;i=0
while t<34.55: ad(f'arena_{i%4+1}',t,-6,pk=True,r=.8); ad('golpe',t,-9,pk=True,r=.8); t+=.13; i+=1
ad('whoosh',32.85,-4,pk=True,r=.7); ad('relincho',33.3,-12,r=.7,dur=.8,fo=.2); ad('sube',33.97,-9,pk=True,r=1.8); ad('mordida',34.0,2,pk=True,r=.8)
for i in range(3): ad('mordida',34.7+i*.25,-7,pk=True,r=1.2,dur=.2,fo=.05)
ad('sweep',35.3,-8,pk=True,r=.7); ad('rugido',35.72,1,r=1.0,dur=.8,fo=.25); ad('mordida',36.1,-3,pk=True); ad('whoosh',36.5,-4,pk=True)
for i in range(6): ad(f'arena_{i%4+1}',36.55+i*.12,-9,pk=True,r=.8)
ad('juguete_3',36.75,-8,r=.7)
ad('llave',37.42,-7,pk=True); 
for i in range(4): ad('boing',37.55+i*.3,-19,r=1.6+.1*(i%2))
risa(38.28,39.35,-6,1.2); risa(38.33,39.3,-10,1.6,-.6); risa(38.38,39.32,-10,.9,.6)
for i in range(8): ad('popb_%d'%(i%3+1),38.4+i*.15,-13,r=1.5)
ad('tick',39.32,-5,pk=True); ad('sweep',39.33,-14,pk=True); risa(39.95,41.65,-9,1.25); risa(40.0,41.6,-13,1.7,-.6); risa(40.05,41.6,-13,.95,.6)
ad('fuego',40.5,-14,dur=1.2,fo=.4); ad('explof',40.52,-12,pk=True,r=1.8,dur=.6,fo=.3); ad('tick',41.72,-9); risa(42.75,43.5,-7,1.1); risa(42.8,43.5,-11,1.6,-.5)
