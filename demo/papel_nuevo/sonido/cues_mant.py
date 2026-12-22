for a,b in((0,4.28),(4.28,6.9),(9.88,20.32),(30.49,40.36)):
    t=a
    while t<b: d=min(4.7,b-t); ad('bajoagua',t,-11,bus=BED,dur=d,fo=.15,fi=.15); t+=4.6
def pina(t,g=0): ad('whoosh',t-.02,g-6,pk=True,r=1.2); ad('crit',t,g,pk=True,r=.9,dur=.4,fo=.2); ad('golpe',t,g,pk=True,r=.7); ad('disparo',t,g-7,pk=True,r=.8,dur=.35,fo=.2,lp=3000)
ad('burb_1',.05,-9); ad('arena_1',.1,-8,r=.7); ad('golpe',.28,-7,pk=True); ad('tick',.72,-12)
ad('sweep',1.2,-10,pk=True); ad('boing',1.3,-14); ad('golpe',1.35,-9,pk=True); ad('juguete_1',1.95,-15,r=1.6); ad('sweep',2.35,-9,pk=True,r=.8); ad('sube',3.32,-9,pk=True,r=1.6)
pina(3.36,3); ad('vidrior',3.36,-1,dur=1.2,fo=.6); ad('hielo',3.40,-6)
# 2
ad('burb_2',4.5,-13); ad('sube',6.93,-8,pk=True,r=.95); ad('laser',5.4,-22,r=.5,dur=1.5,fo=.2,fi=.8,lp=1800)
ad('disparo',6.97,-1,pk=True); ad('whoosh',6.98,-3,pk=True,r=.7); ad('fuego',7.0,-9,dur=1.3,fo=.1,r=1.3); ad('profundo',7.3,-8,pk=True,r=1.5); pina(8.30,3); ad('explof',8.32,-5,pk=True,r=1.5,dur=1.2,fo=.6); ad('moneda',8.75,-12)
# 3
ad('sube',10.36,-10,pk=True,r=1.8); ad('whoosh',10.40,-2,pk=True); ad('golpe',10.42,-3,pk=True); 
for i in range(6): ad(f'burb_{i%3+1}',10.5+i*.18,-11,r=.7+.12*i)
ad('sube',12.21,-5,pk=True,r=2.4); ad('explo',12.24,4,pk=True); ad('explof',12.26,0,pk=True,r=1.2); ad('fuego',12.4,-7,dur=2.3,fo=.9); ad('trueno',12.4,-12,dur=2.4,fo=.8,r=1.5); ad('lata',13.6,-13,r=.8)
# 4
for i in range(5): ad(f'paso_{i%4+1}',14.9+i*.16,-13)
ad('popb_1',15.45,-13); ad('juguete_2',16.05,-14,r=1.2)
for i in range(10): ad('paso_2',16.2+i*.11,-21,r=1.5)
ad('sube',17.68,-9,pk=True,r=2); pina(17.72,1); ad('crujido',17.74,-1,dur=.7,fo=.2); ad('explo',18.55,3,pk=True,r=1.15); ad('roca',18.57,-3); ad('vidrior',18.6,-12,r=.8,dur=.8,fo=.4)
for i,t in enumerate((18.95,19.12,19.25)): ad('moneda',t,-16,r=.6+.1*i,pan=(-.5,.5,.1)[i],dur=.3,fo=.1)
ad('juguete_3',19.4,-11,r=.8); ad('popb_2',19.9,-13)
# 5
ad('bajoagua',20.32,-15,bus=BED,dur=3.1,fo=.05)
for t in(20.6,21.3): ad('burb_1',t,-14)
for i in range(4): ad(f'paso_{i+1}',21.95+i*.13,-13)
pina(22.95,-1); ad('hielo',22.96,-3); pina(23.42,3); ad('vidrior',23.42,3); ad('splash',23.5,0,pk=True); x=s('verter'); ad(x[int(.6*SR):],23.55,-2,r=.7,dur=1.1,fo=.4)
for i,t in enumerate((23.9,24.05,24.2)): ad('moneda',t,-17,r=1.5+.2*i,dur=.25,fo=.1)
# 6
ad('sweep',24.68,-12,pk=True)
for i in range(16): ad('popb_%d'%(i%3+1),25.46+i*.0594,-9,r=.75*2**(i/16),pan=.6*np.sin(i/16*6.28)); ad('arpa',25.46+i*.0594,-22,r=2**([0,2,4,7,9,12,14,16,19,21,24,26,28,31,33,36][i]/12)*.75,dur=.7,fo=.4)
ad('juguete_1',26.6,-19,r=1.6); ad('sweep',28.28,-8,pk=True); 
for i in range(3): ad(f'popb_{i+1}',28.82+i*.09,-4,r=.9+.15*i)
ad('juguete_2',29.35,-12,r=.8); ad('juguete_3',29.92,-14,r=.9)
# 7
ad('popb_1',30.7,-14)
for i in range(4): ad('tick',31.0+i*.2,-17,r=.8+.1*(i%2))
ad('sweep',31.9,-10,pk=True); ad('boing',31.85,-14); ad('splashs',32.45,-3,pk=True); ad('golpe',32.45,-8,pk=True); ad('campana',32.55,-13,dur=.9,fo=.5)
for t in(32.76,33.3): ad('juguete_1',t,-15,r=.7)
ad('corcho_1',33.45,-10)
# 8
ad('juguete_2',34.8,-15,r=1.7); ad('sweep',35.75,-9,pk=True); pina(35.98,1)
for i in range(3): ad(f'popb_{i+1}',36.8+i*.1,-9,r=.8+.1*i)
for i in range(5): ad('tick',37.0+i*.22,-17,r=.8+.1*(i%2))
ad('sweep',38.2,-9,pk=True); ad('sube',38.84,-8,pk=True,r=2)
for i,t in enumerate([38.86,39.06,39.24,39.40,39.56,39.72,39.88,40.04]): pina(t,-1+i*.3); ad('vidrior' if i%2 else 'hielo',t,-9,dur=.35,fo=.2,r=.9+.05*i,pan=(-.4,.4)[i%2])
ad('vidrior',40.36,5,r=.85); ad('explof',40.38,-3,pk=True,r=1.3); ad('metal',40.7,-20,r=1.6); ad('juguete_3',40.95,-9,r=.7); ad('juguete_1',41.22,-15,r=1.4); ad('corcho_2',41.5,-9)
P=[(0,0),(.02,1),(2.9,1),(3.3,.0),(4.3,0),(4.4,.9),(5.35,.9),(5.4,0),(7.0,0),(7.02,1.2),(8.25,1.2),(8.28,0),(9.9,0),(10.0,.8),(10.3,.8),(10.35,0),(13.9,0),(14.0,.6),(14.9,.9),(17.2,.9),(17.6,0),(19.25,0),(19.35,.8),(22.8,.9),(22.85,0),(24.75,0),(24.85,.9),(29.6,.9),(29.68,0),(30.4,0),(30.5,.9),(32.38,.9),(32.42,0),(33.3,0),(33.35,.9),(35.6,.9),(35.7,0),(36.65,0),(36.7,.8),(38.2,.8),(38.35,0),(38.84,0),(38.86,1.5),(40.33,1.5),(40.35,0),(60,0)]
AG=[(9.88,14.84)]
