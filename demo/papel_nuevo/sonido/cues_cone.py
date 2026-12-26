exec(open('/home/claude/m/lib_cues.py').read())
ad('arpa',.05,-13,dur=1.2,fo=.6); chispas(.2,1.8); ad('robin',.2,-17,dur=1.8,fo=.4); se=K(0,'se'); corte(se-.15); ca=K(0,'caca'); ad('mordida',ca-.05,0,pk=True); ad('barro_1',ca,-3,pk=True); pum(ca,-4); ad('mordida',ca+.35,-6,pk=True,r=1.1)
corte(T[1]); ojos(T[1]+.35); no=K(1,'no')-.25; 
for i in range(5): ad('dados_2',no+i*.02,-60)
for i in range(4): ad('popb_%d'%(i%3+1),no+.05+i*.07,-13,r=.7)
ad('errorr',no+.4,-3); ag=K(1,'agarra')-.25; ad('whoosh',ag,-5,pk=True); ad('resorte',ag+.1,-9,r=.8)
for i in range(4): ad('succion',ag+.35+i*.42,-6,r=1.2+.1*i); ad('mordida',ag+.55+i*.42,-9,pk=True,r=1.2)
cc=K(1,'Calentita'); corte(cc-.15,-8); ad('sarten',cc,-11,dur=.8,fo=.3); ad('suspiro',cc+.2,-14,dur=1,fo=.4,r=1.3)
corte(T[2]); ad('desague',T[2]+.05,-9,dur=1.9,fo=.4); ad('burbujas',T[2]+.1,-12); amb('burbujas',T[2],K(2,'Entonces')-.2,-12); ad('goma',K(2,'jugo')-.2,-11,r=.7,dur=.6,fo=.2)
for i in range(3): ad('corcho_%d'%(i+1),K(2,'jugo')+.2+i*.3,-6)
e=K(2,'Entonces'); ad('scratch',e-.1,-6,r=.8); ad('whoosh',e+.05,-6,pk=True,r=.8); ad('mordida',e+.5,-6,pk=True); r2=K(2,'Repite',1); pum(r2,0); ad('whoosh',r2+.02,-4,pk=True); ad('mordida',r2+.3,-4,pk=True)
amb('grillos',T[3],K(3,'mes')-.35,-20); me=K(3,'mes')-.35
t=T[3]+.05;i=0
while t<me: ad('chirri',t,-13,r=.75+.12*(i%2),dur=.2,fo=.05); ad('madera',t+.06,-14,r=.7); t+=.24; i+=1
globos(T[3]+.1,me,.3,-13); corte(me); ad('globo',me+.1,-4,r=.7); ad('corazon',me+.1,-12,dur=.8,fo=.3)
for i in range(7): ad('popb_%d'%(i%3+1),me+.5+i*.14,-4,r=.9+.09*i); ad('ratonc',me+.6+i*.14,-18,dur=.2,fo=.1,r=1.2)
ad('besito',K(3,'nuevo')-.1,-3)
gi=K(4,'gil')-.3; amb('olas',T[4],gi,-12); ad('gemido' if 0 else 'madera',T[4]+.5,-12,r=.5); ad('campana',T[4]+.2,-15,r=.8,dur=1,fo=.5); corte(gi,-7); ad('madera',gi+.1,-3,pk=True,r=.7)
for i in range(9): ad('resorte',gi+.25+i*.21,-13,r=1.1+.1*(i%3),dur=.3,fo=.1)
au=K(4,'Australia')-.35; entra(au,-3,.7); ad('aah',au+.4,-13); vv=K(4,'Veinticuatro')-.15
for i in range(24): ad('popb_%d'%(i%3+1),vv+i*.035,-7,r=.8*2**(i/20),pan=.5*np.sin(i))
ad('triadas',vv+.85,-10)
corte(T[5]); di=K(5,'diez')-.3; ad('tensa',T[5]+.1,-9,dur=1.75,fo=.05); 
for i in range(40): ad('popb_%d'%(i%3+1),di+i*.035,-9,r=.7+.03*(i%20),pan=.6*np.sin(i*2))
ad('temblor',di,-7,dur=1.9,fo=.6); pu=K(5,'puta')-.2; ad('grito',pu,-14,r=1.3,dur=.9,fo=.3); pum(pu,-2); ma=K(5,'Mas'); corte(ma-.15,-7,.7); ad('laser',ma,-22,r=.5,dur=1,fo=.4)
for i in range(7): ad('chirri',ma+.1+i*.22,-16,r=1+.1*(i%3))
ad('triadas',K(5,'mundo')-.2,-13)
al=K(6,'alambrado')-.35; vi=K(6,'virus')-.4; si=K(6,'siguen')-.35
for i in range(3): ad('vidrio',T[6]+.35+i*.3,-6,pk=True); ad('spray',T[6]+.4+i*.3,-13,dur=.5,fo=.2)
corte(al,-8); ad('metal',al+.1,-10,r=.8)
for i in range(3): ad('resorte',al+.1+i*.28,-7,r=1+.15*i)
corte(vi,-7); ad('risas',vi+.1,-12,r=1.6,dur=1,fo=.3)
for i in range(5): ad('burb_%d'%(i%3+1),vi+i*.12,-9,r=1.3)
corte(si,-7); pum(si+.05,-4); ad('lata' if 0 else 'triadas',si+.2,-11); ad('juguete_1',K(6,'soretes'),-10)
ad('timpani',T[7]+.1,-7,dur=1,fo=.5); ad('hinchada',T[7]+.1,-15,dur=1.8,fo=.6); ad('tela',T[7]+.3,-9,dur=.6); co=K(7,'comiendo')-.35; ad('mordida',co+.4,-3,pk=True); ad('mordida',co+.75,-6,pk=True,r=1.2); av=K(7,'vos')-.35; corte(av,-7); ad('chorrito',av+.1,-10,dur=.7,fo=.2); cc=K(7,'cactus')-.35; ad('baja',cc,-5); ad('goma',cc+.1,-13,r=.7,dur=.4); ad('madera',cc+.5,-2,pk=True); pa=K(7,'papafrita')-.2; ad('sarten2',pa,-8,dur=.8,fo=.3)
for i in range(5): ad('papas',pa+i*.05,-9,r=1+.1*i)
fin_(END-1.02,-1)
