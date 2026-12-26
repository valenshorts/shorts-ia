exec(open('/home/claude/m/lib_cons.py').read())
ad('chipup',.05,-6); ad('errorr',.45,-10); ad('vapor',.9,-9,dur=.8,fo=.3); ma=K(0,'manda')-.35; corte(ma,-8); amb('motor',ma,K(0,'no')-.2,-10); ad('bocina',ma+.5,-8); 
for i in range(4): ad('sweep',ma+.2+i*.25,-13,r=1.2+.1*i)
no=K(0,'no'); corte(no-.15,-8); ad('grito',no+.05,-12,dur=.8,fo=.2); ad('errorr',no+.6,-12,r=1.1); rem('pelotudo'); 
ad('auto',T[1],-8,dur=.8,fo=.3); ad('chirri',T[1]+.1,-14); ad('goma',T[1]+.6,-10); pr=K(1,'pregunta')-.35; entra(pr,-4); ad('triadas',pr+.1,-14); tres_('Papafritas','papas',-5); ad('sarten2',K(1,'Papafritas'),-10,dur=.8,fo=.3); err()
amb('motor',T[3],T[4],-10); co=K(3,'conejo')-.4; ad('auto',co,-2,dur=1.4,fo=.4); ad('chirri',co+.05,-7); ad('grito',co+.3,-10,dur=.9,fo=.2)
for i in range(3): ad('whoosh',co+.2+i*.3,-6)
corte(T[4],-9); ad('arpa',T[4]+.1,-10,dur=1.2,fo=.4); ba=K(4,'barrera')-.35; ad('ding',ba,-8); ad('chinchin',ba+.3,-6); ad('sirvo',ba+.6,-12,dur=.7,fo=.2); globos(ba,T[5],.25,-13); ad('crujido',ba+.1,-9,r=1.3)
corte(T[5],-9); ad('vacaa',K(5,'vaca')-.2,-3); ad('oveja',T[5]+.2,-20); en_=K(5,'ingles')-.45; entra(en_,-4); ad('cucharita',en_+.2,-7); ad('vacaa',en_+.4,-7,r=1.15)
ad('auto',T[6],-6,dur=1.1,fo=.4); ad('chirri',T[6]+.7,-10); ad('ding',T[6]+1.1,-8); ex=K(6,'ex')-.55; ad('crujido',ex,-3); ad('triadas',ex+.15,-7); ad('besito',ex+.6,-9); g=K(6,'GPS')-.45; corte(g,-9); ad('chipup',g+.1,-6); ad('ding',K(6,'ha')-.1,-7); ad('ding',K(6,'destino'),-7,r=1.25); ad('risas',K(6,'boludo'),-9,dur=1,fo=.4); fin2('boludo')
