B_=BED
ad('olas',0,-17,bus=BED,dur=11.9,fo=.4);ad('olas',11.9,-20,bus=BED,dur=6.9,fo=.3)
def paso(t,g=-13,p=0): ad(f'nievep_{int(t*50)%4+1}',t,g,pan=p,r=.95+.1*((int(t*70))%3))
def choro(t,d,g=-3,r=.8):
    ad(s('spray')[int(.80*SR):],t,g+9,r=r*.8,dur=d,fo=.08,lp=5200); x=s('verter'); ad(x[int(1.6*SR):],t,g+7,r=.75,dur=d,fo=.1,fi=.02); ad('barro_1',t,g-3,r=1.3,pk=True)
def splat(t,g=0): ad('barro_2',t,g,pk=True,r=.75); ad('ojota',t,g-3,pk=True,r=.7); ad('splashs',t,g-4,pk=True,r=.8); ad('golpe',t,g-3,pk=True,r=.7)
paso(.05);paso(.25,-15); ad('juguete_1',.62,-22,r=1.5); ad('tick',1.40,-15); ad('sweep',1.95,-11,pk=True); ad('nievep_2',2.05,-9); ad('succion',2.12,-10,r=1.1)
ad('globo',2.30,-9,pk=True,r=.8); choro(2.28,.18,-4); splat(2.42,3); ad('limpia',3.02,-5,dur=.5,fo=.1); ad('juguete_2',3.05,-9,r=.7,dur=.45,fo=.1); ad('barro_3',3.2,-12)
# 2
for t in(4.2,4.55,4.95): ad('paso_2',t,-20)
ad('sweep',5.72,-12,pk=True); ad('succion',5.75,-8,r=.9); choro(6.30,1.05,-1); ad('barro_1',6.62,-5); ad('barro_3',6.85,-8,r=.9); ad('barro_2',7.05,-9); ad('popb_1',7.42,-10); ad('juguete_3',7.7,-20,r=1.4)
# 3
ad('cierre',8.85,-9,r=1.1); ad('sweep',9.0,-13,pk=True); ad('succion',9.1,-10); ad('globo',9.47,-10,pk=True,r=.9); choro(9.47,.3,-3)
ad('whoosh',9.62,-7,pk=True,r=.8); ad('profundo',10.2,-9,pk=True,r=1.1); ad('cierre',9.5,-9,r=.7,dur=1.1,fo=.2)
x=s('chiflido'); ad('sube',10.80,-9,pk=True,r=1.1); splat(10.82,3); ad('popb_2',11.38,-9); ad('juguete_1',11.75,-16,r=1.3)
# 4
for i in range(4): ad('brillo',13.88+i*.09,-15,r=1.3+.12*i)
for i in range(22):
    t=14.67+(i-.55)*2.2/22+.05
    if t<14.66: t=14.67
    ad(f'barro_{i%3+1}',t,-8,pk=True,r=1.5+.02*i,pan=.6*np.sin(i*.6)); ad('spray',t,-15,r=1.3,dur=.09,fo=.04,pan=.6*np.sin(i*.6))
for i,m in enumerate((60,64,67,72,76)): ad('arpa',17.2+i*.055,-11,r=2**((m-60)/12)*1.0,dur=1.6,fo=.8)
ad('golpe',17.28,-6,pk=True)
# 5
ad('vapor',19.0,-9,dur=1.7,fo=.2,r=1.2); ad('profundo',19.9,-9,pk=True); ad('laser',20.6,-28,r=.5,dur=1.2,fo=.4,lp=1500)
ad('slide',20.98,-12,pk=True,r=1.3)
for i,t in enumerate((21.2,21.65,22.0)): ad(f'foto_{i+1}',t,4,pk=True); ad('tick',t,-9)
ad('popb_3',21.80,-9,r=.8); ad('juguete_2',21.82,-14,r=1.2)
# 6
for i in range(5): paso(23.35+i*.2,-12)
ad('paso_1',25.05,-9); ad('campana',25.3,-15,r=1.4,dur=1.2,fo=.6); ad('beso',25.52,-9)
for i in range(4): ad(f'popb_{i%3+1}',25.4+i*.13,-17,r=1.1+.1*i)
ad('sweep',25.98,-11,pk=True,r=1.2)
for i in range(5): paso(26.0+i*.12,-15)
ad('sweep',26.72,-15,pk=True,r=1.4); ad('paso_3',26.86,-6,r=.8); ad('corcho_1',26.87,-9)
for i in range(3): paso(27.05+i*.17,-14)
ad('nievep_1',27.72,-8); ad('juguete_3',27.82,-13)
for i,(m,d) in enumerate(((79,.17),(76,.17),(79,.17),(84,.34))): 
    k=np.arange(int(d*SR))/SR; f=440*2**((m-69)/12)*2; en=np.minimum(1,np.minimum(k/.02,(d-k)/.05)); y=(np.sin(2*np.pi*f*k+.6*np.sin(2*np.pi*6*k))*en)[:,None]*[1,1]; ad(y+filt(np.random.default_rng(i).normal(0,.12,(len(k),2)),[1800,4500],'band')*en[:,None],27.98+i*.19,-23,pan=.4)
# 7
ad('cortina',28.95,-10,dur=.9,fo=.2,r=1.2)
ad('corcho_2',29.94,-5,pk=True,r=.8); ad('sweep',30.2,-13,pk=True); ad('golpe',30.23,-6,pk=True)
ad('organo',31.0,-10,dur=2.2,fo=.8); ad('organo',31.5,-13,r=1.26,dur=1.7,fo=.6); ad('aplauso',31.05,-10,dur=2.0,fo=.3); ad('juguete_1',32.3,-14,r=1.4)
# 8
for i in range(9): ad('tela',33.0+i*.075,-13,r=2.2,dur=.1,fo=.04)
ad('jumpx' if 0 else 'boing',33.18,-13); ad('sube',33.86,-9,pk=True,r=2); ad('golpe',33.86,3,pk=True,r=.6); ad('nievep_3',33.87,0,r=.6); ad('explof',33.87,-9,pk=True,r=2,dur=.5,fo=.3); ad('juguete_2',33.93,-14)
ad('sweep',34.06,-9,pk=True); choro(34.14,.55,0); ad('barro_2',34.5,-6)
for i in range(4): ad(f'popb_{i%3+1}',34.97+i*.12,-8,r=.9+.1*i)
ad('chiflido',35.05,-13,dur=.9,fo=.2); ad('beso',35.35,-9); ad('vivas',35.0,-19,dur=2.2,fo=.4,fi=.2); ad('tick',35.32,-8); ad('paso_1',35.4,-9)
ad('sweep',37.4,-8,pk=True); ad('nievep_2',37.48,-7); ad('succion',37.52,-6); ad('globo',37.74,-6,pk=True,r=.8); choro(37.72,.2,-2); splat(37.85,3); splat(37.95,0); splat(38.01,-1); ad('juguete_3',38.35,-14,r=.8)
P=[(0,0),(.02,1),(1.9,1),(1.95,0),(3.45,0),(3.5,.9),(5.6,.9),(5.65,0),(7.35,0),(7.42,.9),(9.3,.9),(9.36,0),(11.25,0),(11.32,.9),(14.4,.9),(18.9,.9),(19.0,.35),(21.1,.35),(21.7,.35),(21.9,.9),(25.9,.9),(26.0,.7),(27.68,.7),(27.72,0),(28.85,0),(29.0,.9),(33.1,.9),(33.2,0),(34.9,0),(34.95,1.1),(37.35,1.1),(37.4,0),(50,0)]
AG=[(19.0,21.0)]
