import bpy,bmesh,json,lzma,base64,sys,os,math,random,time
import numpy as np
from mathutils import Matrix,Vector
A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
data,out,frames=A[0],A[1],A[2];RX,RY,SPP=int(A[3]),int(A[4]),int(A[5])
D=json.loads(lzma.open(data).read());SC,F,META=D['sc'],D['F'],D['meta']
if ':' in frames: a,b,*c=map(int,frames.split(':'));FR=list(range(a,b,c[0] if c else 1))
elif '/' in frames:
    k_,n_=map(int,frames.split('/'));FR=[q for q in range(k_,len(F),n_) if not any(a<=q/30<b for a,b,*_ in META['RW'])]
else: FR=[int(x) for x in frames.split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True);sn=bpy.context.scene;col=sn.collection
CV=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
lin=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in ((h>>16&255)/255,(h>>8&255)/255,(h&255)/255))
arr=lambda s,t:np.frombuffer(base64.b64decode(s),dtype=t)
random.seed(4);rng=np.random.default_rng(4)
# ---------- materiales
TIERRA={0x8a5a38,0x6b4327,0x74482b};MAD={0xb8732f,0x8a552d,0x9c6230,0x6b4020,0x6f421f,0x6b4a2e};CEM={0xb7b3aa,0xaaa294,0x9a9184,0xbdb6a6,0xcfc6b6,0xe4ded0}
class N:
    def __init__(s,m): m.use_nodes=True;s.m=m;s.t=m.node_tree;s.t.nodes.clear();s.o=s.n('ShaderNodeOutputMaterial')
    def n(s,k,**kw):
        x=s.t.nodes.new(k)
        for a,v in kw.items():
            if a.startswith('i_'): x.inputs[a[2:].replace('_',' ')].default_value=v
            else: setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=None):
        x=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: s.l(v,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b,bt='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=bt);q=[i for i in x.inputs if i.type=='RGBA'];fi=x.inputs[0]
        for v,i in ((f,fi),(a,q[0]),(b,q[1])):
            if isinstance(v,(int,float)): i.default_value=v
            elif isinstance(v,tuple): i.default_value=(*v[:3],1)
            else: s.l(v,i)
        return [o for o in x.outputs if o.type=='RGBA'][0]
    def bump(s,h,st,d=.02,nrm=None):
        x=s.n('ShaderNodeBump');x.inputs['Strength'].default_value=st;x.inputs['Distance'].default_value=d;s.l(h,x.inputs['Height'])
        if nrm: s.l(nrm,x.inputs['Normal'])
        return x.outputs[0]
MATS=[];TIME=[];VN=[]
def mk(i,d):
    k,c=d['k'],d['c']
    if not k:
        k='img' if d['img'] else 'basic' if d['b'] else 'tierra' if c in TIERRA else 'maderaL' if c in MAD else 'cemento' if c in CEM else 'pintado'
    if d['b'] and c==0xf4c42c: k='rayo'
    if d['b'] and c==0x4aa8ff and i<700: k='chorro'
    m=bpy.data.materials.new(f'{k}_{i}');n=N(m);rgb=n.n('ShaderNodeRGB');rgb.outputs[0].default_value=(*lin(c),1);C=rgb.outputs[0];val=n.n('ShaderNodeValue');val.outputs[0].default_value=d['o'];AL=val.outputs[0]
    uv=n.n('ShaderNodeUVMap',uv_map='BX').outputs[0]
    p=n.n('ShaderNodeBsdfPrincipled');pi=p.inputs
    def noise(sc,det=3,v=None,r=.55):
        x=n.n('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sc;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=r
        if v is None: v=n.n('ShaderNodeTexCoord').outputs['Object']
        n.l(v,x.inputs['Vector']);return x.outputs[0]
    def mp(sx,sy,sz=1):
        x=n.n('ShaderNodeMapping');x.inputs['Scale'].default_value=(sx,sy,sz);n.l(uv,x.inputs['Vector']);return x.outputs[0]
    def bricks(w,h,mort,off,c1,c2,cm):
        x=n.n('ShaderNodeTexBrick');x.offset=off;q=x.inputs;q['Scale'].default_value=1;q['Brick Width'].default_value=w;q['Row Height'].default_value=h;q['Mortar Size'].default_value=mort;q['Mortar Smooth'].default_value=.15;q['Bias'].default_value=0
        for v,s in ((c1,'Color1'),(c2,'Color2'),(cm,'Mortar')):
            if isinstance(v,tuple): q[s].default_value=(*v,1)
            else: n.l(v,q[s])
        n.l(uv,q['Vector']);return x
    out_=p.outputs[0];base=C;ro=.6
    if k=='plaster':
        C=n.mix(1.0,C,(.86,.83,.79),'MULTIPLY')
        base=n.mix(n.math('MULTIPLY',noise(1.1,4),.22),C,n.mix(1.0,C,(.62,.56,.5),'MULTIPLY'));n.l(n.bump(noise(38,4),.22,.01),pi['Normal']);ro=.92
    elif k=='techo':
        base=n.mix(n.math('MULTIPLY',noise(60,2),.5),C,n.mix(1.0,C,(.45,.44,.42),'MULTIPLY'));n.l(n.bump(noise(70,3),.6,.02),pi['Normal']);ro=.95
    elif k=='cemento':
        base=n.mix(n.math('MULTIPLY',noise(3,5),.4),C,n.mix(1.0,C,(.55,.54,.52),'MULTIPLY'));n.l(n.bump(noise(30,4),.25,.01),pi['Normal']);ro=.85
    elif k in('baldosa','azulejo'):
        s=.6 if k=='baldosa' else .2;c2=n.mix(1.0,C,(.88,.87,.85),'MULTIPLY');bc=C if k=='azulejo' else n.mix(1.0,C,(.60,.54,.46),'MULTIPLY');b2=c2 if k=='azulejo' else n.mix(1.0,C,(.49,.44,.37),'MULTIPLY')
        x=bricks(s,s,.009 if s>.3 else .005,0,bc,b2,(.22,.20,.17) if s>.3 else (.8,.85,.87));base=n.mix(n.math('MULTIPLY',noise(4,4),.18),x.outputs[0],(.45,.42,.38));n.l(n.bump(n.math('SUBTRACT',1.0,x.outputs[1]),.5,.006),pi['Normal']);ro=.55 if s>.3 else .16
    elif k=='ladrillo':
        x=bricks(.27,.085,.009,.5,(.42,.115,.055),(.29,.07,.035),(.55,.49,.42));base=n.mix(n.math('MULTIPLY',noise(9,4),.4),x.outputs[0],n.mix(1.0,x.outputs[0],(.5,.45,.42),'MULTIPLY'));n.l(n.bump(n.math('ADD',n.math('SUBTRACT',1.0,x.outputs[1]),n.math('MULTIPLY',noise(60,3),.3)),.8,.014),pi['Normal']);ro=.9
    elif k in('madera','maderaL'):
        g=noise(1,5,mp(1.6,26) if k=='madera' else mp(2.4,34));
        if k=='madera':
            x=bricks(1.5,.17,.003,.37,(.50,.27,.115),(.36,.175,.07),(.09,.045,.02));bb=x.outputs[0];ro=.34;h=n.math('ADD',n.math('SUBTRACT',1.0,x.outputs[1]),n.math('MULTIPLY',g,.2))
        else: bb=C;ro=.5;h=g
        base=n.mix(n.math('MULTIPLY',g,.75),bb,n.mix(1.0,bb,(.42,.33,.26),'MULTIPLY'));n.l(n.bump(h,.25,.005),pi['Normal'])
    elif k=='tierra':
        base=n.mix(noise(2.2,6),n.mix(1.0,C,(.6,.55,.5),'MULTIPLY'),n.mix(1.0,C,(1.25,1.2,1.1),'MULTIPLY'));n.l(n.bump(n.math('ADD',noise(9,6),noise(45,3)),.8,.05),pi['Normal']);ro=.98
    elif k=='teja':
        gm=n.n('ShaderNodeNewGeometry');sp=n.n('ShaderNodeSeparateXYZ');n.l(gm.outputs['Position'],sp.inputs[0]);sn_=n.n('ShaderNodeSeparateXYZ');n.l(gm.outputs['True Normal'],sn_.inputs[0]);ax=n.math('GREATER_THAN',n.math('ABSOLUTE',sn_.outputs[0]),n.math('ABSOLUTE',sn_.outputs[1]))
        al=n.math('ADD',n.math('MULTIPLY',ax,sp.outputs[1]),n.math('MULTIPLY',n.math('SUBTRACT',1.0,ax),sp.outputs[0]));w=n.math('ABSOLUTE',n.math('SINE',n.math('MULTIPLY',al,13.0)));rw=n.math('FRACT',n.math('MULTIPLY',sp.outputs[2],6.2));h=n.math('ADD',n.math('MULTIPLY',w,.8),n.math('MULTIPLY',n.math('SUBTRACT',1.0,rw),.7))
        base=n.mix(n.math('MULTIPLY',noise(5,5),.6),n.mix(rw,n.mix(1.0,C,(.62,.55,.5),'MULTIPLY'),C),n.mix(1.0,C,(.55,.5,.48),'MULTIPLY'));n.l(n.bump(h,1.0,.07),pi['Normal']);ro=.82
    elif k=='asfalto': n.l(n.bump(noise(80,3),.4,.01),pi['Normal']);ro=.9
    elif k in('vidrio','vidrio2'):
        if k=='vidrio':
            tr=n.n('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.86,.94,.95,1);gl=n.n('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;fr=n.n('ShaderNodeFresnel');fr.inputs[0].default_value=1.5;mx=n.n('ShaderNodeMixShader');n.l(n.math('MULTIPLY',fr.outputs[0],1.25),mx.inputs[0]);n.l(tr.outputs[0],mx.inputs[1]);n.l(gl.outputs[0],mx.inputs[2]);out_=mx.outputs[0]
        else: ro=.06;pi['Coat Weight'].default_value=.5;pi['Emission Color'].default_value=(1,.62,.28,1);VN.append(pi['Emission Strength'])
    elif k=='auto': ro=.28;pi['Coat Weight'].default_value=1;pi['Coat Roughness'].default_value=.03
    elif k in('metal','metalN'): pi['Metallic'].default_value=1 if k=='metal' else 0;ro=.25 if k=='metal' else .38
    elif k=='goma': ro=.8
    elif k=='skin': pi['Subsurface Weight'].default_value=.18;pi['Subsurface Radius'].default_value=(.06,.025,.015);pi['Subsurface Scale'].default_value=.5;ro=.5
    elif k=='hair': ro=.55;n.l(n.bump(noise(1,3,mp(8,8)),.2,.01),pi['Normal'])
    elif k=='eye': ro=.12
    elif k in('cloth','wool'): ro=.85;pi['Sheen Weight'].default_value=.35;n.l(n.bump(noise(90 if k=='cloth' else 45,2),.25,.01),pi['Normal'])
    elif k=='shoe': ro=.5
    elif k=='flor': ro=.6
    elif k=='hojas':
        gm=n.n('ShaderNodeNewGeometry');rd=gm.outputs['Random Per Island'];base=n.mix(rd,n.mix(1.0,C,(.62,.75,.5),'MULTIPLY'),n.mix(1.0,C,(1.55,1.4,.95),'MULTIPLY'));ro=.55;tl=n.n('ShaderNodeBsdfTranslucent');n.l(n.mix(1.0,base,(1.3,1.35,.5),'MULTIPLY'),tl.inputs[0]);mx=n.n('ShaderNodeMixShader');mx.inputs[0].default_value=.28;n.l(p.outputs[0],mx.inputs[1]);n.l(tl.outputs[0],mx.inputs[2]);out_=mx.outputs[0]
    elif k=='pasto':
        base=n.mix(noise(.22,4),n.mix(1.0,C,(.36,.39,.42),'MULTIPLY'),n.mix(1.0,C,(.55,.55,.55),'MULTIPLY'));ro=.95
    elif k=='agua':
        x=n.n('ShaderNodeTexNoise',noise_dimensions='4D');x.inputs['Scale'].default_value=1.6;x.inputs['Detail'].default_value=3;n.l(n.n('ShaderNodeNewGeometry').outputs['Position'],x.inputs['Vector']);TIME.append(x.inputs['W']);n.l(n.bump(x.outputs[0],.35,.08),pi['Normal']);base=(.09,.13,.12);ro=.05;pi['Alpha'].default_value=.86
    elif k=='humo':
        lw=n.n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;f=n.math('POWER',n.math('SUBTRACT',1.0,lw.outputs['Facing']),1.7);n.l(n.math('MULTIPLY',n.math('MULTIPLY',f,AL),n.math('ADD',.45,noise(4,4))),pi['Alpha']);ro=1
    elif k=='drop': ro=.05;pi['Coat Weight'].default_value=1
    elif k in('foco','pantalla','foquito'): pi['Emission Color'].default_value=(1,.78,.45,1);pi['Emission Strength'].default_value={'foco':.5,'pantalla':.35,'foquito':9}[k]
    if k in('mancha','img'):
        im=bpy.data.images.new(f'im{i}',4,4);fp=f'/tmp/im_{os.getpid()}_{i}.png';open(fp,'wb').write(base64.b64decode(d['img'].split(',')[1]));im=bpy.data.images.load(fp);tx=n.n('ShaderNodeTexImage');tx.image=im;n.l(n.n('ShaderNodeUVMap',uv_map='UV0').outputs[0],tx.inputs[0]);base=tx.outputs[0];n.l(n.math('MULTIPLY',tx.outputs[1],AL),pi['Alpha']);ro=.95
        if k=='img': pi['Emission Strength'].default_value=.0;pi['Emission Color'].default_value=(1,1,1,1)
    if k in('basic','luz'):
        e=n.n('ShaderNodeEmission');n.l(C,e.inputs[0]);e.inputs[1].default_value=(5.5 if c==0xf5c530 else 2.2 if c==0xf0a531 else 1.0) if k=='basic' else .95;tr=n.n('ShaderNodeBsdfTransparent');mx=n.n('ShaderNodeMixShader');n.l(AL,mx.inputs[0]);n.l(tr.outputs[0],mx.inputs[1]);n.l(e.outputs[0],mx.inputs[2]);out_=mx.outputs[0]
    if k in('rayo','chorro'):
        lw=n.n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;f=n.math('POWER',n.math('SUBTRACT',1.0,lw.outputs['Facing']),1.5 if k=='rayo' else .5);e=n.n('ShaderNodeEmission');e.inputs[0].default_value=(1,.60,.15,1) if k=='rayo' else (.55,.80,.95,1);e.inputs[1].default_value=1.25 if k=='rayo' else .9;tr=n.n('ShaderNodeBsdfTransparent');mx=n.n('ShaderNodeMixShader');n.l(n.math('MULTIPLY',n.math('MULTIPLY',f,AL),.62 if k=='rayo' else .7),mx.inputs[0]);n.l(tr.outputs[0],mx.inputs[1]);n.l(e.outputs[0],mx.inputs[2]);out_=mx.outputs[0]
    if isinstance(base,tuple): pi['Base Color'].default_value=(*base,1)
    else: n.l(base,pi['Base Color'])
    pi['Roughness'].default_value=ro;n.l(out_,n.o.inputs[0]);m['k']=k;MATS.append((m,rgb,val,k))
for i,d in enumerate(SC['M']): mk(i,d)
# ---------- mallas
def boxuv(me):
    uv=me.uv_layers.new(name='BX');co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);U=np.empty((len(me.loops),2),'f')
    for f in me.polygons:
        x,y,z=map(abs,f.normal);r=range(f.loop_start,f.loop_start+f.loop_total)
        for l in r:
            c=co[me.loops[l].vertex_index];U[l]=(c[2],c[1]) if x>=y and x>=z else (c[0],c[2]) if y>=z else (c[0],c[1])
    uv.data.foreach_set('uv',U.ravel())
def leaves(r,seed):
    rg=np.random.default_rng(seed);n=int(880*r*r+130);v=rg.normal(size=(n,3));v/=np.linalg.norm(v,axis=1)[:,None];R=r*rg.uniform(.74,1.06,n);V_=[];Q=[]
    for i in range(n):
        nn=v[i]+rg.normal(size=3)*.55;nn/=np.linalg.norm(nn);t=np.cross(nn,rg.normal(size=3));t/=np.linalg.norm(t);b=np.cross(nn,t);s=rg.uniform(.085,.15)*(r**.35);c=v[i]*R[i];k=len(V_);V_+= [c-t*s,c-b*s*.48+nn*s*.12,c+t*s,c+b*s*.48+nn*s*.12];Q.append((k,k+1,k+2,k+3))
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r*.84);k=len(V_)
    for q in bm.verts:q.index
    bm.verts.ensure_lookup_table();V_+=[np.array(q.co) for q in bm.verts];Q+=[tuple(k+q.index for q in f.verts) for f in bm.faces];bm.free();me=bpy.data.meshes.new('hojas');me.from_pydata([tuple(x) for x in V_],[],Q);return me
MESH={}
def mesh(gi,mi):
    key=(gi,tuple(mi))
    if key in MESH: return MESH[key]
    g=SC['G'][gi];ks=[MATS[m][3] for m in mi];pr=g['p']
    nv=len(g['v'])*3//4//12
    def tubo(r1,r2,h,ax=1,seg=48,tapas=True):
        V_=[];n_=seg
        for y,r in((h/2,r1),(-h/2,r2)):
            for q in range(n_):
                a=6.283185*q/n_;p_=[r*math.cos(a),y,r*math.sin(a)]
                if ax==0: p_=[p_[1],p_[0],p_[2]]
                if ax==2: p_=[p_[0],p_[2],p_[1]]
                V_.append(p_)
        Q=[(q,(q+1)%n_,n_+(q+1)%n_,n_+q) for q in range(n_)]+([tuple(range(n_)),tuple(range(2*n_-1,n_-1,-1))] if tapas else []);me=bpy.data.meshes.new('t');me.from_pydata(V_,[],Q);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        if tapas and min(h,r1,r2)>.03: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if any(len(f.verts)>4 for f in e.link_faces)],offset=min(.012,h*.2),segments=2,profile=.5,affect='EDGES')
        bm.to_mesh(me);bm.free();return me
    if ks[0]=='hojas': me=leaves(pr['radius'],gi)
    elif ks[0] in('rayo','chorro') and g['t']=='BoxGeometry':
        dm=[pr['width'],pr['height'],pr['depth']];ax=dm.index(max(dm));r=min(dm)*(.95 if ks[0]=='rayo' else .6);me=tubo(r,r,dm[ax],ax,24,False)
    elif g['t']=='CylinderGeometry' and 30<nv<130:
        v=arr(g['v'],'<f4').reshape(-1,3);y=v[:,1];r1,r2=[float(np.hypot(v[abs(y-e)<1e-4][:,0],v[abs(y-e)<1e-4][:,2]).max()) for e in(y.max(),y.min())];me=tubo(r1,r2,float(y.max()-y.min()));mi=mi[:1] if len(set(mi))==1 else mi
    else:
        v=arr(g['v'],'<f4').reshape(-1,3);ix=arr(g['i'],'<u4').reshape(-1,3) if g['i'] else np.arange(len(v)).reshape(-1,3);me=bpy.data.meshes.new('m');me.from_pydata(v.tolist(),[],ix.tolist())
        if g['uv'] and ks[0] in('mancha','img'):
            u=arr(g['uv'],'<f4').reshape(-1,2);l0=me.uv_layers.new(name='UV0');l0.data.foreach_set('uv',u[ix.ravel()].ravel())
        if 'Plane' not in g['t'] and 'Ring' not in g['t']:
            bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
            if g['t']=='BoxGeometry':
                bmesh.ops.dissolve_limit(bm,angle_limit=.02,verts=bm.verts,edges=bm.edges);md=min(pr['width'],pr['height'],pr['depth']);soft=ks[0]=='pintado' and .08<md<.6 and max(pr['width'],pr['height'],pr['depth'])<4;w=min(.012 if ks[0] in('plaster','techo','madera') else .03 if not soft else .055,md*(.42 if soft else .2))
                if md>.015 and ks[0] not in('basic','luz','tierra','rayo','chorro'): bmesh.ops.bevel(bm,geom=bm.edges[:],offset=w,segments=4 if soft else 2,profile=.5,affect='EDGES')
            bm.to_mesh(me);bm.free()
    me.update();boxuv(me)
    for m in mi: me.materials.append(MATS[m][0])
    if len(mi)>1:
        for f in me.polygons:
            n=f.normal;a=max(range(3),key=lambda q:abs(n[q]));f.material_index=a*2+(0 if n[a]>0 else 1)
    if ks[0]!='hojas' and ks[0]!='teja': me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(38))
    MESH[key]=me;return me
