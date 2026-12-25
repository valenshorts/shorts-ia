def patas(a,b,g=-8,p=.05,r0=1.3,pan=0):
    t=a;i=0
    while t<b: ad('paso_%d'%(i%4+1),t,g,pk=True,r=r0+.12*((i*3)%5),pan=pan); t+=p; i+=1
# 1
ad('whoosh',.05,-5,pk=True,r=.8); ad('boing',.16,-6,r=.8,dur=.45,fo=.15); ad('oso',.55,-6,r=1.6,dur=.45,fo=.15); patas(.3,1.0,-12)
ad('llave',1.04,-6,pk=True); ad('trote_1',1.2,-6,pk=True); ad('trote_2',1.42,-7,pk=True); ad('succion',1.95,-9,r=1.3); ad('hoja_1',1.55,-6)
ad('hoja_2',3.0,-3,r=1.2); ad('filo',3.04,-6,pk=True,r=1.4); ad('corcho_1',3.23,1,pk=True); ad('juguete_1',3.28,-9,r=1.3); ad('boing',3.3,-9,r=1.3,dur=.35,fo=.1)
# 2
ad('grillos',3.8,-15,bus=BED,dur=4.0,fo=.2)
for i in range(10): ad('popb_%d'%(i%3+1),3.8+i*.045,-13,pk=True,r=.9+.07*i)
ad('sweep',4.25,-9,pk=True); ad('vidrio',5.2,-15,r=1.2,dur=.3,fo=.1); ad('vidrio',6.0,-15,r=1.0,dur=.3,fo=.1); ad('sweep',6.9,-8,pk=True,r=.8); ad('brillo',7.0,-9)
for i in range(18): ad('popb_%d'%(i%3+1),7.88+i*.024,-5,pk=True,r=.8+.05*i,pan=(-1)**i*.5); 
ad('boom',7.92,-6,pk=True,r=1.2,dur=.8,fo=.3); patas(8.0,8.75,-8,.03); ad('crujido',8.0,-6,r=1.2)
ad('whoosh',8.8,-6,pk=True,r=1.2); ad('juguete_3',8.88,-5,r=.7); patas(8.9,9.9,-13,.05)
# 3
ad('grillos',10.2,-15,bus=BED,dur=3.6,fo=.2); ad('ronca',10.3,-6,dur=1.5,fo=.2,r=.95); ad('ronca',12.0,-6,dur=.75,fo=.1,r=.95); patas(10.6,12.75,-9,.055,1.6,.3)
ad('goma',12.78,-8,r=1.5,dur=.3,fo=.1); 
for i in range(6): ad('juguete_%d'%(i%3+1),12.85+i*.1,-12,r=1.8+.1*i,pan=.3)
ad('sweep',13.75,-8,pk=True,r=1.4); ad('marimba',13.86,0,pk=True); ad('marimba',13.98,-3,pk=True,r=.75)
ad('ronca',14.7,2,r=.62,dur=1.9,fo=.3); ad('temblor',14.7,-7,dur=1.4,fo=.4); ad('viento',14.75,-9,dur=1.6,fo=.5,r=1.2)
patas(15.9,16.8,-4,.035,1.5,.5); ad('whoosh',15.95,-6,pk=True,r=1.3)
for i in range(6): ad('gota_%d'%(i%2+1),16.0+i*.09,-9,pk=True,r=.7+.06*i)
# 4
ad('selva',17.02,-16,bus=BED,dur=2.7,fo=.3); 
for i in range(4): ad('dados_%d'%(i%3+1),17.14+i*.13,-8,pk=True,r=1.5,dur=.08)
ad('crit',17.45,-8,pk=True); ad('vidrio',17.7,-15,r=2,dur=.3)
ad('trago',17.75,-5,r=.8,dur=.4); ad('eructo',18.12,0,r=.9,dur=.5,fo=.15); ad('verter',18.2,-1,r=.75,dur=1.2,fo=.2); ad('barro_1',18.36,0,pk=True); ad('sandia',18.38,-4,pk=True,r=.9); ad('barro_2',18.9,-4,pk=True); ad('juguete_2',18.5,-12,r=1.6)
ad('cup',19.78,-2,pk=True); ad('burbujas',19.8,-8,dur=1.1,fo=.2); ad('sweep',20.65,-9,pk=True)
ad('succion',20.75,-1,r=.8); ad('succion',21.05,-2,r=.7); ad('burb_1',21.0,-7); ad('succion',21.4,-3,r=.65); ad('trago',21.55,-5)
ad('juguete_1',21.2,-9,r=.6); ad('eructo',21.95,-3,r=1.25,dur=.28,fo=.08)
# 5
ad('grillos',22.24,-16,bus=BED,dur=5.6,fo=.3); ad('sweep',22.36,-9,pk=True)
for i in range(6): ad('gota_%d'%(i%2+1),22.85+i*.13,-3,pk=True,r=.8+.05*i)
ad('barro_3',22.95,-6,pk=True); ad('respiro',23.45,-6,r=.9,dur=.6,fo=.2); ad('chiflido',23.62,-12,r=1.1,dur=.3,fo=.1)
ad('barro_1',24.3,-4,pk=True,r=1.3); ad('barro_2',24.6,-4,pk=True,r=1.4); ad('corcho_2',24.95,-3,pk=True); ad('brillo',25.0,-7); ad('brillo',25.1,-7,r=1.3)
patas(25.34,26.7,-7,.075,1.0); 
for i in range(4): ad('gota_1',25.5+i*.33,-10,pk=True,r=1.2)
ad('trote_1',26.5,-7,pk=True); ad('juguete_3',26.62,-10,r=1.5); ad('whoosh',27.0,-7,pk=True); ad('ojota',27.16,3,pk=True); ad('barro_2',27.17,0,pk=True); ad('boing',27.25,-9,r=.7,dur=.4,fo=.1)
# 6
ad('burb_2',27.9,-14); ad('robin',28.1,-13,r=1.0,dur=1.2,fo=.3,pan=.5); ad('succion',28.75,-10,r=1.2)
for i,m in enumerate((0,4,7)): ad('arpa',29.95+i*.07,-7,r=2**(m/12),dur=.9,fo=.5)
ad('hoja_1',30.1,-5); ad('beso',30.35,-6)
for i in range(10): ad('popb_%d'%(i%3+1),31.0+i*.028,-9,pk=True,r=.9+.05*i)
for i in range(10): 
    ad('hoja_%d'%(i%3+1),31.42+i*.075,-7,dur=.12,r=1.4); 
    if i in(1,5): ad('brillo',31.44+i*.075,-6,r=1.2)
    elif i==9: ad('campana',32.12,-6,r=1.5,dur=.5,fo=.2)
    else: ad('juguete_%d'%(i%3+1),31.46+i*.075,-9,r=.6,dur=.12)
