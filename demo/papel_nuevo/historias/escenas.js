// Las historias de Instagram, escena por escena. Se arman con: python3 historias.py armar <id>
// La API de Instagram NO deja poner stickers (encuesta, preguntas, link): todo se contesta escribiendo, mandando o con una captura.
// Nada de dibujar cosas que parezcan un sticker tocable. Zona libre: y de 270 a 1600, x de 70 a 1010.
// d: segundos · b: {nombre: [bicho, ancho max, alto max]} · musica: tema de musica/sel.json · fx: [[efecto, segundo, dB]] · f(t,h): dibuja
const C={am:'#ffc93c',vio:'#7a6cf0',roj:'#ff6b4a',ver:'#8fd08a',cel:'#5cc0ee',ros:'#ff8fa8',nar:'#ffb65c',tur:'#4cc3c0'};
const contesta=(h,t,s,q,c)=>{h.txt(s,540,1475,56,{q,c:c||h.INK,max:900});h.flecha(540,1520,q+.3)};
module.exports={
duelo_cuca_panda:{d:10,musica:'c4446b2c',b:{cuca:['cuca',560,430],panda:['panda',430,500]},fx:[['pop',.05,-14],['whoosh',.6,-18],['golpe',.95,-12],['whoosh',1.5,-18],['golpe',1.85,-12],['ding',3.2,-16]],
 f(t,h){h.fondo();h.txt('¿quién es más',540,345,92,{q:0});h.txt('hijo de p*ta?',540,445,112,{q:.15,c:'#e23b3b'});
  const a=h.sube(t-.6),b=h.sube(t-1.5);h.mitad(C.vio,520,930,-1,a);h.mitad(C.roj,950,1370,1,b);
  h.bicho('cuca',t,300-900*(1-a),730,1,{});h.lin(['CUCA','vive una semana','sin cabeza'],800,650,a,{c:'#fff'});
  h.bicho('panda',t,790+900*(1-b),1150,.82,{});h.lin(['PANDA','c*ga unas 40 veces','por día'],310,1085,b,{c:'#fff'});
  contesta(h,t,'contestame CUCA o PANDA',3.2)}},
toro_pregunta:{d:7,musica:'813bf2df',b:{toro:['toro',820,640]},fx:[['pop',.05,-14],['vapor',.7,-16],['tictac',2.2,-18],['tictac',3.4,-18],['tictac',4.6,-18]],
 f(t,h){h.fondo(C.roj);h.txt('verdadero o falso',540,330,62,{q:0,c:'#8a7f78'});h.txt('el toro odia',540,440,118,{q:.15});h.txt('el rojo',540,565,140,{q:.35,c:'#e23b3b'});
  h.trapo(t,850,900);h.bicho('toro',t,500,1090,1);h.txt('pensalo, papafrita',540,1480,66,{q:2.1});h.txt('la respuesta está en la próxima',540,1560,44,{q:2.7,c:'#6d625c'})}},
toro_respuesta:{d:9,musica:'813bf2df',b:{toro:['torocal',820,640]},fx:[['buzzer',.1,-12],['whoosh',1,-17],['golpe',4.2,-14]],
 f(t,h){h.fondo(C.tur,1078,362);h.sello('FALSO',540,400,0,'#e23b3b');h.txt('no lo saca el color:',540,570,66,{q:.9});h.txt('lo saca que le muevas el trapo',540,650,60,{q:1.2,max:920});
  h.trapo(t*1.8,850,950,'#2f9e8f');h.bicho('toro',t,500+14*Math.sin(t*22)*(t>1?1:0),1140,.95);
  h.txt('como a vos cuando te tocan',540,1490,60,{q:4.2,max:900});h.txt('el celular, forro',540,1565,60,{q:4.4})}},
dato_mosca:{d:9,musica:'59e9467f',b:{mosca:['mosca',820,660]},fx:[['mosca',.1,-20],['pop',.2,-14],['pop',1.1,-14],['vomito',2.2,-16],['ding',4.6,-16]],
 f(t,h){h.fondo(C.am);h.txt('la mosca que se paró',540,340,78,{q:0});h.txt('en tu sánguche',540,430,78,{q:.15});h.txt('primero te lo',405,545,78,{q:1.1});h.tapado('v o m i t a',800,520,300,86,2.2);
  h.bicho('mosca',t,540,1010,1);h.txt('el resto está en el reel de la mosca',540,1470,50,{q:4.6,max:900});h.txt('entrá al perfil, pelandrún',540,1550,58,{q:5,c:'#e23b3b'})}},
bicho_2026:{d:13,musica:'d87e71f4',b:{perezoso:['perezoso',250,250],panda:['panda',250,250],cuca:['cuca',290,220],mosca:['moscasola',290,220],toro:['toro',280,240],chinche:['chinche',270,220]},fx:[['fanfarria',.05,-20],...[0,1,2,3,4,5].map(i=>['pop',.8+i*.45,-14]),['foto_1',5,-24]],
 f(t,h){h.fondo();h.txt('¿qué bicho fuiste',540,330,86,{q:0});h.txt('en 2026?',540,435,118,{q:.2,c:'#e23b3b'});
  const L=[['perezoso',C.ver,'hiciste todo','mañana'],['panda',C.ros,'morfaste, dormiste','y a otra cosa'],['cuca',C.vio,'te pasó de todo','y acá seguís'],['mosca',C.am,'jodiste en todos','los asados'],['toro',C.roj,'te calentaste','por cualquier cosa'],['chinche',C.cel,'viviste en','cama ajena']];
  L.forEach(([b,c,a,z],i)=>{const x=i%2?775:305,y=630+(i/2|0)*300,q=.8+i*.45,k=h.pop(t-q);h.disco(x,y,104,c,k);h.bicho(b,t,x,y-4,k*.84);h.num(i+1,x-165,y-80,k);h.txt(a,x,y+134,37,{q:q+.1,max:430});h.txt(z,x,y+172,37,{q:q+.1,max:430})});
  h.txt('sacá captura, marcá el tuyo y subila',540,1505,48,{q:4.8,max:920});h.txt('etiquetá a @elporquedetodo.ok',540,1570,44,{q:5.2,max:900,c:'#e23b3b'})}},
perro_cohetes:{d:10,musica:'5fd8de3d',b:{perro:['perro',720,620]},fx:[['explof',.4,-20],['explof',1.7,-22],['llanto',2,-24],['pop',2.6,-14],['pop',3.4,-14],['pop',4.2,-14]],
 f(t,h){h.noche(t);h.txt('esta noche tu perro',540,340,84,{q:0,c:'#fff'});h.txt('se c*ga de miedo',540,440,100,{q:.2,c:'#ffd22e'});
  h.disco(540,860,330,'#3f3a86',h.pop(t-.3));h.bicho('perro',t,540+5*Math.sin(t*38),870,1);
  h.pan(1235,1445,h.sube(t-2.4));h.txt('pieza cerrada, ventana baja',540,1300,50,{q:2.6});h.txt('paseo antes de los cohetes',540,1362,50,{q:3.4});h.txt('chapita con tu teléfono',540,1424,50,{q:4.2});
  h.txt('y vos no tirés cohetes,',540,1512,54,{q:5.6,c:'#fff'});h.txt('cabeza de termo',540,1578,62,{q:5.8,c:'#ffd22e'})}},
resaca_fulmar:{d:9,musica:'74cb17ac',b:{fulmar:['fulmar',640,700]},fx:[['pop',.05,-14],['vomito',2.1,-14],['splat',2.5,-16]],
 f(t,h){h.fondo(C.cel,930,405);h.txt('1 de enero',540,335,74,{q:0,c:'#8a7f78'});h.txt('vos después de la sidra',540,445,86,{q:.2,max:920});
  h.bicho('fulmar',t,540,905,1);h.chorro(t-2.1,540,812);
  h.txt('el pichón de fulmar le vomita',540,1410,52,{q:3.2,max:920});h.txt('aceite podrido al que se le acerca',540,1470,52,{q:3.4,max:920});h.txt('mandásela al que terminó así',540,1565,62,{q:5,c:'#e23b3b',max:920})}},
bicho_mes:{d:15,musica:'170fd4e9',b:{mosca:['moscasola',190,150],perezoso:['perezoso',150,160],cuca:['cuca',190,150],toro:['toro',180,150],vaca:['vaca',180,150],panda:['panda',160,160],chinche:['chinche',180,150],hiena:['hiena',180,150],bonobo:['bonobo',150,165],jirafa:['jirafa',150,160],zorro:['zorro',195,150],calamar:['calamar',150,160]},
 fx:[['pop',.05,-14],...[...Array(12)].map((_,i)=>['tick',.7+i*.25,-22]),['ding',5,-16]],
 f(t,h){h.fondo();h.txt('qué bicho sos',540,332,96,{q:0});h.txt('según el mes en que naciste',540,398,54,{q:.2,c:'#8a7f78'});
  const L=[['mosca','enero','cargosa',C.am],['perezoso','febrero','vago',C.ver],['cuca','marzo','inmortal',C.vio],['toro','abril','calentón',C.roj],['vaca','mayo','eructás',C.ver],['panda','junio','morfón',C.ros],['chinche','julio','colado',C.cel],['hiena','agosto','reís de los nervios',C.nar],['bonobo','septiembre','mimoso',C.ros],['jirafa','octubre','chusma',C.am],['zorro','noviembre','chorro',C.tur],['calamar','diciembre','3 corazones, 0 citas',C.cel]];
  L.forEach(([b,m,a,c],i)=>{const cx=i%2?560:80,y=510+(i/2|0)*165,q=.7+i*.25,k=h.pop(t-q);h.disco(cx+80,y,72,c,k);h.bicho(b,t,cx+80,y,k*.86);h.txt(m,cx+172,y-6,46,{q,al:'left',max:275});h.txt(a,cx+172,y+40,36,{q:q+.08,al:'left',c:'#e23b3b',max:275})});
  h.txt('mandásela al que le toca el peor',540,1505,54,{q:5,max:900});h.txt('ciencia no es, pero pega',540,1570,42,{q:5.5,c:'#8a7f78'})}},
vacaciones:{d:11,musica:'2d865ba9',b:{mosquito:['mosquito',330,280],mosca:['moscasola',350,260],hormiga:['hormiga',370,220],cuca:['cuca',360,260]},fx:[['pop',.05,-14],['mosquito',.8,-22],['pop',.8,-14],['pop',1.4,-14],['pop',2,-14],['pop',2.6,-14],['ding',3.6,-16]],
 f(t,h){h.fondo();h.txt('¿qué bicho te c*gó',540,335,86,{q:0});h.txt('las vacaciones?',540,435,104,{q:.2,c:'#e23b3b'});
  [['mosquito','el mosquito',C.am],['mosca','la mosca',C.ver],['hormiga','la hormiga',C.nar],['cuca','la cucaracha',C.vio]].forEach(([b,s,c],i)=>{const x=i%2?775:305,y=690+(i/2|0)*395,q=.8+i*.6,k=h.pop(t-q);h.disco(x,y,160,c,k);h.bicho(b,t,x,y,k);h.num(i+1,x-190,y-140,k);h.txt(s,x,y+212,50,{q:q+.1,max:420})});
  h.txt('5 · tu cuñado',540,1390,64,{q:3.2,c:'#e23b3b'});contesta(h,t,'contestame con el número',3.8)}},
vaca_pregunta:{d:7,musica:'170fd4e9',b:{vaca:['vaca',780,650]},fx:[['pop',.05,-14],['vacaa',.6,-16],['tictac',2.2,-18],['tictac',3.4,-18],['tictac',4.6,-18]],
 f(t,h){h.fondo(C.ver);h.txt('verdadero o falso',540,330,62,{q:0,c:'#8a7f78'});h.txt('la vaca calienta',540,440,104,{q:.15,max:920});h.txt('el planeta a pedos',540,555,104,{q:.35,c:'#e23b3b',max:920});
  h.bicho('vaca',t,540,1040,1);h.txt('pensalo, zapallo',540,1480,66,{q:2.1});h.txt('la respuesta está en la próxima',540,1560,44,{q:2.7,c:'#6d625c'})}},
vaca_respuesta:{d:9,musica:'170fd4e9',b:{vaca:['vaca',780,650]},fx:[['buzzer',.1,-12],['eructo',1.6,-12],['eructo2',5,-14]],
 f(t,h){h.fondo(C.am,1078,362);h.sello('FALSO',540,400,0,'#e23b3b');h.txt('casi todo ese gas sale por adelante:',540,560,56,{q:.9,max:920});h.txt('la vaca eructa',540,650,84,{q:1.4});
  h.bicho('vaca',t,500,1115,.95);h.nube(t-1.6,800,960);h.nube(t-5,800,960);h.txt('no por el orto como pensabas',540,1500,58,{q:4,max:900});h.txt('eso sos vos, papafrita',540,1572,58,{q:4.4,c:'#e23b3b'})}},
perezoso_manda:{d:9,musica:'d8b110b4',b:{per:['perezoso',600,780]},fx:[['pop',.05,-14],['ronca',.8,-20],['ding',4,-16]],
 f(t,h){h.fondo(C.ver);h.txt('el perezoso baja del árbol',540,340,78,{q:0,max:920});h.txt('una vez por semana: a c*gar',540,430,78,{q:.3,max:920});
  h.rama(t,540,610);h.bicho('per',t,540,960+8*Math.sin(t*1.4),1);h.txt('mandásela al que hoy',540,1470,70,{q:3.2,max:900});h.txt('no se levantó ni para eso',540,1555,70,{q:3.5,c:'#e23b3b',max:900})}},
dato_cuca:{d:9,musica:'57cab530',b:{cuca:['cucasin',900,560]},fx:[['cuchillo',.2,-14],['pop',.9,-14],['pop',2.4,-14],['ding',4.6,-16]],
 f(t,h){h.fondo(C.vio);h.txt('a la cucaracha le cortás',540,340,76,{q:0,max:920});h.txt('la cabeza y no se muere',540,430,76,{q:.2,max:920});h.txt('después se muere de',390,545,62,{q:1.2,max:560});h.tapado('',830,522,260,80,2.2);
  h.bicho('cuca',t,540,1010,1);h.txt('el resto está en el reel de la cucaracha',540,1470,50,{q:4.6,max:900});h.txt('entrá al perfil, gil de goma',540,1550,58,{q:5,c:'#e23b3b'})}},
};