OB=[]
for i,o in enumerate(SC['O']):
    ob=bpy.data.objects.new(f'o{i}',mesh(o['g'],o['m']));col.objects.link(ob);ob.hide_render=True;k=MATS[o['m'][0]][3]
    if k in('basic','luz','humo','img','mancha','rayo','chorro'): ob.visible_shadow=False;ob.visible_diffuse=False
    if k in('basic','img','rayo','chorro'): ob.visible_glossy=False
    if k=='vidrio': ob.visible_shadow=False
    OB.append(ob)
# ---------- pasto en matas instanciadas
LG=META.get('lago');gm_=next(m for m in MATS if m[3]=='pasto');ti=1.5;n=2300;V_=[];T_=[]
for q in range(n):
    x,z=rng.uniform(0,ti,2);a=rng.uniform(0,6.283);h=rng.uniform(.045,.105);w=rng.uniform(.008,.014);lx,lz=rng.normal(0,.035,2);dx,dz=math.cos(a)*w,math.sin(a)*w;k=len(V_);V_+=[(x-dx,0,z-dz),(x+dx,0,z+dz),(x+lx*.4+dx*.6,h*.6,z+lz*.4+dz*.6),(x+lx*.4-dx*.6,h*.6,z+lz*.4-dz*.6),(x+lx,h,z+lz)];T_+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
