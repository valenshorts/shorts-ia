exec(open('/home/claude/m/lib_cues.py').read())
ca=K(0,'cago')-.3; pe=K(0,'pecera')-.45; amb('bajoagua',0,ca,-7); ad('burb_1',.1,-6); ojos(.4,-12,.8); corte(ca,-7); ad('whoosh',ca+.15,-5,pk=True); ad('punch',ca+.3,2,pk=True); ad('vidrior',ca+.3,1); ad('metal',ca+.32,-6); pum(ca+.3,0); ad('hinchada',ca-.3,-18,dur=.6,fo=.1); ad('llanto',ca+.6,-14,r=.6,dur=1.2,fo=.4); corte(pe,-8); amb('burbujas',pe,T[1],-9); ad('risa',pe+.4,-14,r=.7,dur=.6,fo=.2)
le=K(1,'Le')-.1; amb('bajoagua',T[1],T[2],-9); ad('burb_2',T[1]+.2,-6); al=K(1,'Alemania')-.3; ad('popb_1',al,-3); ad('tela',al+.05,-9,dur=.4); ad('timpani',al+.05,-9,dur=.7,fo=.4); corte(le,-8)
for i in(0,1): ad('splashs',le+.15+i*.17,-5,pk=True); ad('golpe',le+.35+i*.17,-3,pk=True,r=.7)
c=K(1,'comida')-.35
for i in(0,1): entra(c+i*.12,-5,1+.2*i)
b=K(1,'bandera')-.35
for i in(0,1): entra(b+i*.15,-3,.8+.2*i); ad('tela',b+i*.15,-9,dur=.3)
me=K(2,'metio'); c4=K(2,'Cuatro')-.2; cc=K(2,'Cuatro',1)-.12; amb('bajoagua',T[2],c4,-9); ad('tambor',T[2]+.05,-12,dur=max(.5,me-T[2]-.1),fo=.05); ad('burb_3',me,-4); ad('llave',me+.05,-4); ad('succion',me+.4,-6); ad('sello',me+.75,-5,pk=True); corte(c4,-7)
for i in range(4): t=c4+i*.34; ad('punch',t,-1,pk=True); ad('whoosh',t+.08,-6,pk=True); ad('tela',t+.2,-3,dur=.25,fo=.1); pum(t+.19,-2)
ad('silbato',c4+1.4,-5); ad('buu',c4+.6,-14,dur=max(.6,cc-c4-.6),fo=.2); pum(cc+.1,1); ad('llanto',cc+.15,-13,r=.55,dur=.8,fo=.3); ad('silbato',cc+.3,-9)
l=K(3,'le')-.1; ac=K(3,'acerto')-.25; corte(T[3])
for i in range(8): ad('hoja_%d'%(i%3+1),l+i*.2,-10,dur=.2,fo=.08); ad('popb_%d'%(i%3+1),l+i*.2,-9,r=.9+.06*i)
for i in range(8): ad('sello',ac+i*.09,-4,pk=True,r=1+.05*i); ad('marimba',ac+i*.09,-10,r=2**([0,2,4,5,7,9,11,12][i]/12),dur=.3,fo=.2)
entra(K(3,'turro')-.3,-5); oc=K(3,'Ocho',1); pum(oc,1); ad('hinchada',oc,-9,dur=.9,fo=.4); ad('triadas',oc+.05,-8)
amb('hervor',T[4],K(4,'Lo')-.1,-12); re=K(4,'receta')-.4; t=T[4]+.1;i=0
while t<re: ad('madera',t,-5,pk=True,r=1.4+.1*(i%2)); ad('cuchillo',t,-13,pk=True); t+=.26; i+=1
ad('hoja_1',re,-5); entra(re+.05,-6); ad('grito',re+.2,-21,r=1.6,dur=.6,fo=.2); lo=K(4,'Lo'); corte(lo-.1,-8); ad('ding',lo+.1,-6,dur=.9,fo=.4); ad('chinchin',lo+.2,-9); ad('hinchada',lo,-16,dur=1,fo=.4)
pd=K(5,'perdia')-.3; al=K(5,'alemanes')-.35; es=K(5,'Espana')-.3; cu=K(5,'custodia')-.35; pu=K(5,'puta')-.2; amb('bajoagua',T[5],al,-9); ad('burb_1',pd,-4); ad('succion',pd+.35,-6); ad('sello',pd+.5,-6,pk=True); corte(al,-7); ad('buu',al,-6,dur=es-al,fo=.15); 
for i in range(4): ad('espada',al+.15+i*.33,-12,dur=.4,fo=.2,r=1+.1*i)
ad('mono' if 0 else 'aah',al+.5,-8); corte(es,-7); ad('timpani',es+.1,-7,dur=.8,fo=.4); ad('tela',es+.1,-8,dur=.4)
for i in range(5): ad('chasquido',es+.2+i*.17,-7,r=.7)
pasos(cu,cu+.4,.1,-6,.6); pum(cu+.35,-1); ad('metal',pu+.05,-9,r=1.8); 
ad('campana',T[6]+.1,-9,r=.7,dur=1.8,fo=.9); ad('arpa',T[6]+.2,-9,dur=1.8,fo=.8); amb('aleteo',T[6]+.1,K(6,'Famoso')-.15,-13); fa=K(6,'Famoso')-.15; corte(fa,-7)
for i in range(9): ad('camara',fa+.05+i*.21,-6,r=.9+.05*(i%4),pan=(-.6,.6,0)[i%3])
ad('hinchada',fa,-14,dur=1.9,fo=.5); rp=K(6,'representante')-.4; pasos(rp,rp+.3,.13,-7); ad('caja',rp+.35,-8,dur=.9,fo=.3); ad('monedas',rp+.6,-10)
br=K(7,'brazos')-.35; el=K(7,'eligio')-.2; ex=K(7,'ex')-.45; gi=K(7,'gil')-.2; amb('bajoagua',T[7],ex,-11); amb('corazon',T[7],br,-5,r=1.3); ad('arpa',br,-13,dur=1,fo=.5); 
for i in range(4): ad('succion',br+.1+i*.13,-7,r=1.2+.1*i)
ad('besito',br+.8,-6); corte(el,-7); ad('ojota',el+.15,3,pk=True,r=.8); pum(el+.15,1); ad('risa',el+.4,-13,r=.7,dur=.7,fo=.2); ad('scratch',ex-.1,-5); amb('vasoc',ex,END-1.0,-60); amb('chorrito',ex,END-.9,-14); ad('papelr',ex+.15,-3,dur=.8,fo=.2); ad('goma',gi,-12,r=1.4,dur=.4); ad('resorte',gi+.05,-4); fin_(END-1.02,-1)
