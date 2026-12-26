exec(open('/home/claude/m/lib_cues.py').read())
def foca(t,g=-7,r=1.7,n=3,p=.23):
    for i in range(n): ad('perro',t+i*p,g+R.uniform(-1,1),r=.62*r/1.7*R.uniform(.95,1.05)); ad('oso',t+i*p,g-7,r=1.6,dur=.2,fo=.08)
amb('olas',0,T[2],-14); foca(.3,-6); co=K(0,'copo')-.3; corte(co,-7); ad('whoosh',co+.15,-6,pk=True); pum(co+.28,1); ad('madera',co+.3,-2,pk=True,r=.6); ad('resorte',co+.35,-10,r=.7); pa=K(0,'paga')-.35; ad('papelr',pa,-7,dur=.5); ad('caja',K(0,'sombrilla')-.2,-10,dur=.7,fo=.3); ad('errorr',K(0,'sombrilla')+.1,-10)
foca(T[1]+.2,-4,1.5,2); e=K(1,'En'); corte(e-.1)
for i in range(8): ad('popb_%d'%(i%3+1),e+i*.16,-10,r=.6+.05*i); 
for i in range(4): foca(e+.4+i*.55,-11,1.4+.2*i,2)
ma=K(1,'machos')-.3
for i in range(3): entra(ma+i*.1,-7,.7+.1*i)
to=K(1,'Todos'); pum(to,-1); foca(to+.05,-4,1.7,3,.17)
corte(T[2]); 
for i in range(7): ad('kick',T[2]+.1+i*.36,-7,pk=True); ad('shaker',T[2]+.28+i*.36,-13,dur=.15)
ad('hinchada',T[2],-17,dur=2,fo=.5); ad('clink',T[2]+.7,-9); tr=K(2,'trescientos')-.35; corte(tr,-8); ad('whoosh',tr+.1,-6,pk=True,r=.7); pum(tr+.25,3); ad('explo',tr+.25,-3,dur=1,fo=.5); ad('resorte',tr+.45,-3); ad('chiflido',tr+.5,-9,r=1.2,dur=.7,fo=.3); ad('grito',tr+.6,-15,r=1.4,dur=1,fo=.3)
ca=K(3,'cagan')-.35; al=K(3,'al')-.1; ol=K(3,'olor')-.35; amb('ronca',T[3],ca,-5); amb('olas',T[3],T[5],-20); corte(ca,-8); ad('goma',ca,-9,r=.5,dur=.4)
for i in range(4): ad('barro_%d'%(i%3+1),ca+.2+i*.16,-1,pk=True,r=.6+.06*i)
amb('mosca',ca+.4,al,-12); corte(al,-9); ad('ronca',al+.2,-11,dur=1.2,fo=.3); ad('aah',al+.4,-12); ad('vapor',ol,-9,dur=1.4,fo=.5); ad('tose' if 0 else 'jadeo',ol+.05,-12,dur=.6,fo=.2); ad('baja',ol+.35,-7); pum(ol+.8,0); ad('arena_2',ol+.82,-6); ad('triadas',ol+1.0,-60); ad('mosca',ol+.9,-11,dur=.8,fo=.2)
ojos(T[4]+.4,-9); le=K(4,'Lejos'); corte(le-.12,-6); ad('laser',le,-60); ad('slide',le,-8); foca(le+.35,-16,2.4,2,.2); ve=K(4,'En')-.1; corte(ve); foca(ve+.3,-3,1.35,3,.3); ha=K(4,'haren')-.4
for i in range(15): ad('popb_%d'%(i%3+1),ha+i*.05,-6,r=.9+.05*i,pan=(-.5,.5)[i%2])
globos(ha+.8,T[5],.25,-14); ad('besito',K(4,'turro')-.1,-6); foca(ha+.9,-13,2.4,2)
foca(T[5]+.15,-3,1.4,4,.22); ad('whoosh',T[5]+.5,-9,pk=True); no=K(5,'no',1)-.25; corte(no,-7); ad('errorr',no+.25,-2); se=K(5,'Semanas')-.15; corte(se)
for i in range(6): ad('reloj',se+.1+i*.3,-8,r=1+.05*i)
ad('desague',se+.5,-9,r=.7,dur=1.3,fo=.4); ad('suspiro',K(5,'enfermo')-.3,-10,r=.8,dur=.9,fo=.3)
amb('olas',T[6],T[7],-13); ad('viento',T[6],-21,dur=2.5,fo=.8); foca(T[6]+.8,-15,1.3,1); ad('suspiro',T[6]+1.3,-10,r=.7,dur=1.3,fo=.4); ad('aleteo',T[6]+.3,-14,dur=1.2,fo=.4); mo=K(6,'morfando')-.3; pa=K(6,'Patetico')-.15; corte(mo,-9); ad('lata',mo+.1,-9)
for i in range(4): ad('mordida',mo+.3+i*.42,-7,pk=True,r=.85+.1*(i%2)); 
amb('mosca',mo,pa,-13); ad('huesos',mo+.4,-14,dur=1.2,fo=.3); ad('madera',pa+.05,-6,pk=True); ad('baja',pa+.1,-7)
ad('goma',T[7]+.2,-11,r=.6,dur=.5); so=K(7,'soltero')-.25; ad('vidrio',so+.1,-9); ad('baja',so+.15,-12); ad('hoja_1',K(7,'laburo')-.2,-12); ti=K(7,'tirado')-.2; pum(ti+.05,-2); ad('arena_1',ti+.08,-4); amb('ronca',ti+.3,K(7,'No')-.1,-8); no=K(7,'No'); ad('scratch',no-.1,-6); foca(no+.4,-9,1.6,2); vo=K(7,'vos')-.25; pum(vo+.05,1); ad('resorte',vo+.1,-9,r=.7); ad('ronca',vo+.4,-13,dur=1,fo=.3); p=K(7,'papafrita')-.2; ad('sarten2',p,-8,dur=.8,fo=.3)
for i in range(5): ad('papas',p+i*.05,-9,r=1+.1*i)
fin_(END-1.02,-1)