ad('slide',32.42,-7,pk=True); ad('lata',32.5,-2); ad('huesos',32.6,-9,dur=.4,fo=.1); ad('ojota',33.2,2,pk=True); ad('juguete_2',33.08,-5,r=1.9); patas(33.35,33.95,-4,.03,1.3,-.5); ad('whoosh',33.4,-7,pk=True)
# 7
ad('chicharras',33.96,-14,bus=BED,dur=4.4,fo=.3)
for i in range(4): ad('boing',34.1+i*.5,-14,r=.8+.05*i,dur=.25,fo=.08,pan=-.5)
for i in range(6): ad('boing',34.98+i*.28,-8,r=1.2+.1*(i%2),dur=.2,fo=.07)
ad('jump' if 0 else 'boing',36.72,0,r=1.4,dur=.5,fo=.15)
for i in range(6): ad('filo',37.0+i*.19,-7,pk=True,r=1.0+.12*i)
ad('chiflido',37.1,-7,r=.8,dur=1.0,fo=.2); ad('campana',37.55,-5,r=1.4,dur=.5,fo=.2)
ad('succion',38.35,-3,r=.7); ad('mordida',38.98,3,pk=True); ad('punch',38.98,-1,pk=True); ad('crujido',39.05,-4,r=.8); ad('papas',39.2,-5,dur=.45,fo=.1); ad('trago',39.5,-6)
# 8
ad('sube',39.86,-10,dur=.35,fo=.03); 
for i,m in enumerate((0,4,7,12)): ad('arpa',40.1+i*.06,-5,r=2**(m/12),dur=1.1,fo=.6)
ad('vivas',40.35,-9,dur=1.7,fo=.4); ad('aplauso',40.3,-12,dur=1.8,fo=.4); ad('globo',40.25,-8,pk=True)
ad('ojota',41.36,0,pk=True); 
for i in range(4): ad('barro_%d'%(i%3+1),41.5+i*.14,-4,pk=True,r=1.2+.1*i)
ad('juguete_2',41.4,-6,r=1.2)
ad('profundo',42.25,-3,pk=True); ad('goma',42.5,-5,r=1.3,dur=.35,fo=.1); ad('juguete_1',42.55,-8,r=1.8); ad('trote_2',42.4,-6,pk=True); patas(42.6,43.4,-13,.04)
ad('grillos',43.5,-13,bus=BED,dur=2.8,fo=.4); ad('slide',44.42,-8,pk=True,r=1.2); patas(44.5,44.95,-6,.04,1.2,.4)
for i in range(4): ad('tela',44.6+i*.07,-9,r=1.1+.1*i,dur=.2,fo=.08)
ad('beso',45.2,0); ad('juguete_3',45.55,-7,r=.6); ad('corcho_3',45.95,-6,pk=True)
