exec(open('/home/claude/m/lib_cues.py').read())
amb('selva',0,T[1],-19)
def yuyo(a,b,g=0):
    ad('mono',a,-9+g,dur=min(3,b-a),fo=.3,r=1.1)
    t=a; i=0
    while t<b-.05: ad('hoja_%d'%(i%3+1),t,-9+g,r=1.4,dur=.2,fo=.08,pan=(-.3,.3)[i%2]); t+=.115; i+=1
    globos(a+.1,b,.28,-14+g)
ojos(.3,-12,.8); qu=K(0,'quilombos')-.3; corte(qu,-7); ad('mono',qu,-7,dur=.9,fo=.15,r=1.3); pum(qu+.25,-4); pum(qu+.55,-3); co=K(0,'cogiendo')-.3; pr=K(0,'primo')-.6; corte(co,-6); yuyo(co,pr); ad('camara',pr+.05,-2); ad('foto_1',pr+.05,-8); ad('risa',pr+.3,-15,dur=.6,fo=.2)
amb('selva',T[1],K(1,'noventa')-.3,-20); corte(T[1]); ad('mordida',T[1]+.5,-10,r=1.2); ad('juguete_2',T[1]+.9,-12); nn=K(1,'noventa')-.3; corte(nn,-7); ad('laser',nn,-20,r=.6,dur=1,fo=.4)
for i in range(12): ad('marimba',nn+.1+i*.22,-19,r=.8+.07*(i%6),dur=.3,fo=.15,pan=(-.4,.4)[i%2])
entra(nn+.1,-6); entra(nn+.35,-6,1.2); ve=K(1,'Que'); corte(ve,-8); ad('baja',ve+.1,-9); ad('suspiro',ve+.3,-11,dur=1,fo=.4); ad('risa',ve+.4,-17,dur=1,fo=.3)
amb('selva',T[2],T[3],-21); c=[K(2,'Cogen',i)-.12 for i in range(3)]; 
for i in range(6): ad('popb_%d'%(i%3+1),T[2]+.1+i*.1,-7,r=1.2-.08*i)
yuyo(c[0],K(2,'pelean')-.45); p=K(2,'pelean')-.45; ad('mono',p,-8,dur=.8,fo=.1,r=1.35); pum(p+.2,-3); pum(p+.55,-2); yuyo(c[1],K(2,'amigan')-.45,1); a=K(2,'amigan')-.45; ad('besito',a+.4,-6); ad('sello',a+.2,-14); yuyo(c[2],K(2,'concha')-.2,2); l=K(2,'concha')-.2; ad('scratch',l-.05,-5); ad('aah',l+.15,-8); ojos(l+.5,-12)
amb('selva',T[3],T[4],-21); ad('sube',T[3]+.05,-12,r=1.6,dur=.4); ad('madera',T[3]+.45,0,pk=True); ad('papelr',T[3]+.5,-12,dur=.3); pum(T[3]+.45,-6); ojos(T[3]+.95,-10); va=K(3,'vacia')-.25; ad('aleteo',va,-10,dur=1.2,fo=.4); qe=K(3,'Y'); corte(qe,-8); pasos(qe,qe+1.2,.2,-13); ad('besito',qe+.9,-8); ad('juguete_3',qe+.3,-11,r=.7); cg=K(3,'Cogieron')-.15; pum(cg+.1,-2); ad('grito',cg+.15,-17,r=1.5,dur=.7,fo=.2)
for i in range(8): ad('madera',cg+.1+i*.115,-7,r=.8+.08*(i%2)); ad('papas',cg+.1+i*.115,-13,dur=.1)
globos(cg,T[4],.2,-12)
corte(T[4]); ad('timpani',T[4]+.1,-6,dur=.9,fo=.4); ad('tambor',T[4]+.2,-16,dur=1.2,fo=.3); si=K(4,'Si'); 
for i in range(6): ad('golpe',si+.1+i*.26,-10,r=.6+.05*(i%2))
ju=K(4,'juntan')-.35; pasos(ju,ju+.75,.075,-9,.9); ad('mono',ju+.1,-8,dur=1.0,fo=.2,r=1.2); ca=K(4,'cagando')-.4; corte(ca,-6); ad('mono',ca,-5,dur=1.9,fo=.3,r=1.25); pasos(ca,T[5],.09,-11); ad('sarten2',ca+.5,-9,dur=.3,fo=.1); 
for i in range(3): ad('ojota',ca+.35+i*.42,-5,pk=True,r=1.2)
ad('viento',T[5],-18,dur=2.2,fo=.4); ad('hoja_1',T[5]+.2,-9); ad('mono',T[5]+.3,-20,dur=1,fo=.3); cc=K(5,'Calladito'); ad('gota_1',cc+.05,-3); ad('gota_2',cc+.6,-5); ad('llanto',cc+.2,-19,r=.7,dur=.7,fo=.3)
amb('selva',T[6],T[7],-21); 
for i in range(7): ad('reloj',T[6]+.1+i*.19,-11)
mo=K(6,'morfar')-.3; ad('besito',mo-.35,-7); corte(mo,-9); 
for i in range(9): ad('mordida',mo+.15+i*.33,-9,pk=True,r=1.2+.1*(i%3),pan=(-.4,.4,0)[i%3])
ad('eructo',K(6,'hijos'),-9,r=1.2)
corte(T[7]); ad('ding',T[7]+.3,-14,dur=.7,fo=.3); co=K(7,'cogen')-.3; yuyo(co,K(7,'Vos')-.1,-1); 
for i in range(6): ad('madera',co+.1+i*.13,-10,r=.8)
vo=K(7,'Vos'); ad('scratch',vo-.12,-3); amb('grillos',vo,END-1.2,-17); ag=K(7,'aguinaldo')-.35; ad('caja',ag,-9,dur=1.0,fo=.3); ad('monedas',ag+.2,-12); ad('chirri',ag+.5,-12,r=.7); pe=K(7,'pelotudo')-.25; ad('resorte',pe-.05,-8); pum(pe+.05,-1); ad('ojota',pe+.05,-3,pk=True,r=.7); fin_(END-1.02,-1)
