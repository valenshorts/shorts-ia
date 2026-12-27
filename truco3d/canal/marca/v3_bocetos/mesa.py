import sys; sys.path.insert(0,'/home/user/shorts-ia/truco3d/canal/marca/v2')
from piezas import *
modo,sal,w,h,mu=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6])
nueva(w,h,mu,"1A2230",.05)
def madera():
    m=mat("4A2A17",.38,coat=.25); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes["Principled BSDF"]
    tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.45,7,1); L(tc.outputs["Object"],mp.inputs[0])
    n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1.3; n.inputs["Detail"].default_value=12; n.inputs["Distortion"].default_value=.6; L(mp.outputs[0],n.inputs["Vector"])
    r=N("ShaderNodeValToRGB"); e=r.color_ramp.elements; e[0].position=.33; e[0].color=lin("1E0F08"); e[1].position=.7; e[1].color=lin("7A4726"); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"])
    bu=N("ShaderNodeBump"); bu.inputs["Strength"].default_value=.25; bu.inputs["Distance"].default_value=.02; L(n.outputs[0],bu.inputs["Height"]); L(bu.outputs[0],b.inputs["Normal"]); return m
malla([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)],[(0,1,2,3)],madera(),suave=False)
def c(n,x,y,z,a,alto=2.4,inc=0,dorso=False): return carta(n,None,(x,y,z),(-90+inc,0,a) if not dorso else (90,0,a),alto=alto,curva=-.02)
if modo=="perfil":
    c("1e",.40,.0,.03,-15,2.5); c("4c",-.80,.02,.075,10,2.5,dorso=True)
    luz((-2.2,3.2,3.6),(0,0,0),420,.7,"FFD9A0"); luz((3,-3,2.5),(0,0,0),25,3,"7FA0FF")
    camara((0,-1.2,9),(0,-.02,0),96,8.9,2.0)
else:
    c("1e",-3.3,.12,.02,-14,1.75); c("1b",3.3,.12,.02,12,1.75); c("7e",4.95,.05,.02,-16,1.75); c("dorso",-5.0,.15,.02,20,1.75,dorso=True)
    for i in range(14): c("4c",7.6,1.0,.02+.02*i,20+i%3,2.1,dorso=True)
    c("3o",-8.2,-.2,.02,12,2.1)
    luz((-3.5,3.5,3.4),(-3.6,0,0),520,.8,"FFD9A0"); luz((4.4,3.5,3.4),(4,0,0),520,.8,"FFD9A0"); luz((0,-5,4),(0,0,0),40,5,"7FA0FF")
    camara((0,-6.2,8.6),(0,.12,0),34,10.5,.8)
for o in bpy.data.objects:
    if o.type=="LIGHT": o.visible_glossy=False
sacar(sal)
