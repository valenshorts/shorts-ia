exec(open('/home/claude/m/lib_cues.py').read())
ad('campana',.05,-13,r=1.6,dur=1.2,fo=.6); ad('cerdo',.25,-2); ad('metal',.5,-10,r=1.6); ad('metal',.75,-11,r=1.8); ad('cerdo',1.1,-5,r=1.2); mv=K(0,'mas')-.15; corte(mv,-7); ad('madera',mv+.3,-1,pk=True,r=1.2); ad('madera',mv+.55,-3,pk=True,r=.9); ad('risa',mv+.6,-13,r=1.3,dur=.6,fo=.2); ad('triadas',mv+.35,-13)
corte(T[1]); ad('cerdo',T[1]+.2,-3); ad('cerdo',T[1]+.65,-6,r=1.2); es=K(1,'Estados')-.3; entra(es,-5,.8); ad('tela',es+.05,-10,dur=.4); vi=K(1,'videojuegos')-.3; ad('chipup',vi-.2,-7)
for i in range(7): ad('chipmon' if i%3==0 else 'chipsal',vi+.25+i*.27,-12,r=1+.08*(i%4)); ad('tick',vi+.1+i*.27,-9)
po=K(1,'Posta'); pum(po,-5); ad('cerdo',po+.1,-3,r=.9)
ro=T[2]+.33; ad('explo',ro,-4,dur=.9,fo=.4); ad('vidrior',ro,-5,dur=.7,fo=.3); ad('chipdown',ro+.1,-6); amb('sarten',ro,K(2,'siguieron')-.2,-14); ad('cerdo',ro+.4,-5,r=1.3); si=K(2,'siguieron')-.2; corte(si,-8)
t=si+.05;i=0
while t<T[3]-.05: ad(['chipsal','chipmon','chipla'][i%3],t,-10,r=1+.1*(i%4)); ad('tick',t+.08,-8); t+=.19; i+=1
ad('cerdo',K(2,'enfermos')-.1,-5,r=.8)
me=K(3,'mentira')-.25; amb('chicharras',T[3],T[4],-17); t=T[3]+.1;i=0
while t<me: ad('gota_%d'%(i%2+1),t,-6,r=.8+.1*(i%3)); t+=.21;i+=1
ad('jadeo',T[3]+.2,-10,dur=1.5,fo=.3); corte(me,-8); ad('cerdo',me+.3,-5); ad('metal',K(3,'casi')-.1,-13,r=1.8); na=K(3,'Nada'); ad('ding',na-.05,-6,dur=.9,fo=.4); chispas(na,T[4],.25,-13)
ba=K(4,'barro')-.35; ad('cerdo',T[4]+.05,-5,r=1.2); ad('sube',T[4]+.1,-9,dur=max(.3,ba-T[4]-.1)); ad('splash',ba,2,pk=True); ad('barro_1',ba,2,pk=True,r=.6); pum(ba,-1); 
for i in range(5): ad('barro_%d'%(i%3+1),ba+.5+i*.17,-7,r=.9+.1*i)
ad('suspiro',K(4,'puta')-.1,-11,dur=1,fo=.3); no=K(4,'No'); corte(no-.1,-8); ad('cerdo',no+.2,-7,r=.9); ai=K(4,'aire')-.3; ad('ding',ai,-8,dur=.5,fo=.2); amb('vientod',ai+.1,T[5],-4); ad('brillo',ai+.5,-13)
pi=K(5,'pija')-.35; ti=K(5,'tirabuzon')-.3; sa=K(5,'sacacorchos')-.35; lo=K(5,'concha')-.2; ojos(T[5]+.4,-10,.7); ad('cerdo',T[5]+.8,-8); ad('madera',pi-.2,-5,pk=True); ad('campana',pi+.1,-12,r=1.6,dur=.7,fo=.3); globos(pi,ti,.3,-14); corte(ti,-7); ad('espada',ti+.05,-9,dur=.9,fo=.3,r=1.3)
for i in range(6): ad('llave',sa+.05+i*.11,-6,r=1+.07*i)
ad('corcho_1',lo+.05,4,pk=True); ad('spray',lo+.08,-7,dur=.6,fo=.2); ad('aah',lo+.3,-9)
cu=K(6,'cuatrocientos')-.6; corte(T[6]); ad('sirvo',cu+.05,-3,dur=1.6,fo=.2); ma=K(6,'Mas'); ad('slide',ma-.05,-7); la=K(6,'lata')-.25; ad('lata',ma+.05,-4); ad('chirri',ma+.5,-13,r=1.2); an=K(6,'animal')-.35; ad('cerdo',an+.1,-3,r=.8); ad('lata',an,-10,r=1.2)
pl=K(7,'play')-.3; corte(T[7],-8); ad('hinchada',T[7]+.1,-17,dur=2.2,fo=.5); entra(pl,-4); ad('chipup',pl+.05,-9); ai=K(7,'aire')-.25; entra(ai,-4,1.2); ad('vientod',ai,-9,dur=.8,fo=.3); s2=K(7,'sacacorchos')-.3; entra(s2,-4,1.4); ad('corcho_2',s2+.1,-4); ad('cerdo',s2+.3,-5); vo=K(7,'vos')-.25; ad('scratch',vo-.05,-3); amb('grillos',vo,END-1.2,-16); hi=K(7,'hielo')-.3; ad('hielos',hi,-1); ad('hielo',hi+.1,-7); ad('gota_1',hi+.5,-9); p=K(7,'papafrita')-.2; ad('sarten2',p,-8,dur=.8,fo=.3)
for i in range(5): ad('papas',p+i*.05,-9,r=1+.1*i)
fin_(END-1.02,-1)
