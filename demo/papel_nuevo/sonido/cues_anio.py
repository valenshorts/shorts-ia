exec(open('/home/claude/m/lib_cons.py').read())
ad('explolej',.1,-7); ad('explolej',1.1,-9,r=1.2); ad('silbato',.4,-16,dur=.4,fo=.1); ad('risa',.8,-12,dur=.6,fo=.2); ad('clink',1.4,-8); no=K(0,'no',1)-.15; corte(no,-7); si=K(0,'sidra')-.5; ad('corcho_2',si,3,pk=True); ad('spray',si+.03,-6,dur=.7,fo=.2); ad('sirvo',si+.4,-12,dur=.5,fo=.2); rem('pelotudo')
corte(T[1],-10); amb('grillos',T[1],K(1,'Vejetes')-.2,-19); ad('ronca',T[1]+.1,-5,dur=1.3,fo=.2); ad('ronca',T[1]+1.4,-6,dur=1.1,fo=.2); ad('reloj',T[1],-8,dur=2.3,fo=.2); tres_('Vejetes','madera',-6,.6); ad('suspiro',K(1,'Vejetes')+.1,-9,dur=.8,fo=.3); err()
corte(T[3],-10); ma=K(3,'matambre')-.35; ad('reloj',T[3],-5,dur=max(.5,ma-T[3])); ad('barro_1',ma,0,pk=True,r=.8); ad('barro_2',ma+.12,-4); ad('reloj',ma+.2,-11,dur=.9,fo=.2,lp=900); ad('ding',ma+.3,-13)
corte(T[4],-10); ca=K(4,'calzones')-.35; ad('slide',ca,-5); ad('goma',ca+.28,0,pk=True); el=K(4,'elefante')-.35; ad('elef',el+.05,-5,dur=1.1,fo=.3); globos(el,T[5],.28,-13)
corte(T[5],-10); mi=K(5,'millon')-.6; 
for i in range(3): ad('tick',T[5]+.4+i*.35,-4)
ad('metal',mi,-5,pk=True,r=.7); t=mi+.35;i=0
while t<T[6]-.05: ad('tick',t,-3,r=1.1); ad('madera',t,-11,r=1.6); t+=1/7
de=K(6,'dejo')-.2; corte(T[6],-9)
for x,r in((.05,1),(.45,1.2),(.8,.9)): ad('explofi' if False else 'explolej',T[6]+x,-4,r=r); ad('silbato',T[6]+x+.1,-19,dur=.3,fo=.1)
ad('vivas',T[6]+.1,-13,dur=1.2,fo=.4); ad('scratch',de-.05,-4); ad('eructo',de+.3,-8); pl=K(6,'platos')-.4; ad('vasoc',pl,-3); ad('clink',pl+.2,-6); amb('mosca',pl+.2,K(6,'Feliz')-.2,-14); cu=K(6,'cunado')-.45; pum(cu,-5,.7); ad('ronca',cu+.3,-5,dur=1.6,fo=.3); fe=K(6,'Feliz')-.15; corte(fe,-9); ad('chiflido',fe+.25,-9,dur=.4,fo=.1); fin2('forro')
