TIT=("El pasillo","que no usa nadie")
KEY={0:['treinta','medio'],1:['medio','lado'],2:['escalera','rota'],3:['cuadrados','gato'],4:['ventana','vecino','mira'],5:['corré','costado'],6:['pasillos','tres'],7:['galería','larga','norte','invierno'],8:['lote','casa','ladrillos'],9:['todos','medianera','municipio','antes'],10:['gratis','no'],11:['pasillo','nadie']}
CH=[(1,'El problema'),(5,'La corrección'),(9,'Ojo con esto'),(11,'')]
CTA=("¿Tenés uno de esos?",["Sí, y guardo la bici","Lo usa solo el gato","Lo voy a correr"],"Mandáselo al que está por construir")
MUS=dict(bpm=104,tr=0,ER={1,2,3,4,9},fin=8,br=10,intro=0,seed=8)
def SFX(put,W,S,EN):
    put('bird',0,-18,-.4,2.2,False);put('tic',W(0,4),-10,-.2);put('tic',W(0,6),-10,.3);put('slow',W(0,9)-.05,-9);put('golpe',W(0,9)+.24,2);put('err',W(0,14)+.3,-11)
    for k in range(2):put('tic',W(1,3)+k*.15,-9,.4*(-1)**k)
    put('plank',W(2,5),-8,.4);put('can',W(2,9),-9,-.4);put('bark',W(2,10)+.1,-9,-.3)
    put('slide',S(3),-11,0);put('err',W(3,5),-10);put('step',W(3,9),-14,.2,1.2,False);put('aci',W(3,12),-13)
    put('err',W(4,2),-11);put('boing',W(4,10),-11,.2);put('who',W(4,14),-14,.3)
    put('stone',W(5,1)-.05,-6,0,1.2,False);put('slow',W(5,1)+.4,-8,.3);put('golpe',W(5,6)+.15,1,-.4);put('aci',W(5,6)+.4,-11)
    put('slide',W(6,2),-11,.2);put('tic',W(6,8),-8);put('aci',W(6,9),-11)
    put('plank',W(7,1)+.1,-8,.2);put('ham',W(7,3),-11,.3);put('golpe2',W(7,5),-12);put('clink',W(7,6)+.15,-12,.3);put('breeze',W(7,9),-11,-.2,2.2,False);put('aci',W(7,11),-11)
    put('shut',W(8,0),-10,-.2);put('shut',W(8,2),-10,.2);put('brick',W(8,5),-7)
    put('err',W(9,2),-12);put('slide',W(9,12)-.1,-12);put('golpe',W(9,14)+.13,2)
    for k in range(4):put('slide',S(10)+.42*k,-14,.3*(-1)**k,.35,False)
    put('aci',W(10,8),-10);put('stone',W(10,9),-9,.2,1.3,False);put('err',W(10,11),-9)
    put('bird',S(11),-16,.3,2.2,False);put('tic',EN(11)-.8,-8)
CY=235
FPS=30
