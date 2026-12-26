TIT=("La escalera","que te comió el living")
KEY={0:['primero','escalera','medio','living'],1:['sillón','escalón'],2:['tele','sobró','baño'],3:['pasó','final'],4:['piso','dieciséis'],5:['cuatro','planta'],6:['medio','tres'],7:['recta','larga','placares'],8:['l','esquina','nadie'],9:['tramos','vuelven','corta'],10:['sobra','primero','casa','alrededor'],11:['living'],12:['primero','casa']}
CH=[(1,'El problema'),(6,'Tres salidas'),(10,'La regla'),(12,'')]
CTA=("¿Qué ves primero?",["La escalera, obvio","El baño abierto","El sillón y la tele"],"Mandáselo al que está por construir")
MUS=dict(bpm=100,tr=-2,ER={1,2,3},fin=10,br=None,intro=0,seed=12)
def SFX(put,W,S,EN):
    put('bird',0,-18,-.4,1.6,False);put('step',W(0,2)-.2,-12,.2,1.6,False);put('crate',W(0,1),-10,-.2);put('golpe',W(0,13)-.12,-2);put('boing',W(0,13)+.1,-12);put('err',W(0,16),-11)
    put('err',W(1,6),-11)
    put('shut',W(2,2),-12,.3);put('slide',W(2,8),-13,.3);put('shower',W(2,11)-.1,-13,.3,.9,False);put('err',W(2,11)+.2,-11)
    put('slow',W(3,7)-.12,-8);put('golpe',W(3,7)+.11,3);put('bark',W(3,7)+.35,-10,.4)
    a=W(4,1);dt=(W(4,7)+.35-a)/16
    for k in range(16):put('plank',a+k*dt+.12,-13+k*.25,-.4+k*.05,.16)
    put('aci',W(4,8),-12);put('slide',W(5,1),-10);put('tic',W(5,5),-8);put('leaf',W(5,13)-.3,-11,-.2);put('pop',W(5,13)-.2,-10,-.2);put('err',W(5,13)+.2,-10)
    put('slow',W(6,3)+.2,-7);put('breeze',W(6,5),-11,.2,1.5,False);put('aci',W(6,8),-12)
    for n in (7,8,9):
        for k in range(16):put('plank',S(n)+.2+k*.055,-15,-.3+k*.04,.12)
    for k in range(5):put('shut',W(7,7)+.2+k*.12,-14,-.4+k*.15,.25)
    put('aci',W(7,8)+.2,-11);put('aci',W(8,2),-11,-.3);put('aci',W(9,7),-11,-.3);put('tic',W(9,14),-9)
    put('err',W(10,2),-10);put('slow',W(10,7)-.1,-10);put('golpe',W(10,8)+.12,3);put('stone',W(10,11)-.1,-9,0,1.0,False)
    for k in range(5):put('pop',W(10,13)+.1+k*.11,-13,-.4+k*.2)
    put('aci',W(10,14)+.3,-11);put('cheer',S(11),-14,.2,1.6,False);put('bark',W(11,5),-11,.2)
    put('crate',W(12,6),-9);put('bark',W(12,10)+.2,-12);put('tic',EN(12)-.8,-8)
TF=2.2
PORT=(3.833,'La escalera que te comió el living','Y las tres formas de correrla del medio')
FPS=30