gme=bpy.data.meshes.new('pasto');gme.from_pydata(V_,[],T_);gmat=bpy.data.materials.new('brizna');nn=N(gmat);grgb=nn.n('ShaderNodeRGB');gi=nn.n('ShaderNodeNewGeometry');p=nn.n('ShaderNodeBsdfPrincipled');tn=nn.n('ShaderNodeTexNoise');tn.inputs['Scale'].default_value=.35;nn.l(gi.outputs['Position'],tn.inputs['Vector']);C=grgb.outputs[0];b1=nn.mix(gi.outputs['Random Per Island'],nn.mix(1.0,C,(.50,.56,.62),'MULTIPLY'),nn.mix(1.0,C,(1.05,.98,1.15),'MULTIPLY'));nn.l(nn.mix(nn.math('MULTIPLY',tn.outputs[0],.45),b1,nn.mix(1.0,b1,(.75,.9,.6),'MULTIPLY')),p.inputs['Base Color']);p.inputs['Roughness'].default_value=.6;nn.l(p.outputs[0],nn.o.inputs[0]);gme.materials.append(gmat);GR=[];GX=[]
for i in range(-18,18):
    for j in range(-20,9 if True else 0):
        x,z=i*ti,j*ti
        if z>14.2: continue
        if LG and x+ti>LG[0] and z<LG[3]: continue
        o=bpy.data.objects.new('g',gme);o.matrix_world=CV@Matrix.Translation((x,0,z));col.objects.link(o);GR.append(o);GX.append((x,z))
