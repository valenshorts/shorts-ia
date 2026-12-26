TIT=("El ventanal","mirando al oeste")
KEY={0:['enero','sol'],1:['ventanal','casa','oeste'],2:['hermosa','era'],3:['costado','fondo'],4:['calor'],5:['alero','frena','abajo'],6:['cortina','vista','entró'],7:['girá','norte'],8:['alto','sí'],9:['bajo','sillón'],10:['chica','parasoles','árbol'],11:['vista','playa'],12:['casa','mira']}
CH=[(1,'El problema'),(7,'La corrección'),(12,'')]
CTA=("¿Para dónde mira el tuyo?",["Al oeste, me cocino","Al norte, un lujo","Ni idea, voy a mirar"],"Mandáselo al que está por construir")
MUS=dict(bpm=98,tr=2,ER={3,4,5,6},fin=11,br=None,intro=0,seed=5)
def SFX(put,W,S,EN):
    put('bird',0,-17,-.4,2.2,False);put('golpe',W(0,5)+.1,-3);put('slide',W(0,10),-13,.2)
    put('slow',W(1,9),-10,.2);put('stone',S(1)+.2,-13,0,.8,False)
    for k in range(4):put('tic',W(1,10)+k*.13,-11,-.3+k*.2)
    put('err',W(1,11)+.35,-11);put('breeze',S(2),-12,.2,1.9,False);put('aci',W(2,3)+.1,-12);put('golpe',W(2,4)+.05,1);put('err',W(2,4)+.3,-11)
    put('slow',W(3,7)+.1,-9,.4);put('siz',W(3,9),-13,.3,2.2,False);put('golpe2',W(3,14),-13,-.4)
    put('cri',S(4)-.1,-16,.4,2.2,False);put('siz',W(4,3),-14,-.3,1.2,False);put('snore',W(4,5)+.1,-15,.4,1.0,False)
    put('golpe',W(5,1)+.22,0,.2);put('err',W(5,5),-11);put('slow',W(5,10)+.2,-11,.4)
    put('slide',W(6,0)+.45,-7,0);put('err',W(6,1),-11);put('siz',W(6,5),-14,.2,1.5,False);put('err',W(6,7)+.2,-10)
    put('slow',W(7,1)+.2,-6,-.4);put('stone',W(7,1)+.1,-10,0,1.1,False);put('golpe',W(7,0)+1.5,3);put('aci',W(7,8),-10)
    for k in range(3):put('tic',W(7,7)+k*.13,-11)
    put('bird',S(8),-16,-.4,2.6,False);put('aci',W(8,12),-10,.2);put('breeze',W(8,8),-13,-.2,1.6,False)
    put('slow',W(9,3)+.1,-12,.3);put('bark',W(9,6),-14,.3);put('aci',W(9,9),-11)
    put('tic',W(10,4),-9,.2)
    for k in range(7):put('tic',W(10,7)+.25+k*.07,-12,-.4+k*.13)
    put('golpe2',W(10,8)+.4,-12);put('leaf',W(10,11),-8,.4);put('golpe',W(10,12)+.05,-3,.4);put('aci',W(10,12)+.25,-11)
    put('splash',S(11),-15,.2);put('bird',S(11),-15,-.4,1.5,False);put('slow',W(11,5)+.15,-9,-.2);put('boing',W(11,7),-12);put('bark',W(11,7)+.35,-10,-.4)
    put('bird',S(12),-17,.3,2.5,False);put('tic',EN(12)-.8,-8)
TF=1.42
FPS=30
