exec(open('/home/claude/m/lib_cons.py').read())
ad('brillo',.1,-9); bl=K(0,'bloqueo')-.1; ad('sello',bl,-1); ad('metal',bl+.02,-3,pk=True,r=.7); re=K(0,'refleja')-.35; corte(re,-8); ad('aah',re+.15,-9); ad('ding',re+.4,-8,r=1.3); ad('triadas',re+.5,-14); ca=K(0,'calmate')-.3; corte(ca,-10); ad('jadeo',ca+.1,-8,dur=.6,fo=.2,r=1.2); rem('papafrita','sarten2',-9)
for i in range(5): ad('papas',K(0,'papafrita')-.2+i*.05,-9,r=1+.1*i)
corte(T[1]); ad('llanto',T[1]+.2,-14,dur=.9,fo=.2); fl=K(1,'flores')-.5; entra(fl,-4); ad('arpa',fl,-12,dur=1,fo=.4); tres_('Zapallos','madera',-4,.8); err()
corte(T[3],-10); ad('oso',T[3]+.3,-7,dur=.9,fo=.3); os=K(3,'oso')-.4; ad('tela',os,-4,dur=.4); ad('goma',os+.1,-7); la=K(3,'laburo')-.6; corte(la,-9)
t=la+.1;i=0
while t<T[4]-.1: ad('tick',t,-6,r=.9+.1*(i%4)); t+=.11;i+=1
ad('papelr',la+.4,-9); ad('oso',la+.6,-12,dur=.6,fo=.2)
amb('grillos',T[4],K(4,'sorpresa')-.4,-15); so=K(4,'sorpresa')-.35; ad('tick',so-.05,-2); pum(so,-6); ad('vivas',so+.05,-9,dur=1.5,fo=.4); ad('silbato',so+.2,-14,dur=.5,fo=.2); ad('corcho_1',so+.3,-3,pk=True); chispas(so+.3,T[5],.3,-14)
corte(T[5],-10); ad('chipla',T[5]+.1,-9); t=T[5]+.3;i=0
while t<K(5,'chancho')-.5: ad('cluck',t,-11,r=.9+.12*(i%4)); t+=.21;i+=1
ch=K(5,'chancho')-.45; corte(ch,-9); ad('cerdo',ch+.15,-4); ad('ronca',ch+.75,-7,dur=1,fo=.3)
corte(T[6]); ad('ding',T[6]+.05,-6); ad('vivas',T[6]+.1,-14,dur=1,fo=.3); mi=K(6,'miro')-.35; ad('slide',mi,-10); ojos(mi+.3,-9,.8); ad('tambor',mi+.4,-11,dur=1,fo=.3); b2=K(6,'bloquear')-.4; ad('sello',b2,1); ad('metal',b2+.02,-1,pk=True,r=.6); pum(b2,-3); te=K(6,'Tenia')-.15; corte(te,-10); fe=K(6,'feo')-.25; ad('triadas',fe,-9); amb('mosca',fe,END-1.1,-10); fin2('feo')
