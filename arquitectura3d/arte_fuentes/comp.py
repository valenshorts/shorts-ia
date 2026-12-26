import cv2,numpy as np,sys
def lineas(p,fondo=(24,40,66),tinta=(214,230,245),g=1.0):
    n=cv2.imread(p+'_n.png',-1)[...,:3].astype('f')/65535;d=cv2.imread(p+'_d.png',-1).astype('f')/65535
    dep=d[...,2]*80;idd=d[...,1]
    def df(a): 
        x=np.zeros(a.shape[:2],'f');
        for sx,sy in((1,0),(0,1)):
            b=np.roll(a,(sy,sx),(0,1));e=np.abs(a-b);e=e.sum(2) if e.ndim==3 else e;x=np.maximum(x,e)
        return x
    en=np.clip((df(n)-.10)/.25,0,1);ed=np.clip((df(dep)/np.maximum(dep,1)-.012)/.02,0,1);ei=(df(idd)>.002).astype('f')*.8
    e=np.maximum(np.maximum(en,ed),ei);e[0]=0;e[:,0]=0
    if g>1: e=cv2.dilate(e,np.ones((int(g),)*2,np.uint8))
    e=cv2.GaussianBlur(e,(0,0),.6);far=np.clip(1.25-dep/75,.25,1);e*=far
    h,w=e.shape;bg=np.zeros((h,w,3),'f')+np.array(fondo[::-1],'f')
    s=max(8,w//64);gr=np.zeros((h,w),'f');gr[::s]=.055;gr[:,::s]=.055;gr[::s*4]=.1;gr[:,::s*4]=.1
    a=np.clip(np.maximum(e,gr),0,1)[...,None];return bg*(1-a)+np.array(tinta[::-1],'f')*a
def unir(p,x0,ancho,incl=0,out=None,**k):
    f=cv2.imread(p+'.jpg').astype('f');l=lineas(p,**k);h,w=f.shape[:2];X=np.arange(w)[None]+(np.arange(h)[:,None]-h/2)*incl;m=np.clip((X-x0)/ancho,0,1);m=(m*m*(3-2*m))[...,None];r=l*(1-m)+f*m;r=np.clip(r,0,255).astype('uint8')
    if out: cv2.imwrite(out,r,[1,95])
    return r
