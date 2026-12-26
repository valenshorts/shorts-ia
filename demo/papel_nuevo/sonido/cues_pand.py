exec(open('/home/claude/m/lib_cons.py').read())
ad('campana',.05,-15,r=1.8,dur=.8,fo=.3); ha=K(0,'hablar')-.5; entra(ha,-3,.7); 
t=ha+.1;i=0
while t<K(0,'no')-.2: ad('cluck',t,-7,r=1.1+.12*(i%3)); t+=.19;i+=1
ad('aah',ha+.2,-12); no=K(0,'no'); corte(no-.15,-7)
for i in range(4): ad('cluck',no+.1+i*.2,-10,r=.9+.1*(i%3))
rem('boludo'); corte(T[1]); pa=K(1,'pasas')-.4; ad('metal',T[1]+.2,-10,r=1.6); ad('tensa',T[1]+.2,-10,dur=max(.3,pa-T[1]-.2)); ad('corcho_1',pa,-1,pk=True); ad('grito',pa+.05,-9,r=1.3,dur=.9,fo=.2); ad('gota_1',pa+.4,-9); tres_('Asesinos','espada',-9,1.1); ad('braam',K(1,'Asesinos')-.1,-13,dur=1,fo=.5); err()
corte(T[3],-10); tu=K(3,'turron')-.45; ad('arpa',tu,-8,dur=1.3,fo=.5); entra(tu+.2,-5,.8); ad('corazon',tu+.4,-7); globos(tu+.2,T[4],.25,-13); ad('besito',K(3,'soltero')+.1,-6)
pi=K(4,'pileta')-.15; ad('baja',T[4]+.05,-7,dur=max(.4,pi-T[4]-.05)); ad('splash',pi,2,pk=True); ad('splashs',pi+.25,-6); amb('olas',pi,T[5],-14); fl=K(4,'flotadores')-.35; ad('goma',fl,-3); ad('goma',fl+.15,-4,r=1.2); ad('burb_1',fl+.4,-9)
corte(T[5],-9); gi=K(5,'gimnasio')-.5; ad('metal',gi,-3,pk=True,r=.7); t=gi+.1;i=0
while t<T[6]-.1: ad('jadeo',t,-10,dur=.35,fo=.1,r=.9); ad('metal',t+.38,-9,r=.8); t+=.78;i+=1
corte(T[6]); amb('olasr',T[6],K(6,'que')-.4,-13); ad('goma',T[6]+.2,-6,r=.7); ad('goma',T[6]+.7,-6,r=.8); ad('aah',T[6]+.4,-10); nv=K(6,'novio')-.35; entra(nv,-5); ad('besito',nv+.4,-6); globos(nv,K(6,'que')-.4,.3,-14); qu=K(6,'que')-.35; ad('scratch',qu-.05,-4); amb('mosca',qu,END-1.2,-13); ad('hervor',qu,-24,dur=1); ad('crujido',K(6,'seco'),-7); ad('crujido',K(6,'heladera'),-9,r=.8); fin2('vos')