BL=[(V_[q*5][0]/2+V_[q*5+1][0]/2,V_[q*5][2]) for q in range(n)];TC={};LZ=[(None,7.05)]
def cortar(hz,ex=7.05,ez=4.05):
    # el pasto no crece debajo de la losa de la casa (hz=None: sin casa apoyada)
    hz=None if hz is None else round(hz,1)
    if (hz,ex)==LZ[0]: return
    LZ[0]=(hz,ex)
    for o,(x,z) in zip(GR,GX):
        o['no']=0
        if hz is None or x+ti<-ex or x>ex or z+ti<hz-ez or z>hz+ez: o.data=gme;continue
        ky=(round(x,2),round(z-hz,1),ex)
        if ky not in TC:
            kp=[q for q,(bx,bz) in enumerate(BL) if not(abs(x+bx)<ex+.03 and abs(z+bz-hz)<ez+.03)]
            if kp:
                m=bpy.data.meshes.new('pc');m.from_pydata([V_[q*5+r] for q in kp for r in range(5)],[],[tuple(5*w_+r for r in fc) for w_ in range(len(kp)) for fc in((0,1,2,3),(3,2,4))]);m.materials.append(gmat);TC[ky]=m
            else: TC[ky]=None
        if TC[ky]: o.data=TC[ky]
        else: o['no']=1
