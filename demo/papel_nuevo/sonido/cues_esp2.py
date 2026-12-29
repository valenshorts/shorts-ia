exec(open('/home/claude/m/lib_cons.py').read())
def P(e,w,n=0): return K(e,w,n)-.07          # arranque de toma: igual que K_ en esp2.js
def rafaga(n,a,b,p,g,r0=.9,dr=.1,m=4,**k):
    t=a;i=0
    while t<b-.03: ad(n,t,g,r=r0+dr*(i%m),**k); t+=p; i+=1
def _todo():   # adentro de una función: los nombres cortos no pisan los del mezclador
    # 0 problema
    rafaga('peine',.05,.6,.22,-8); bl=P(0,'bloqueo'); ad('cortina',bl,-8,dur=.3,fo=.1); ad('metal',bl+.1,-1,pk=True,r=.7); pum(bl+.1,-4); ad('resorte',bl+.18,-8); ad('baja',bl+.25,-13,dur=.6,fo=.2)
    a=P(0,'ahora'); corte(a,-9); o=P(0,'otro'); rafaga('ticks',a+.05,o,.13,-6,1,.08); ad('aah',o,-9,dur=.6,fo=.2); ad('ding',o+.05,-8,r=1.3)
    c=P(0,'calmate'); corte(c,-7,1.2); ad('grito',c+.03,-13,dur=.5,fo=.1); ad('fuego',c,-13,dur=.6,fo=.1); rafaga('pasto',c,c+.5,.09,-14,1,.1)
    f=P(0,'papafrita'); pum(f,-5); ad('parrilla',f,-11,dur=.8,fo=.2); rafaga('papas',f+.05,f+.35,.06,-9,1,.12,5)
    # 1 la mayoria
    ad('organo',T[1],-9,dur=.65,fo=.15); pi=P(1,'pide'); corte(pi,-9); rafaga('patitas',pi+.05,P(1,'con')-.05,.2,-6,1,.1,dur=.18,fo=.04); ad('llanto',pi+.05,-11,dur=.7,fo=.15); ad('campana',T[1]+.02,-13,dur=1,fo=.4); q=P(1,'con'); corte(q,-9); rafaga('chomp',q+.05,q+.62,.24,-2,.75,.06); ad('trago',q+.55,-6)
    z=P(1,'Zapallos'); entra(z,-5); rafaga('resorte',z+.05,z+.4,.28,-11,1.1); ad('roca',z+.42,-5,dur=.7,fo=.15); rafaga('sandia',z+.55,z+.95,.13,-3,.9,.12,3,pk=True)
    # 2 error, desde el inodoro
    corte(T[2],-9); ad('inodoro',T[2]+.02,-9,dur=.6,fo=.15); ad('splash',T[2]+.1,-4,pk=True); ad('popb_2',T[2]+.1,-3); e=P(2,'error'); ad('errorr',e,-6,dur=.55,fo=.1); 
    for i in range(3): pum(e+i*.13,-7+i*1.5,.9-.1*i)
    # 3 el oso
    corte(T[3],-10); ad('verter',T[3],-13,dur=.6,fo=.1); ad('oso',T[3]+.15,-7,dur=.5,fo=.15); p=P(3,'ponele'); ad('slide',p,-10); rafaga('tela',p+.03,P(3,'oso')-.08,.15,-5,.9,.12,dur=.2,fo=.05)
    s=P(3,'oso')-.05; ad('fanfarria',s,-12,dur=.5,fo=.15); pum(s,-7); ad('brillo',s+.15,-9); y=P(3,'y'); corte(y,-8); ad('motor',y,-9,dur=.62,fo=.1); ad('bocina',y+.12,-10,dur=.35,fo=.08); ad('jumpx',y+.02,-10)
    l=P(3,'laburo'); corte(l,-9); ad('rugido',l+.02,-5,dur=.6,fo=.2); ad('vidrio',l+.25,-7,dur=.4,fo=.1); rafaga('moneda',l+.1,T[4]-.05,.1,-12,1,.12)
    # 4 la escoba
    ad('ronca',T[4],-7,dur=.8,fo=.15); rafaga('juguete_1',T[4]+.14,T[4]+.62,.055,-13,1.2,.1,5); u=P(4,'cumpleaños')-.02; corte(u,-9); rafaga('popb_1',u,u+.24,.035,-9,.8,.12,7); ad('cerdo',u+.3,-6)
    r_=P(4,'sorpresa'); ad('bomba',r_,-5,pk=True,dur=.6,fo=.2); pum(r_,-3); ad('vivas',r_+.03,-8,dur=.65,fo=.12); ad('silbato',r_+.1,-13,dur=.4,fo=.1); x=P(4,'escoba'); corte(x,-9); ad('fuegop',x,-6,dur=.7,fo=.12); ad('whoosh',x+.02,-6); ad('espacio',x+.1,-13,dur=.6,fo=.15)
    # 5 el audio
    corte(T[5],-9); ad('notif',T[5]+.05,-8); rafaga('chipla',T[5]+.2,P(5,'audio')-.1,.27,-10,.9,.1,dur=.2,fo=.05); d=P(5,'audio'); rafaga('reloj',d,d+1.08,.12,-9,1,.15,2)
    for i in range(4): ad('sweep',d+i*.36,-12,r=1.1+.1*i)
    ad('huesos',d+1.08,-4); ad("viento",d+1.1,-14,dur=.3,fo=.1); h=P(5,'chancho')-.12; corte(h,-9); ad('burbujas',h,-10,dur=.7,fo=.15); ad('cerdo',h+.08,-6); ad('splash',h+.55,-6,dur=.35,fo=.1)
    # 6 cierre
    ad('chinchin',T[6],-10,dur=.5,fo=.15); ad('vivas',T[6],-12,dur=.6,fo=.15); rafaga('resorte',T[6]+.05,T[6]+.6,.3,-13,1.1); j=P(6,'espejo')-.05; ad('tambor',j,-6,dur=.55,fo=.08); rafaga('metal',j+.1,P(6,'desbloqueo')+.1,.11,-12,1.1,.1)
    b=P(6,'desbloqueo')+.12; ad('explo',b,-5,pk=True,dur=.6,fo=.2); ad('vidrior',b+.03,-10,dur=.4,fo=.1); ad('vivas',b+.05,-9,dur=.75,fo=.2); m=P(6,'te',1)-.02; corte(m,-9,.8); ad('tension',m,-10,dur=.85,fo=.1); ojos(m+.2,-9,.7); ad('chirrido',m+.47,-10,dur=.3,fo=.1)
    v=P(6,'y'); ad('cortina',v,-7,dur=.2,fo=.06); pum(v+.08,-4); rafaga('candado',v+.1,v+.58,.055,-3,.85,.09,5); w=P(6,'bloquear'); corte(w,-9); rafaga('piedras',w+.02,w+.55,.07,-9,.9,.1,4,dur=.12,fo=.04); ad('martillo',w+.2,-6); ad('martillo',w+.42,-6)
    te=P(6,'Tenia'); ad('grillos',te,-14,dur=.7,fo=.1); fe=P(6,'feo'); 
    for i in range(3): pum(fe+i*.2,-6+i,.9-.12*i)
    ad('triadas',fe,-10,dur=.8,fo=.2); amb('mosca',fe,fe+.8,-12); g=P(6,'mierda')+.42; corte(g,-8); rafaga('patitas',g+.05,END-.2,.2,-6,1,.1,dur=.18,fo=.04); ad('puerta',g+.05,-8); ad('trompeta',g+.12,-10,dur=.8,fo=.25)

_todo()
