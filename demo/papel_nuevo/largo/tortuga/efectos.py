# musica: (tema, desde, hasta, compas de arranque, dB, filtro)
MUS=[('funk',0.,at('A3',d=-.35),6,0,None),('piano',at('A3'),at('A3','mierda',d=-.1),1,1,None),('funk',at('A4'),at('A4','una',1,-.05),18,0,None),('funk',at('A5'),fin('TIT')-.25,26,0,None),
('hiphop',at('B1'),at('B4',d=-.25),21,1,750),('swing',at('B4'),fin('B6')-.3,10,0,None),('hiphop',at('B7'),at('B7','esperando',d=-.1),17,1,900),
('funk',at('C1'),at('C2','hasta',d=-.12),10,0,None),('cumbia',at('C2','hasta',d=.3),at('C3','farol',3,-.25) if sum(w['n']=='farol' for w in S['C3']['w'])>2 else at('C3','enamoraste',d=.55),9,0,None),('hiphop',at('C4'),fin('C4')-.3,17,0,None),('swing',at('C5'),at('C6','tu',1,-.15),14,0,None),('swing',at('C6','suelta',d=-.2),fin('C6')-.4,26,-1,None),
('funk',at('C7'),fin('C7')-.45,30,1,None),('soul',at('C8'),fin('C8')-.4,25,-1,None),('funk',at('D1'),at('D1','no',d=-.15),42,0,None),('soul',at('D2'),fin('D3')-.3,29,-1,None),('hiphop',at('D4'),fin('D5')-.45,25,0,None),
('swing',at('E1','porque',d=-.1),fin('E1')-.3,22,-.5,None),('funk',at('E2'),fin('E2')-.3,48,-1,None),('soul',at('E3'),fin('E3')-.05,41,0,None),('hiphop',at('E5'),fin('E5')-.25,33,0,None),('swing',at('E6'),fin('E6')-.4,10,0,None),
('hiphop',at('F1'),at('F2','no',1,-.1),17,0,None),('swing',at('F2','tortugas',1,-.1),fin('F2')-.2,30,0,None),('funk',at('F3','tranquila',d=-.05),fin('F3')-.3,54,.5,None),('soul',at('F4'),fin('F5')-.4,25,-1.5,None),('soul',at('F6'),at('F6','doce',d=-.12),45,-1,None),('funk',at('F7','sos',2,-.1),fin('F7')-.3,30,1,None),
('soul',at('G1'),fin('G1')-.3,33,-1,None),('hiphop',at('G2'),fin('G3')-.6,41,0,None),('piano',at('G4'),at('G5','mierda',d=-.1),1,2,None),('funk',at('H1'),fin('H1')-.4,10,0,850),('piano',at('H2'),at('H2','llamala',d=-.3),4,2,None),('funk',at('FIN'),END-.35,30,0,None)]
# ambientes
for k in KS:
    a,b=S[k]['a'],fin(k)
    if k in('A3','A4','A5','A7','A8','TIT','C1','C2','C4','C5','C6','C7','C8','G2','G3','G4','G5','H2','FIN'): amb('olas',a,b if k!='H2' else at('H2','y',2,-.15),-21)
    if k in('D1','D3','D4','D5','E5','F1','F2','F3','F4','F5','F6','F7'): amb('bajoagua',a,b,-22)
    if k in('A2','B3'): amb('grillos',a,b,-31)
    if k in('E3','D2','G1'): amb('olas',a,b,-24)
