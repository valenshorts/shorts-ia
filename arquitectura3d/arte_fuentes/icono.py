import re,sys,math,json
src=open('/home/claude/arqtest/blend7.py').read()
import bpy,bmesh,numpy as np
from mathutils import Vector,Matrix
R=int(sys.argv[1]);SP=int(sys.argv[2]);OUT=sys.argv[3]
exec(src[src.index('class N:'):src.index('MATS=[]')])
bpy.ops.wm.read_factory_settings(use_empty=True);sn=bpy.context.scene;col=sn.collection
def mat(nm,c=None,ro=.6,brick=False,teja=False,em=0,coat=0):
    m=bpy.data.materials.new(nm);n=N(m);p=n.n('ShaderNodeBsdfPrincipled');pi=p.inputs;pi['Roughness'].default_value=ro;pi['Coat Weight'].default_value=coat
    if brick:
        uv=n.n('ShaderNodeUVMap',uv_map='BX').outputs[0];x=n.n('ShaderNodeTexBrick');x.offset=.5;q=x.inputs;q['Scale'].default_value=1;q['Brick Width'].default_value=.62;q['Row Height'].default_value=.235;q['Mortar Size'].default_value=.022;q['Mortar Smooth'].default_value=.2;q['Bias'].default_value=0
        for v,s in(((.66,.17,.07),'Color1'),((.46,.10,.045),'Color2'),((.80,.68,.55),'Mortar')): q[s].default_value=(*v,1)
        n.l(uv,q['Vector']);n.l(x.outputs[0],pi['Base Color']);n.l(n.bump(n.math('SUBTRACT',1.0,x.outputs[1]),.9,.04),pi['Normal'])
    else: pi['Base Color'].default_value=(*c,1)
    if em: pi['Emission Color'].default_value=(*c,1);pi['Emission Strength'].default_value=em
    n.l(p.outputs[0],n.o.inputs[0]);return m
def uvb(me):
    uv=me.uv_layers.new(name='BX')
    for f in me.polygons:
        x,y,z=map(abs,f.normal)
        for l in f.loop_indices:
            c=me.vertices[me.loops[l].vertex_index].co;uv.data[l].uv=(c.y,c.z) if x>=y and x>=z else (c.x,c.z) if y>=z else (c.x,c.y)
def add(V,Q,m,bev=.03,nm='o'):
    me=bpy.data.meshes.new(nm);me.from_pydata(V,[],Q);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=3,profile=.5,affect='EDGES')
    bm.to_mesh(me);bm.free();uvb(me);me.materials.append(m);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(40));o=bpy.data.objects.new(nm,me);col.objects.link(o);return o
def box(x0,x1,y0,y1,z0,z1,m,b=.03,nm='o'):
    V=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];return add(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,b,nm)
L=mat('lad',brick=True,ro=.9);T=mat('techo',(.018,.03,.062),.55);W=mat('bco',(.93,.89,.82),.5);V_=mat('vid',(1,.50,.12),.3,em=1.5);P=mat('pta',(.018,.03,.062),.4);G=mat('piso',(.90,.83,.72),.9);Me=mat('met',(1,.75,.3),.3)
# casa a dos aguas de frente: ancho 6, alto muro 3.4, cumbrera 6.4, fondo 5
a,h,c,d=3.0,3.3,6.1,4.6
add([(-a,-d/2,0),(a,-d/2,0),(a,-d/2,h),(0,-d/2,c),(-a,-d/2,h),(-a,d/2,0),(a,d/2,0),(a,d/2,h),(0,d/2,c),(-a,d/2,h)],[(0,1,2,3,4),(9,8,7,6,5),(0,5,6,1),(1,6,7,2),(4,9,5,0),(2,7,8,3),(3,8,9,4)],L,.03,'muro')
t=.42;vx,vz=a,c-h;ln=math.hypot(vx,vz);nx,nz=vz/ln,vx/ln;ov=.75
for s in(-1,1):
    ex=a+ov*vx/ln;ez=h-ov*vz/ln;y0,y1=-d/2-.45,d/2+.3
    V=[];top=(0,c+t/nz)
    for y in(y0,y1): V+=[(s*ex,y,ez),(0,y,c),(0,y,top[1]),(s*(ex+nx*t),y,ez+nz*t)]
    add(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],T,.05,'techo')
