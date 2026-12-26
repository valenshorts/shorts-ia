exec(open('/home/claude/m/lib_cues.py').read())
amb('grillos',0,T[1],-21); oj=K(0,'ojotas'); pasos(.1,oj-.1,.17,-17,1.5); ad('ojota',oj,-3,pk=True); ad('whoosh',oj+.1,-6,pk=True); pasos(oj+.25,K(0,'ni'),.13,-12,1.3); ad('scratch',K(0,'ni')-.1,-5); ad('errorr',K(0,'zorro'),-5); ojos(K(0,'zorro')+.3)
corte(T[1]); ad('viento',T[1],-20,dur=2.4,fo=.5); ar=K(1,'argentino')-.2; ad('corcho_2',ar+.1,-4); ad('sirvo',ar+.2,-15,dur=.9,fo=.2); ad('hinchada',ar+.1,-17,dur=1.2,fo=.5); ci=K(1,'ciencia')-.3; corte(ci); ad('lapiz',ci+.1,-13,dur=.8,fo=.1); tr=K(1,'trucho'); ad('sello',tr,2,pk=True); pum(tr,-3); 
af=K(2,'afano')-.2; amb('grillos',T[2],T[3],-22); ad('sirena',T[2],-60); ad('whoosh',af,-4,pk=True)
for w,r in(('zapatillas',.8),('ojotas',1.),('ropa',1.2)): t=K(2,w); ad('ojota' if w!='ropa' else 'tela',t,-2,pk=w!='ropa',r=r,dur=.4); ad('whoosh',t+.12,-9,pk=True,r=1.2)
pa=K(2,'Un',1); pasos(pa,T[3]-.1,.16,-10,1.2); ad('risa',K(2,'turro')-.1,-13,r=1.4,dur=.8,fo=.3); ad('perro',pa+.4,-16)
corte(T[3]); ojos(T[3]+.25,-11,1.6); ad('popb_1',T[3]+.45,-9); ad('popb_2',T[3]+.65,-8,r=1.2); na=K(3,'Nadie'); ad('juguete_1',na,-8,r=.7); ll=K(3,'lleva'); 
for i in range(4): ad('tela',ll+i*.35,-9,dur=.3,fo=.1,r=1+.1*i); ad('barro_%d'%(i%3+1),ll+.2+i*.35,-15)
ad('triadas',K(3,'listo'),-13)
amb('grillos',T[4],T[5],-22); ad('aah',T[4]+.3,-9); ad('perro',T[4]+.1,-12); ti=K(4,'tira'); ad('whoosh',ti-.05,-6,pk=True); pum(ti+.12,-2); ad('arena_1',ti+.14,-6); ad('suspiro',K(4,'cierra')-.1,-12,dur=1.2,fo=.4); ad('campana',K(4,'muerto'),-10,r=.6,dur=1.5,fo=.8); os=K(4,'Dale'); corte(os-.05,-7); ad('abucheo2',os,-13,dur=2.0,fo=.6); 
for i in range(5): ad('camara',os+.1+i*.27,-10,r=1+.05*i)
ad('timpani',os+.3,-12,dur=.8,fo=.4)
ad('llanto',T[5]+.1,-14,r=.6,dur=1.6,fo=.4); pasos(T[5]+.1,T[5]+2,.24,-12); le=K(5,'levanta'); ad('sube',le-.1,-9,dur=.35); ad('resorte',le,-9); ad('tela',le+.25,-10,dur=.4); ad('chiflido',K(5,'nada')-.1,-16,r=.9,dur=.6,fo=.2); ojos(K(5,'sorete')-.2,-10,1.5)
corte(T[6]); ca=K(6,'caga')-.2; ad('goma',ca-.1,-10,r=.6,dur=.5,fo=.1); 
for i in range(4): ad('barro_%d'%(i%3+1),ca+.3+i*.33,-2,pk=True,r=.8+.05*i)
amb('mosca',ca+.2,K(6,'Tiene')-.15,-10); tt=K(6,'Tiene')-.15; corte(tt,-6); ad('auto',tt+.1,-14); ad('inodoro',tt+.3,-7,dur=1.7,fo=.4); ad('chiflido',tt+.5,-17,r=.8); 
corte(T[7]); ad('metal',T[7]+.2,-13); ad('sello',K(7,'trucho'),0,pk=True); m=K(7,'muerto'); ad('whoosh',m-.1,-8,pk=True); pum(m+.05,-5); so=K(7,'Sos'); ad('scratch',so-.12,-4); pum(K(7,'vos'),0); te=K(7,'termo'); ad('lata',te-.1,-2); ad('sirvo',te+.05,-14,dur=.6,fo=.2); ad('calor' if 0 else 'vapor',te+.1,-14,dur=.8,fo=.4); fin_(END-1.02,-1)