amb('grillos',at('B7','enfrió',d=-.2),fin('B7'),-25); amb('chicharras',at('B7'),at('B7','quema'),-33); amb('fuego',at('B4','caliente',d=-.2),fin('B4'),-26); amb('viento',at('E1','primo',d=-.4),fin('E1'),-26); amb('burbujas',at('E1'),at('E1','primo',d=-.5),-26); amb('calle',at('G1','perdés',d=-.6),fin('G1'),-24)
# ---- A
ad('crujido',.0,-9,fi=.05); ad('huesos',at('A1','tortuga',d=-.25),-12); ad('arena_1',at('A1','enterrado',d=-.55),-9); ad('boom',at('A1','enterrado'),-9,pk=True)
ad('tiza',at('A2','medio',d=-.1),-15,dur=.6); 
for i in range(7): ad('golpe',at('A2','pateando',d=-.15+i*.23),-10-(i%3)*2,r=1.1+.13*(i%3),pan=(-1)**i*.35)
for i in range(4): ad('ojota',at('A3','enterró',d=-.1+i*.42),-17,r=.8)
ad('tela',at('A3','vuelta',d=-.1),-13); ad('viento',at('A3','dejó',d=-.3),-15,dur=1.9,fo=.7,fi=.3); ad('hoja_1',at('A3','nota',d=.1),-14); 
for i in range(9): ad('arena_%d'%(i%4+1),at('A4',d=.1+i*.21),-19,r=1.5,pan=(i%5-2)*.2)
ad('sube',at('A4','mil',d=-.12),-17,dur=.55); ad('corcho_1',at('A4','una',1,-.1),-8,pk=True); ad('campana',at('A4','una',2,0),-15,pk=True); ad('profundo',at('A4','una',1,.02),-14,dur=2.0,fo=.8)
ad('madera',at('A5','cangrejo'),-10,pk=True); ad('chasquido',at('A5','cangrejo',d=.18),-9); ad('elef',at('A5','garza'),-22,r=2.2,dur=.4); ad('whoosh',at('A5','garza'),-13,pk=True); ad('burb_1',at('A5','pez',d=-.2),-10); 
for i in range(5): ad('tick',at('A5','contador',d=-.25+i*.09),-15,r=1.3)
ad('rugido',at('A5','tiburón',d=-.25),-9,dur=1.1,fo=.4); ad('mordida',at('A5','tiburón',d=.45),-8,pk=True)
ad('arpa',at('A6','enamorar',d=-.1),-14); ad('brillo',at('A6','farol'),-14); ad('splashs',at('A6','desaparecer',d=-.4),-11); ad('succion',at('A6','desaparecer',d=.1),-13)
for i in range(3): ad('ojota',at('A7',d=.5+i*.8),-17,r=.75)
ad('arena_2',at('A7','lo',d=-.05),-8); ad('arena_3',at('A7','mismo'),-7); ad('nievep_2',at('A7','hijos',d=-.2),-7); ad('sweep',at('A7','hijos',d=.1),-11)
ad('whoosh',at('A8',d=.05),-14); ad('succion',at('A8','mate',d=.05),-8,r=1.25); ad('succion',at('A8','preguntes',d=.9),-10,r=1.4); ad('pop',at('A8','abajo',d=-.3),-9,pk=True)
ad('boom',at('TIT',d=.12),-7,pk=True); ad('sweep',at('TIT'),-13); ad('brillo',at('TIT',d=.75),-13); ad('pop',at('TIT',d=.8),-11)
# ---- B
ad('crujido',at('B1','romper',d=-.05),-7); ad('hielo',at('B1','huevo',d=.1),-11); ad('pop',at('B1','fácil'),-9,pk=True); ad('trote_1',at('B1','abajo',d=-.2),-16); ad('rodar',at('B1','subte',d=-.1),-13,dur=1.7,fo=.5,lp=900); ad('metal',at('B1','subte',d=.25),-19,r=1.4)
ad('golpe',at('B2','cara'),-6,pk=True); ad('boing',at('B2','hermano',d=.1),-12); ad('pizz',at('B2','carlos',d=-.05),-10)
for i in range(6): ad('arena_%d'%(i%4+1),at('B3','mueve',1,-.1+i*.36),-14,pan=(-1)**i*.3)
ad('arena_4',at('B3','cae',d=-.1),-9)
for i,w in enumerate(('tres','cuatro','cinco')): ad('reloj',at('B3',w,d=-.05),-10,dur=.5,r=1+.08*i)
ad('punch',at('B3','ojo'),-7,pk=True); ad('boing',at('B3','ojo',d=.12),-13,r=1.2)
ad('cortina',at('B4',d=.0),-15); ad('crit',at('B4','vieja',d=.05),-15,dur=.4); ad('punch',at('B4','vieja'),-12,pk=True,r=1.3); ad('punch',at('B4','viejo',1),-12,pk=True,r=1.2); ad('arena_1',at('B4','arena',1),-10); ad('hielo',at('B4','fresca',d=-.05),-10); ad('cierre',at('B4','macho',2),-15,dur=.3); ad('sarten',at('B4','caliente',d=-.1),-11,dur=1.4,fo=.5); ad('campana',at('B4','horno',d=.15),-9,pk=True)
ad('sarten',at('B5',d=.1),-19,dur=2.0,fo=.6); ad('vivas',at('B5','felicitaciones',d=-.1),-13,dur=2.4,fo=.8); ad('cup',at('B5','hembra',d=0),-11); ad('pop',at('B5','hembra',d=-.05),-9,pk=True); ad('lapiz',at('B5','borrá',d=-.05),-11,dur=.7); ad('brillo',at('B5','pelotuda'),-13)
for i in range(8): ad('popb_%d'%(i%3+1),at('B6','cien',d=-.1+i*.1),-14,r=.9+.05*i,pan=(i%5-2)*.25)
for i in range(10): ad('pop',at('B6','noventa',d=-.15+i*.075),-14,r=1+.05*i,pan=(i%5-2)*.25)
ad('succion',at('B6','macho',d=-.2),-13); ad('respiro',at('B6','agotado',d=-.25),-6); ad('gota_1',at('B6','agotado',d=.35),-11)
ad('madera',at('B7','arriba'),-9,pk=True); ad('sarten',at('B7','quema',d=-.1),-12,dur=.9,fo=.3); ad('cuchillo',at('B7','servirte',d=-.1),-13); ad('papas',at('B7','papas',d=-.05),-9); ad('chasquido',at('B7','quietas'),-12); ad('reloj',at('B7','esperando',d=-.05),-9,dur=2.0,fo=.4); ad('sweep',at('B7','enfrió',d=-.2),-14); 
ad('shaker',at('B7','ahora',1,-.25),-13,dur=.8); ad('explof',at('B7','ahora',2,.05),-9); ad('arena_3',at('B7','ahora',2,.0),-7)
# ---- C
ad('patitas',at('C1'),-10,dur=3.6,fo=.8); ad('patitas',at('C1',d=.2),-14,r=1.25,dur=4,fo=1); ad('verter',at('C1','hirviera',d=-.3),-16,dur=1); ad('pop',at('C1','mar'),-10,pk=True); ad('reloj',at('C1','dos',d=-.05),-12,dur=1.0)
ad('patitas',at('C2'),-19,dur=5,fo=1); ad('brillo',at('C2','claro',2,-.1),-13); ad('arpa',at('C2','mar',d=.0),-17); ad('madera',at('C2','gil'),-11,pk=True); ad('yunque',at('C2','parador',d=-.05),-15,pk=True); ad('vivas',at('C2','parador',d=.05),-17,dur=1.6,fo=.6)
ad('llave',at('C3','luces'),-9,pk=True); ad('brillo',at('C3','luces',d=.05),-13); ad('arpa',at('C3','divino',d=-.1),-15); ad('beso',at('C3','enamoraste',d=.2),-9)
ad('beso',at('C3','enamoraste',d=.75),-13,r=1.2); ad('limpia',at('C3','farol',2,.1),-15)
for i in range(5): ad('ojota',at('C4','caminás',d=i*.36),-18,r=1.2)
ad('splashs',at('C4','pileta',d=-.05),-7); ad('calle',at('C4','abajo',d=-.5),-10,dur=1.4,fi=.2,fo=.4); ad('disparo',at('C4','camioneta',d=.0),-22); ad('moneda',at('C4','moneda',d=-.1),-7); ad('moneda',at('C4','cincuenta',2,.15),-9,r=1.1)
ad('patitas',at('C5'),-17,dur=3,fo=.8); ad('chasquido',at('C5','cangrejo',1),-8); ad('chasquido',at('C5','cangrejo',1,.16),-9,r=1.1); ad('madera',at('C5','cangrejo',1,-.03),-11,pk=True); ad('papas',at('C5','alfajor',d=-.05),-10,dur=.8); ad('kick',at('C5','fiat',d=-.1),-6,pk=True); ad('calle',at('C5','fiat',d=.0),-13,dur=1.3,fo=.5); ad('metal',at('C5','tenazas'),-11,pk=True)
ad('chasquido',at('C6','agarra'),-7); ad('arena_2',at('C6','arrastra',d=-.05),-8); ad('arena_4',at('C6','arrastra',d=.5),-10); ad('tick',at('C6','tenés',d=-.1),-13); ad('grillos',at('C6','plan',1,.3),-18,dur=1.0,fo=.3); ad('pop',at('C6','suelta'),-8,pk=True); ad('patitas',at('C6','justo',d=-.1),-12,dur=1.2,fo=.3); ad('chasquido',at('C6','gordito',d=.1),-8); ad('mordida',at('C6','gordito',d=.4),-10); ad('viento',at('C6','nunca',d=-.1),-19,dur=1.8,fo=.6,fi=.3)
ad('whoosh',at('C7','garza',1),-11,pk=True); ad('corcho_2',at('C7','garza',2,.05),-11); ad('corcho_3',at('C7','garza',2,.35),-12); ad('oso',at('C7','mapache',d=.0),-14,dur=.8,r=1.7,fo=.3); ad('cuchillo',at('C7','enteraron',d=0),-14); ad('campana',at('C7','tenedor',d=-.05),-12,pk=True); ad('cubiertos' if False else 'vidrior',at('C7','libre',d=.0),-20); ad('patitas',at('C7','corré',1),-9,r=1.2,dur=2.4,fo=.5); ad('sweep',at('C7','corré',2),-10)
ad('lapiz',at('C8','ochocientas',d=0),-11,dur=1.2,fo=.2); ad('lapiz',at('C8','contador',d=0),-13,dur=.8,fo=.2); ad('succion',at('C8','ojo',d=.35),-10,r=1.3)
# ---- D
ad('splash',at('D1','agua',d=-.05),-4); ad('vivas',at('D1','vamos',d=-.05),-13,dur=1.4,fo=.5); ad('brillo',at('D1','pasó',d=-.1),-14); ad('profundo',at('D1','no',d=-.05),-7,dur=3.4,fo=1.2); ad('burb_2',at('D1','peor',2),-13)
for i in range(5): ad('pizz',at('D1','peor',2,.1+i*.22),-19,r=.6+.04*i)
ad('splashs',at('D2','bióloga'),-12); 
for i in range(4): ad('pop',at('D2','mil',d=i*.13),-14,r=1+.08*i)
ad('tela',at('D2','ató',d=-.05),-12); ad('limpia',at('D2','hilito',d=-.05),-17); ad('mordida',at('D2','comían',d=.0),-9); ad('burb_1',at('D2','peces',d=.05),-11)
for i,w in enumerate(('casi','apenas')): ad('mordida',at('D3',w,d=.1),-10,r=1.05+.1*i)
for i in range(8): ad('tick',at('D3','tres',d=-.35+i*.1),-14,r=1.2)
ad('conteo',at('D3','ochenta',d=-.1),-15,dur=1.0,fo=.2); ad('mordida',at('D3','cien',d=.1),-8); ad('campana',at('D3','cien',d=.35),-14)
ad('burb_2',at('D4','pez',d=-.1),-10); ad('grillos',at('D4','nada',d=.12),-19,dur=.8,fo=.3); ad('slide',at('D4','esquivás',d=-.1),-15); ad('chiflido',at('D4','haciéndote',d=-.05),-15,dur=1.4,fo=.4); ad('ring',at('D4','llaman',d=-.35),-15); ad('corcho_1',at('D4','banco',d=.25),-11)
ad('whoosh',at('D5'),-12,pk=True); ad('whoosh',at('D5','seguidas'),-13,pk=True); ad('papas',at('D5','galletita',d=-.05),-10,dur=.6); ad('calle',at('D5','colectivo',d=-.6),-9,dur=1.6,fi=.2,fo=.5); ad('burb_3',at('D5','carlos',2,-.1),-10); ad('brillo',at('D5','fresco',d=0),-13); ad('mordida',at('D5','lechuga',d=.05),-13,r=1.2)
# ---- E
ad('glitch',at('E1','rompe',d=-.1),-8); ad('vapor',at('E1','pierden',d=-.2),-14,dur=1.8,fo=.8); ad('papas',at('E1','galletita',d=-.05),-12,dur=.5); ad('boom',at('E1','pizza',d=-.15),-10,pk=True); ad('corcho_2',at('E1','ni',d=.0),-11); ad('corcho_3',at('E1','ni',d=.2),-12); ad('marimba',at('E1','perdidos',d=.0),-15,dur=1.2,fo=.4); ad('fuego',at('E1','bolsón',d=-.5),-16,dur=2,fo=.6)
ad('foto_1',at('E2','rastreador'),-12); ad('ojota',at('E2','pegaban',d=0),-9); ad('slide',at('E2','caía',d=-.15),-11); ad('lata',at('E2','caía',d=.2),-9); ad('campana',at('E2','manicura',d=0),-10,pk=True); ad('spray',at('E2','base',d=0),-12); ad('lapiz',at('E2','acrílico',d=0),-13,dur=.6); ad('succion',at('E2','pegamento',d=0),-13); ad('splashs',at('E2','agua',d=.0),-7); ad('brillo',at('E2','uñas',2,0),-12)
ad('splashs',at('E3','yuyo',1),-13); ad('pasto',at('E3','yuyo',2,-.1),-13); ad('vasoc',at('E3','comida',d=0),-20); ad('sombrilla' if False else 'tela',at('E3','monoambiente',d=-.3),-10); ad('globo',at('E3','monoambiente',d=-.05),-14); ad('limpia',at('E3','expensas',d=0),-15)
ad('cierre',at('E4',d=-.02),-9); ad('kick',at('E4','pausa',d=-.05),-9,pk=True); ad('sweep',at('E4','viste',d=-.9),-14); ad('campana',at('E4','viste',d=-.5),-13); ad('succion',at('E4','viste',d=.45),-8,r=1.3)
ad('globo',at('E5','bolsa',d=-.1),-12); ad('tela',at('E5','bolsa',d=.1),-13,r=1.4); ad('arpa',at('E5','medusa',d=-.1),-16); ad('trago',at('E5','comés',d=.0),-7); ad('calle',at('E5','hay',d=-.3),-16,dur=3.2,fi=.4,fo=.8); ad('burb_1',at('E5','río',d=0),-13); ad('pop',at('E5','estudiaron',d=-.35),-10,pk=True); ad('tela',at('E5','plástico',d=-.1),-11,r=1.5); ad('trueno',at('E5','bolsita',d=-.3),-13,dur=1.6,fo=.7); ad('punch',at('E5','sorete'),-7,pk=True)
ad('cuchillo',at('E6',d=.15),-13); ad('grillos',at('E6','nadie',d=.6),-20,dur=.7,fo=.3)
for i in range(8): ad('barro_%d'%(i%3+1),at('E6','cuarenta',d=-.95+i*.09),-15,r=1.3)
ad('metal',at('E6','cuarenta',d=-.05),-12,pk=True); ad('cuchillo',at('E6','carnicero',d=.1),-9); ad('madera',at('E6','carnicero',d=.3),-7,pk=True)
# ---- F
ad('burb_3',at('F1','volviste'),-12); ad('pasto',at('F1','pasto',d=-.1),-9); ad('mordida',at('F1','algas',d=0),-12,r=1.2); ad('madera',at('F1','caparazón',d=0),-13); ad('succion',at('F1','grasa',d=-.1),-10,r=.8); ad('barro_2',at('F1','grasa',d=.25),-10); ad('barro_1',at('F1','rollos',d=0),-9); ad('boing',at('F1','rollos',d=.15),-14,r=.8)
ad('brillo',at('F2','listo',d=0),-13)
for i in range(3): ad('crujido',at('F2','no',d=.1+i*.385),-11,dur=.3,fo=.1); ad('corcho_%d'%(i%3+1),at('F2','no',d=.28+i*.385),-10)
ad('globo',at('F2','cabeza',d=0),-13); ad('globo',at('F2','patas',d=0),-13,r=.9); ad('trueno',at('F2','paraguas',d=-.5),-13,dur=2.4,fo=.9); amb('verter',at('F2','paraguas',d=-.6),fin('F2'),-20,hp=900); ad('llave',at('F2','abre',d=-.1),-10)
ad('profundo',at('F3','atrás',d=-.2),-8,dur=3,fo=1); ad('rugido',at('F3','tigre',d=-.1),-8,dur=1.3,fo=.5); ad('pop',at('F3','plan',d=0),-10); ad('whoosh',at('F3','lomo',d=-.1),-10,pk=True); ad('madera',at('F3','plato',d=0),-10)
for i in(1,2): ad('mordida',at('F3','muerde',i,.07),-4,pk=True); ad('metal',at('F3','muerde',i,.1),-14); ad('whoosh',at('F3','girás',i,.12),-7,pk=True)
ad('sarten',at('F3','milanesa',d=-.4),-9,dur=1.8,fo=.4)
for i in range(4): ad('whoosh',at('F3','milanesa',d=-.3+i*.42),-15,pk=True,r=1.2)
ad('oso',at('F3','cansa',d=0),-14,dur=.9,fo=.4,r=.9); ad('slide',at('F3','va',d=-.1),-15)
for i in range(5): ad('gota_%d'%(i%2+1),at('F4','llorás',d=i*.5),-12,pan=(-1)**i*.3)
ad('trago',at('F4','tragás',d=0),-9); ad('shaker',at('F4','sal',d=-.1),-10,dur=1.3,fo=.3); ad('respiro',at('F4','lloraría',d=.3),-10)
ad('respiro',at('F5','dormir',d=.4),-9,r=.8); ad('reloj',at('F5','aguantando',d=0),-11,dur=3.6,fo=.6); ad('burb_1',at('F5','respiración',d=0),-13); 
for i in range(6): ad('ojota',at('F5','vos',d=.0+i*.31),-12)
ad('llave',at('F5','tres',d=0),-11); ad('verter',at('F5','mear',d=-.05),-11,dur=.9,fo=.3)
ad('tela',at('F6','redes',d=0),-10); ad('laser',at('F6','hélices',d=0),-24); ad('rodar',at('F6','hélices',d=-.2),-9,dur=.8,fo=.2,r=1.6); ad('rugido',at('F6','tiburones',d=-.05),-11,dur=.8,fo=.3); ad('sweep',at('F6','pasan',d=-.2),-12); ad('reloj',at('F6','veinticinco',d=-.1),-10,dur=1.6,fo=.4,r=1.5)
for i,w in enumerate(('doce','cinco','dos')): ad('campana',at('F6',w,d=-.02),-11,pk=True,r=1-.1*i); ad('kick',at('F6',w,d=-.02),-8,pk=True)
ad('profundo',at('F6','dos',d=.0),-13,dur=1.8,fo=.8); ad('campana',at('F7','una',d=-.02),-9,pk=True,r=.67); ad('kick',at('F7','una',d=-.02),-6,pk=True); ad('burb_2',at('F7','una',d=.2),-9); ad('burb_3',at('F7','una',d=.6),-12); ad('respiro',at('F7','perdón',d=-.3),-13); ad('gota_1',at('F7','carlos',d=.1),-11)
ad('explo',at('F7','sos',2,-.05),-13); ad('vivas',at('F7','llegaste',d=.45),-9,dur=2.0,fo=.9); ad('aplauso',at('F7','llegaste',d=.5),-14,dur=1.4,fo=.7); ad('cup',at('F7','llegaste',d=.45),-11)
# ---- G
ad('burb_3',at('G1',d=.2),-14); ad('tela',at('G1','hay',d=-.3),-11); ad('slide',at('G1','kilómetros',d=0),-14); ad('popb_1',at('G1','islita',d=0),-9,pk=True); ad('hoja_2',at('G1','mapa',d=0),-10); ad('laser',at('G1','magnético',d=-.2),-22); ad('brillo',at('G1','magnético',d=0),-15); ad('viento',at('G1','viento',d=-.1),-12,dur=2,fi=.3,fo=.7); ad('cierre',at('G1','estacionamiento',d=0),-18); ad('corcho_1',at('G1','shopping',d=.1),-11); ad('corcho_2',at('G1','shopping',d=.3),-12)
ad('splashs',at('G2','noche',d=-.2),-10); ad('whoosh',at('G2','volabas'),-9,pk=True); ad('boom',at('G2','heladera',d=-.05),-6,pk=True); ad('metal',at('G2','heladera',d=.05),-16,r=.7); ad('ojota',at('G2','aletas',d=0),-9)
for i in range(4): ad('arena_%d'%(i+1),at('G2','arrastrándote',d=-.4+i*.55),-9); ad('respiro',at('G2','arrastrándote',d=-.2+i*1.1),-15) if i<2 else 0
for i in range(5): ad('arena_%d'%(i%4+1),at('G3','cavás',d=i*.42),-9,pan=(-1)**i*.2)
for i in range(16): ad('popb_%d'%(i%3+1),at('G3','ponés',d=-.2+i*.16),-13,r=.9+.04*(i%6),pan=(i%5-2)*.15)
ad('nievep_1',at('G3','tapás',d=0),-9)
for i in range(6): ad('arena_%d'%(i%4+1),at('G3','tirás',d=-.2+i*.4),-6,r=1.2,pan=(-1)**i*.4); ad('sweep',at('G3','tirás',d=-.2+i*.8),-18) if i<3 else 0
ad('gota_1',at('G4','abandonó',d=.35),-13); ad('viento',at('G4','escondió',d=.2),-20,dur=1.8,fi=.4,fo=.9)
ad('lapiz',at('G5','nota',d=.05),-9,dur=1.7,fo=.3); ad('barro_1',at('G5','escribir',d=-.5),-10); ad('tela',at('G5','vuelta',d=-.1),-12)
for i in range(4): ad('ojota',at('G5','vas',d=i*.4),-16,r=.8)
# ---- H
ad('fuego',at('H1','calorcito',d=-.3),-20,dur=1.4,fo=.5); ad('sube',at('H1',d=.5),-19,dur=1.2)
for i in range(6): ad('golpe',at('H1','patea',d=-.3+i*.333),-9-(i%2)*2,r=1.15,pan=(-1)**i*.2)
ad('boing',at('H1','carlos',d=.1),-11); ad('pizz',at('H1','carlos',d=-.05),-11)
ad('ring',at('H2','llamala',d=-.15),-9); ad('ring',at('H2','forro',d=.55),-9,dur=1.1,fo=.3); ad('ring',at('H2','tenés',d=.2),-27)
ad('sweep',at('FIN'),-13); ad('pop',at('FIN',d=.25),-9,pk=True); ad('succion',at('FIN',d=2.6),-8,r=1.25)
