import comp,cv2,numpy as np
f=cv2.imread('ic.jpg').astype('f');H=1080
n=cv2.imread('ic_n.png',-1)[...,:3].astype('f')/65535;d=cv2.imread('ic_d.png',-1).astype('f')/65535
def df(a,k=2):
    x=np.zeros(a.shape[:2],'f')
    for s in((0,k),(k,0)):
        e=np.abs(a-np.roll(a,s,(0,1)));x=np.maximum(x,e.sum(2) if e.ndim==3 else e)
    return x
e=np.maximum((df(n)>.25),(df(d[...,1])>.002)).astype('uint8');e[:4]=0;e[:,:4]=0
e=cv2.dilate(e,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));e=cv2.GaussianBlur(e.astype('f'),(0,0),.9)
bg=np.zeros((H,H,3),'f')+np.array([74,44,24],'f');g=np.zeros((H,H),'f')
for k in range(0,H,60): g[:,k:k+2]=.10;g[k:k+2]=.10
a=np.clip(np.maximum(e,g),0,1)[...,None];l=bg*(1-a)+np.array([250,240,226],'f')*a
fil=d[...,1]>0;xs=np.where(fil.any(0))[0];ys=np.where(fil.any(1))[0];print(xs[0],xs[-1],ys[0],ys[-1])
import sys
fil=cv2.GaussianBlur(cv2.erode(fil.astype('uint8'),np.ones((2,2),'uint8')).astype('f'),(0,0),.7)[...,None]
cr=np.array([150,205,247],'f');sh=np.zeros((H,H),'f');cv2.ellipse(sh,(560,892),(400,26),0,0,360,1.,-1);sh=cv2.GaussianBlur(sh,(0,0),16)[...,None]*.38
f=f*fil+(cr*(1-sh)+np.array([60,90,140],'f')*sh)*(1-fil)
x0=int(sys.argv[1]);X=np.arange(H)[None,:,None];m=np.clip(X-x0,0,1).astype('f')
r=l*(1-m)+f*m;r[:,x0-3:x0+3]=255
cv2.imwrite('avatar.jpg',np.clip(r,0,255).astype('uint8'),[1,95])
c=np.full((H,H,3),255,'uint8');M=np.zeros((H,H),'uint8');cv2.circle(M,(540,540),540,255,-1,cv2.LINE_AA);o=(np.clip(r,0,255)*(M[...,None]/255)+255*(1-M[...,None]/255)).astype('uint8')
s=np.full((600,1300,3),255,'uint8');s[:,:600]=cv2.resize(o,(600,600),interpolation=3)
x=640
for z in(150,77,40): s[100:100+z,x:x+z]=cv2.resize(o,(z,z),interpolation=3);x+=z+40
for k,z in enumerate((48,)): s[300:540,640:880]=cv2.resize(cv2.resize(o,(z,z),interpolation=3),(240,240),interpolation=0)
cv2.imwrite('avt.jpg',s)