f=-d/2
box(-.62,.62,f-.08,f+.1,0,2.35,W,.04,'marco');box(-.48,.48,f-.13,f+.1,0,2.2,P,.04,'puerta')
bpy.ops.mesh.primitive_uv_sphere_add(radius=.08,location=(.32,f-.2,1.08));bpy.context.object.data.materials.append(Me)
for x in(-1.85,1.85):
    box(x-.68,x+.68,f-.1,f+.1,1.0,2.36,W,.04,'mv');box(x-.54,x+.54,f-.12,f+.1,1.14,2.22,V_,.01,'v');box(x-.05,x+.05,f-.16,f+.1,1.1,2.26,W,.02,'c1');box(x-.6,x+.6,f-.15,f+.1,1.63,1.73,W,.012,'c2')
bpy.ops.mesh.primitive_cylinder_add(radius=.66,depth=.2,location=(0,f-.02,4.15),rotation=(math.pi/2,0,0),vertices=64);bpy.context.object.data.materials.append(W)
bpy.ops.mesh.primitive_cylinder_add(radius=.52,depth=.24,location=(0,f-.02,4.15),rotation=(math.pi/2,0,0),vertices=64);bpy.context.object.data.materials.append(V_)
box(-.05,.05,f-.18,f,3.64,4.66,W,.02);box(-.51,.51,f-.17,f,4.1,4.2,W,.012)
box(1.45,2.15,.2,.95,4,6.6,L,.04,'chim');box(1.36,2.24,.11,1.04,6.55,6.78,W,.04,'chimt')
piso=box(-40,40,-40,40,-.3,0,G,0,'piso');box(-3.7,3.7,f-.95,d/2+.4,0,.12,W,.04,'vereda')
def luz(p,e,s,c):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=s;l.color=c;o=bpy.data.objects.new('a',l);o.location=p;o.rotation_euler=(Vector((0,0,2.5))-Vector(p)).to_track_quat('-Z','Y').to_euler();col.objects.link(o)
luz((10,-13,9),2900,2.2,(1,.86,.68));luz((-10,-10,6),500,8,(.75,.85,1));luz((0,9,10),1200,5,(1,.7,.45))
w=bpy.data.worlds.new('w');sn.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.95,.80,.64,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);col.objects.link(co);sn.camera=co;cd.lens=77;cd.shift_x=-.012;cd.shift_y=.0;co.location=(3.2,-24,5.4);co.rotation_euler=(Vector((0,0,2.95))-co.location).to_track_quat('-Z','Y').to_euler()
sn.render.engine='CYCLES';cy=sn.cycles;cy.device='CPU';cy.samples=SP;cy.use_denoising=True;sn.render.resolution_x=sn.render.resolution_y=R;sn.view_settings.view_transform='AgX';sn.view_settings.look='AgX - Medium High Contrast';sn.view_settings.exposure=-.15
sn.render.image_settings.file_format='JPEG';sn.render.image_settings.quality=96;sn.render.filepath=OUT+'.jpg';bpy.ops.render.render(write_still=True)
# líneas
sn.view_settings.look='None';sn.view_settings.view_transform='Raw';sn.view_settings.exposure=0;cy.use_denoising=False;cy.samples=1;cy.pixel_filter_type='BOX';cy.filter_width=.01;w.node_tree.nodes['Background'].inputs[1].default_value=0;piso.hide_render=True
sn.render.image_settings.file_format='PNG';sn.render.image_settings.color_depth='16'
for nm in('n','d'):
    m=bpy.data.materials.new('ov'+nm);q=N(m);e=q.n('ShaderNodeEmission')
    if nm=='n':
        g=q.n('ShaderNodeNewGeometry');v=q.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD');q.l(g.outputs['True Normal'],v.inputs[0]);v.inputs[1].default_value=(.5,)*3;v.inputs[2].default_value=(.5,)*3;q.l(v.outputs[0],e.inputs[0])
    else:
        c=q.n('ShaderNodeCameraData');oi=q.n('ShaderNodeObjectInfo');cc=q.n('ShaderNodeCombineColor');q.l(q.math('DIVIDE',c.outputs['View Distance'],80.0),cc.inputs[0]);q.l(oi.outputs['Random'],cc.inputs[1]);q.l(cc.outputs[0],e.inputs[0])
    q.l(e.outputs[0],q.o.inputs[0]);bpy.context.view_layer.material_override=m;sn.render.filepath=OUT+'_'+nm+'.png';bpy.ops.render.render(write_still=True)
