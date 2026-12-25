import json as _j
_K=_j.load(open('/home/claude/m/mapa6.json')); _ad=ad
def _n(t):
    for (a,p),(b,q) in zip(_K,_K[1:]):
        if q>p and b>a and p<=t<=q: return a+(b-a)*(t-p)/(q-p)
    return t if t<0 else (3.0 if t<2.7 else 19.75)
def ad(n,t,g=-10,r=1.,**k):
    if k.get('dur') and k['dur']>.25: k['dur']*=1.25
    _ad(n,_n(t),g,r,**k)
BT=.375
T=[0,.80,1.69,2.625,3.72,4.62,5.2,5.78,6.68,7.86,8.48,9.36,10.1,10.98,11.62,12.0]
# 1-3 gancho
ad('arpa',0,-8,dur=.24,fo=.05,r=1.4); ad('punch',.24,3,pk=True); ad('boom',.25,1,pk=True,dur=.6,fo=.3); ad('rugido',.26,-8,r=1.5,dur=.45,fo=.15)
ad('sweep',.80,-6,pk=True,r=1.3)
for i in range(6): ad('llave',.84+i*.083,-5,pk=True,r=1+.1*i)
ad('boom',1.11,2,pk=True,dur=.6,fo=.3); ad('yunque',1.11,-7,pk=True,dur=.35,fo=.15)
ad('whoosh',1.69,-2,pk=True,r=1.2); ad('whoosh',1.78,-6,pk=True,r=1.5)
for i in range(7): ad('popb_%d'%(i%3+1),1.86+i*.071,-1,pk=True,r=.85+.1*i)
ad('boom',1.87,2,pk=True,dur=.6,fo=.3); ad('yunque',1.87,-6,pk=True,r=1.12,dur=.35,fo=.15)
for i in range(3): ad('whoosh',2.625+i*BT,-6,pk=True,r=1.1+.15*i); ad('ojota',2.64+i*BT,-6,pk=True,r=1.2)
# 5-6 altar y tingazo
ad('organo',3.72,-7,dur=.88,fo=.1); ad('campana',3.74,-10,pk=True,r=.8,dur=.7,fo=.3); ad('golpe',4.88,2,pk=True,r=1.3); ad('ojota',4.88,2,pk=True); ad('chiflido',4.9,-3,r=1.1,dur=.3,fo=.1); ad('whoosh',4.95,-3,pk=True)
# 7-9 nace y morfa
ad('crujido',5.24,-2,dur=.28,fo=.04); ad('corcho_1',5.53,3,pk=True); ad('boom',5.53,0,pk=True,dur=.4,fo=.2); ad('rugido',5.53,-1,r=1.35,dur=.35,fo=.08)
for i,e in enumerate((.12,.31,.50,.69)): ad('mordida',5.78+e,2,pk=True,r=.95+.08*i); ad('sandia',5.78+e,-5,pk=True,r=1.4+.1*i)
ad('tomper',6.82,-2,pk=True,dur=.3,fo=.1); ad('crujido',6.8,-4,dur=.2,fo=.04); ad('sube',7.0,-9,dur=.4,fo=.03); ad('rugido',7.4,2,r=1.0,dur=.45,fo=.08); ad('mordida',7.74,4,pk=True,r=.7); ad('trago',7.72,-2,dur=.2,fo=.05)
# 10-12
for i,e in enumerate((.1,.29,.46)): ad('juguete_%d'%(i+1),7.86+e,0,pk=True,r=1.05+.12*i); ad('goma',7.86+e,-8,dur=.15,fo=.05)
ad('globo',8.5,-4,dur=.42,fo=.03); ad('sube',8.5,-5,dur=.42,fo=.02); ad('explof',8.92,3,pk=True); ad('splash',8.93,1,pk=True); ad('sandia',8.92,0,pk=True,r=.8)
ad('spray',9.36,0,dur=.72,fo=.1); 
for i in range(4): ad('whoosh',9.42+i*.17,-7,pk=True,r=1.4)
ad('splashs',9.5,0,pk=True); ad('barro_1',9.8,1,pk=True)
# 13-15 anio nuevo
ad('brillo',10.12,-6,dur=.6,fo=.2); ad('explof',10.3,-8,pk=True,r=1.2,dur=.7,fo=.4); ad('madera',10.18,-3,pk=True)
ad('vientod',10.98,-5,dur=.34,fo=.04,r=1.3); ad('punch',11.34,4,pk=True); ad('boom',11.34,1,pk=True,dur=.4,fo=.2); ad('whoosh',11.44,-1,pk=True)
ad('sarten2',11.72,3,pk=True,dur=.35,fo=.15); ad('yunque',11.89,0,pk=True,dur=.4,fo=.2); ad('explof',11.9,-1,pk=True)
# 16 fiesta (la cancion manda) y remate
for i in range(4): ad('ojota',12.0+i*BT,-7,pk=True); ad('explof',12.05+i*BT,-7+i*.5,pk=True,r=1+.12*i,dur=.7,fo=.4); ad('whoosh',12.0+i*BT,-8,pk=True)
ad('vivas',12.05,-9,dur=2.3,fo=.1); ad('chiflido',13.4,-5,r=.8,dur=.2,fo=.03); ad('sarten2',13.62,5,pk=True,dur=.5,fo=.3); ad('golpe',13.62,2,pk=True); ad('boom',13.62,0,pk=True,dur=.5,fo=.3); ad('grillos',13.8,-6,dur=.42,fo=.1)