# ---------- arboleda de fondo
hm=[m for m in MATS if m[3]=='hojas'][0];BG=[]
for v in range(3):
    me=leaves(1.0,90+v);me.materials.append(hm[0]);boxuv(me);BG.append(me)
FD=[]
for q in range(300):
    a=rng.uniform(0,6.283);d=rng.uniform(44,120);x,z=math.cos(a)*d,math.sin(a)*d*.9
    if abs(z-18.2)<4 or (LG and LG[0]-3<x<LG[1] and z<LG[3]): continue
    s_=rng.uniform(1.8,3.8);o=bpy.data.objects.new('fd',BG[q%3]);o.matrix_world=CV@Matrix.Translation((x,s_*.85,z))@Matrix.Diagonal((s_,s_*1.15,s_,1));col.objects.link(o);FD.append(o)
# ---------- lluvia
JS=[]  # misma secuencia pseudoaleatoria no hace falta: gotas propias
rr=rng.uniform(size=(3000,3))*np.array([30,16,36])+np.array([-15,0,-19]);rme=bpy.data.meshes.new('lluvia');rme.from_pydata([(0,0,0)]*(3000*4),[],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(3000)]);rob=bpy.data.objects.new('lluvia',rme);col.objects.link(rob);rob.visible_shadow=False;rm=bpy.data.materials.new('gota');nn=N(rm);e=nn.n('ShaderNodeEmission');e.inputs[0].default_value=(.75,.85,.92,1);e.inputs[1].default_value=.8;tr=nn.n('ShaderNodeBsdfTransparent');mx=nn.n('ShaderNodeMixShader');mx.inputs[0].default_value=.42;nn.l(tr.outputs[0],mx.inputs[1]);nn.l(e.outputs[0],mx.inputs[2]);nn.l(mx.outputs[0],nn.o.inputs[0]);rme.materials.append(rm)
def lluvia(f,cam):
    t=f['t'];y=(rr[:,1]-t*17)%16;x=rr[:,0]+y*.06;z=rr[:,2]+4;lz=z-f['HZ'];ax=abs(x);over=(ax<7.1)&(lz>-4.2)&(lz<np.where(ax<3.2,5,4.2))&(y<3.2+f['HY']);
    if f['nr']: over|=(ax<7.1)&(abs(lz)<4.2)
    d=np.sqrt((x-cam[0])**2+(y-cam[1])**2+(z-cam[2])**2);y=np.where(over|(d<6),-60,y);rt=np.array([cam[2]-z,0*z,-(cam[0]-x)]);rt=rt/np.linalg.norm(rt,axis=0)*.0055*np.clip(d/12,.7,2.2);h=.42;P=np.stack([np.stack([x-rt[0],y,z-rt[2]],1),np.stack([x+rt[0],y,z+rt[2]],1),np.stack([x+rt[0]+.03,y+h,z+rt[2]],1),np.stack([x-rt[0]+.03,y+h,z-rt[2]],1)],1).reshape(-1,3);rme.vertices.foreach_set('co',P.astype('f').ravel());rme.update();rob.matrix_world=CV
