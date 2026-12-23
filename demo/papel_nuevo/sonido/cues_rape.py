for a,b in((0,4.4),(4.4,7.3),(8.7,11.8),(11.8,16.68),(16.68,22.04),(26.12,32.56),(32.56,36.68)):
    t=a
    while t<b: d=min(4.7,b-t); ad('bajoagua',t,-12,bus=BED,dur=d,fo=.15,fi=.1); t+=4.6
ad('braam',0,-13,r=.8,dur=.85,fo=.05); ad('burb_1',.15,-13); ad('sube',.76,-7,pk=True,r=1.3); ad('oso',.8,3,r=.8,dur=.8,fo=.2); ad('golpe',.8,-2,pk=True,r=.6); ad('sweep',1.45,-10,pk=True); ad('popb_1',2.06,-6); 
for t in(2.2,2.57,2.94): ad('tomper',t,-5,pk=True,r=.8)
ad('mordida',3.02,3,pk=True); ad('crit',3.02,-2,pk=True,r=.8,dur=.3,fo=.1); ad('vidrior',3.05,-10,r=1.4,dur=.6,fo=.3); ad('arpa',3.2,-16,r=.6,dur=.8,fo=.5); ad('eructo',3.95,-10,r=.6)
ad('splash',4.42,-2,pk=True); ad('verter',4.5,-16,dur=2.4,fo=.5); 
for i in range(7): ad(f'burb_{i%3+1}',4.7+i*.36,-12,r=1.2-.08*i)
ad('metal',5.6,-20,r=.5); ad('metal',6.6,-18,r=.4); ad('vapor',5.0,-15,r=.6,dur=2.2,fo=.4); ad('llave',7.26,0,pk=True)
ad('tick',7.75,-13); ad('tick',8.05,-14,r=.9)
for t in(8.48,8.6): ad('llave',t,-8,pk=True,r=1.4)
ad('campana',8.82,-8,r=1.4,dur=.9,fo=.5); ad('brillo',8.82,-6,r=.8); ad('juguete_1',9.4,-14,r=1.5); ad('juguete_1',9.65,-15,r=1.8); ad('sube',10.24,-8,pk=True,r=2); ad('mordida',10.27,2,pk=True,r=.85); ad('golpe',10.27,-2,pk=True)
for i in range(3): ad('papas',10.45+i*.2,-7,dur=.17,fo=.05,r=.8)
ad('eructo',11.02,3,r=.75); ad('huesos',11.2,-10,r=1.4,dur=.5,fo=.2)
ad('sweep',11.85,-13,pk=True); ad('beso',12.46,-2,pk=True)
for i,m in enumerate((0,4,7,12)): ad('arpa',12.5+i*.07,-13,r=2**(m/12),dur=.9,fo=.5)
ad('sweep',13.95,-8,pk=True,r=1.3); ad('juguete_2',14.2,-9,r=1.8); ad('popb_3',14.6,-11,r=1.6); ad('sweep',15.45,-9,pk=True,r=.8); ad('juguete_3',15.95,-13,r=1.7)
for t in(15.6,16.0): ad('popb_2',t,-13,r=1.5)
for i in range(8): ad('patitas' if 0 else f'burb_{i%3+1}',16.85+i*.13,-13,r=1.5+.06*i)
ad('sube',17.95,-8,pk=True,r=1.6); ad('mordida',17.98,4,pk=True,r=1.1); ad('punch',17.98,-3,pk=True); ad('elef',18.02,-14,r=.6,dur=.6,fo=.2)
for i in range(6): ad('whoosh',19.32+i*.18,-8,pk=True,r=1+.08*(i%2),pan=(-.6,.6)[i%2]); ad('barro_1',19.35+i*.18,-10,r=1.2)
ad('corcho_2',20.4,-8,r=.6); ad('respiro',20.75,-6,r=.8,dur=.9,fo=.2)
ad('hoja_1',22.06,-6,pk=True)
for i in range(6): ad(f'barro_{i%3+1}',22.56+i*.2,-6,r=.7+.05*i)
ad('succion',22.7,-5,r=.6); ad('vapor',22.6,-13,r=.7,dur=1.1,fo=.3)
for i in range(3): ad('laser',23.95+i*.12,-26,r=.8+.2*i,dur=.4,fo=.1)
ad('gota_1',24.0,-6); ad('gota_2',24.15,-7)
import math
k=0
for n in range(3,12):
    t=(n*2*math.pi+math.pi/2)/7.6
    if 24.2<t<26.05: ad('kick',t,-2,pk=True,r=.8); ad('tomper',t+.16,-6,pk=True,r=.7)
for n in range(24,34):
    t=(n*2*math.pi+math.pi/2)/7.6
    if 24.2<t<26.05: ad('kick',t,-1,pk=True,r=.8); ad('tomper',t+.15,-6,pk=True,r=.7)
ad('sweep',26.15,-12,pk=True); ad('corcho_1',27.1,1,pk=True); ad('corcho_2',27.16,-2,pk=True,r=1.2); ad('juguete_1',27.2,-12,r=1.6)
for i in range(5): ad('popb_%d'%(i%3+1),27.7+i*.2,-3,pk=True,r=.8+.12*i,pan=(-.5,.5)[i%2]); ad('barro_%d'%(i%3+1),27.72+i*.2,-10,r=1.4)
ad('succion',30.05,-2,r=.8); ad('globo',30.2,-9,pk=True,r=.7); ad('barro_2',30.24,-4,r=.7); ad('boing',30.3,-8,r=.7)
for i in range(6): ad(f'burb_{i%3+1}',30.9+i*.1,-13,r=1.7+.1*i)
ad('sweep',31.45,-10,pk=True,r=.8); ad('gota_1',31.95,-10)
for i in range(6): ad('corcho_%d'%(i%3+1),33.98+i*.12,-2,pk=True,r=.9+.1*i,pan=-.5+.2*i); ad('barro_1',33.99+i*.12,-10,r=1.5)
for t in(34.72,35.25,35.75): ad('organo',t,-14,r=1.6,dur=.5,fo=.3); ad('dados_1',t,-16,r=1.4)
ad('tick',36.05,-9,r=1.4); ad('beso',36.3,-7,pk=True)
ad('sweep',36.7,-12,pk=True); ad('whoosh',36.98,-6,pk=True); ad('beso',37.04,1,pk=True,r=.6); ad('succion',37.06,-4,r=.7); ad('barro_2',37.06,-6)
for i in range(7): ad('vidrio',38.14+i*.08,-15,r=1.2+.1*(i%2),dur=.08,fo=.02); ad('tela',38.14+i*.08,-13,dur=.08,fo=.02,r=1.3)
ad('campana',38.72,-9,r=.7,dur=.7,fo=.4); ad('sweep',39.44,-11,pk=True); ad('tick',40.3,-9); ad('tick',40.42,-9,r=.9)
ad('sweep',40.68,-7,pk=True); ad('metal',40.78,-9,r=1.5,dur=.5,fo=.2)
for i in range(4): ad('trote_%d'%(i%3+1),40.85+i*.35,-9,pk=True); ad('dados_%d'%(i%3+1),40.95+i*.35,-15,r=1.6,dur=.25,fo=.1)
ad('juguete_3',41.3,-9,r=.6)