# ---------- luces, camara, mundo
sl=bpy.data.lights.new('sol','SUN');sl.angle=math.radians(1.6);so=bpy.data.objects.new('sol',sl);col.objects.link(so);pl=bpy.data.lights.new('lamp','POINT');pl.color=(1,.66,.34);pl.shadow_soft_size=.25;po=bpy.data.objects.new('lamp',pl);col.objects.link(po)
IN=[]
IFX=[]
for x,y,z,en,*fx_ in META.get('luces') or ((0,2.3,1.5,34),(-.5,2.3,-2,22),(-5,2.3,2,20),(5,2.3,2,20)):
    IFX.append(bool(fx_))
    l=bpy.data.lights.new('in','POINT');l.color=(1,.8,.58);l.shadow_soft_size=.3;o=bpy.data.objects.new('in',l);col.objects.link(o);o.visible_glossy=False;IN.append((o,x,y,z,en))
cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);col.objects.link(co);sn.camera=co;cd.sensor_fit='VERTICAL';cd.clip_end=400;cd.clip_start=.05
w=bpy.data.worlds.new('w');sn.world=w;w.use_nodes=True;wt=w.node_tree;wt.nodes.clear();W=N.__new__(N);W.t=wt;W.o=W.n('ShaderNodeOutputWorld');c0=W.n('ShaderNodeRGB');c1=W.n('ShaderNodeRGB');ch=W.n('ShaderNodeRGB');sx=W.n('ShaderNodeSeparateXYZ');W.l(W.n('ShaderNodeTexCoord').outputs['Generated'],sx.inputs[0]);gf=W.math('POWER',W.math('MINIMUM',1.0,W.math('MAXIMUM',0.0,W.math('MULTIPLY',sx.outputs[2],2.2))),.7);b1=W.n('ShaderNodeBackground');W.l(W.mix(gf,c0.outputs[0],c1.outputs[0]),b1.inputs[0]);b2=W.n('ShaderNodeBackground');W.l(W.mix(.35,ch.outputs[0],c1.outputs[0]),b2.inputs[0]);lp=W.n('ShaderNodeLightPath');mx=W.n('ShaderNodeMixShader');W.l(lp.outputs['Is Camera Ray'],mx.inputs[0]);W.l(b2.outputs[0],mx.inputs[1]);W.l(b1.outputs[0],mx.inputs[2]);W.l(mx.outputs[0],W.o.inputs[0])
sn.render.engine='CYCLES';cy=sn.cycles;cy.device='CPU';cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.adaptive_min_samples=max(6,SPP//3);cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.max_bounces=5;cy.diffuse_bounces=3;cy.glossy_bounces=2;cy.transparent_max_bounces=14;cy.transmission_bounces=2;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.sample_clamp_direct=20
sn.render.use_persistent_data=True;sn.render.resolution_x=RX;sn.render.resolution_y=RY;sn.render.resolution_percentage=100;sn.view_settings.view_transform='AgX'
try: sn.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sn.render.image_settings.file_format='JPEG';sn.render.image_settings.quality=95
EXPO={'noc':.6,'fie':.75,'llu':.25};SUNK={'noc':.7,'fie':.7}
JT=[((i*7)%23)*.0005*(MATS[o['m'][0]][3] in('plaster','techo','azulejo','cemento')) for i,o in enumerate(SC['O'])]
def apply(f):
    for i,m in f['c']:
        o=OB[i]
        if m==0: o.hide_render=True
        else:
            j=JT[i];o.hide_render=False;o.matrix_world=CV@Matrix(((m[0],m[3],m[6],m[9]+j*.6),(m[1],m[4],m[7],m[10]+j),(m[2],m[5],m[8],m[11]),(0,0,0,1)))
    for i,c,op in f['m']:
        MATS[i][1].outputs[0].default_value=(*lin(c),1);MATS[i][2].outputs[0].default_value=op
def shot(f,path):
    e=f['cam'];co.matrix_world=CV@Matrix([[e[r+4*c] for c in range(4)] for r in range(4)]);cd.angle=math.radians(e[16]);d=CV.to_3x3()@Vector(f['sun']);so.rotation_euler=d.to_track_quat('Z','Y').to_euler();md=f['md'];sl.energy=f['si']*1.2*SUNK.get(md,1);sl.color=lin(f['sc'])
    c0.outputs[0].default_value=(*lin(f['s0']),1);c1.outputs[0].default_value=(*lin(f['s1']),1);ch.outputs[0].default_value=(*lin(f['hc']),1);b1.inputs[1].default_value=1.15;b2.inputs[1].default_value=f['hi']*.95
    po.location=CV@Vector(f['lp'][:3]);pl.energy=f['lp'][3]*9;po.hide_render=f['lp'][3]<=0
    grgb.outputs[0].default_value=gm_[1].outputs[0].default_value;rob.hide_render=not f['rain']
    if f['rain']: lluvia(f,e[12:15])
    lo=OB[META.get('slab',625)];mw=lo.matrix_world;c_=abs(mw[0][0]);qs=(not lo.hide_render) and abs(mw.translation.z+.58)<.12 and abs(mw.translation.x)<.1 and (c_<.01 or c_>.99)
    if qs: cortar(-mw.translation.y,*((7.05,4.05) if c_>.99 else (4.05,7.05)))
    else: cortar(None)
    for g in GR: g.hide_render=bool(f['dt'] or g.get('no',0))
    for g in FD: g.hide_render=f['dt']
    for q,(o,x,y,z,en) in enumerate(IN):
        th=f.get('HR',0);x,z=x*math.cos(th)+z*math.sin(th),-x*math.sin(th)+z*math.cos(th);o.location=CV@Vector((x+(0 if IFX[q] else f.get('HX',0)),y+f['HY'],z+f['HZ']));o.data.energy=en*(2.2 if md in('noc','fie') else 1);o.hide_render=f['dt'] or f['nr'] or (f['t']<2.1 and 'slab' not in META)
    for v_ in VN: v_.default_value=1.1 if md in('noc','fie') else 0
    for w_ in TIME: w_.default_value=f['t']*.9
    sn.view_settings.exposure=EXPO.get(md,-0.08)+f.get('ex',0);cy.seed=int(f['t']*1000)%100000;sn.render.filepath=path;bpy.ops.render.render(write_still=True)

# ---- arte: un cuadro, cámara propia, foto y planos de línea
JOBS=json.load(open(A[6]));cur=-1
def lineas(path):
    vl=bpy.context.view_layer;oc=[g.hide_render for g in GR];of=[g.hide_render for g in FD]
    for g in GR+FD: g.hide_render=True
    hid=[]
    for o,ob in zip(OB,SC['O']):
        if MATS[ob['m'][0]][3] in('basic','luz','humo','img','mancha','rayo','chorro','vidrio') and not o.hide_render: o.hide_render=True;hid.append(o)
    vt=sn.view_settings.view_transform;lk=sn.view_settings.look;ex=sn.view_settings.exposure;sn.view_settings.look='None';sn.view_settings.view_transform='Raw';sn.view_settings.exposure=0;cy.use_denoising=False;sp=cy.samples;cy.samples=1;cy.use_adaptive_sampling=False;cy.pixel_filter_type='BOX';cy.filter_width=.01
    sn.render.image_settings.file_format='PNG';sn.render.image_settings.color_depth='16';sn.render.resolution_x,sn.render.resolution_y=J['res'];sn.render.resolution_percentage=200
    wo=b1.inputs[1].default_value;b1.inputs[1].default_value=0
    for nm in('n','d'):
        m=bpy.data.materials.new('ov'+nm);q=N(m);e=q.n('ShaderNodeEmission')
        if nm=='n':
            g=q.n('ShaderNodeNewGeometry');v=q.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD');q.l(g.outputs['Normal'],v.inputs[0]);v.inputs[1].default_value=(.5,.5,.5);v.inputs[2].default_value=(.5,.5,.5);q.l(v.outputs[0],e.inputs[0])
        else:
            c=q.n('ShaderNodeCameraData');oi=q.n('ShaderNodeObjectInfo');cc=q.n('ShaderNodeCombineColor');q.l(q.math('DIVIDE',c.outputs['View Distance'],80.0),cc.inputs[0]);q.l(oi.outputs['Random'],cc.inputs[1]);q.l(cc.outputs[0],e.inputs[0])
        q.l(e.outputs[0],q.o.inputs[0]);vl.material_override=m;sn.render.filepath=path+'_'+nm+'.png';bpy.ops.render.render(write_still=True)
    vl.material_override=None;b1.inputs[1].default_value=wo
    sn.view_settings.view_transform=vt;sn.view_settings.look=lk;sn.view_settings.exposure=ex;cy.use_denoising=True;cy.samples=sp;cy.use_adaptive_sampling=True;cy.pixel_filter_type='BLACKMAN_HARRIS';cy.filter_width=1.5;sn.render.image_settings.color_depth='8';sn.render.image_settings.file_format='JPEG';sn.render.resolution_percentage=100
    for g,h in zip(GR,oc): g.hide_render=h
    for g,h in zip(FD,of): g.hide_render=h
    for o in hid: o.hide_render=False
for J in JOBS:
    while cur<J['q']: cur+=1;apply(F[cur])
    f=dict(F[J['q']]);c0_=f['cam'];p=np.array(J.get('pos',[0,0,1]),float);tg=np.array(J.get('tgt',[0,0,0]),float);z=p-tg;z/=np.linalg.norm(z);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x);f['cam']=[*x,0,*y,0,*z,0,*p,1,J.get('fov',40)]
    if 'pos' not in J: f['cam']=c0_
    f.update(J.get('f',{}));sn.render.resolution_x,sn.render.resolution_y=J.get('res0',J['res']);cy.samples=J.get('spp',8);cd.shift_y=J.get('sy',0);cd.shift_x=J.get('sx',0);cy.adaptive_threshold=J.get('th',.03)
    for k in J.get('hide',[]): OB[k].hide_render=True
    t1=time.time();shot(f,'arte/'+J['out']+'.jpg')
    if J.get('lin'): lineas('arte/'+J['out'])
    print(J['out'],round(time.time()-t1,1),flush=True)
