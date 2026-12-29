# lib_absu.py: sonido de los absurdos rápidos (29/12). Todo se ata a la misma palabra que la toma: P() = K_() del dibujo
exec(open('/home/claude/m/lib_cons.py').read())
def P(e,w,n=0): return K(e,w,n)-.07
def rafaga(n,a,b,p,g,r0=.9,dr=.1,m=4,**k):
    t=a;i=0
    while t<b-.03: ad(n,t,g,r=r0+dr*(i%m),**k); t+=p; i+=1
def z(n,t,g=-8,d=None,**k):      # efecto recortado a d segundos
    ad(n,t,g,**(dict(dur=d,fo=min(.2,d/3)) if d else {}),**k)
def escalon(t,n=3,p=.13,g=-7):   # zoom a saltos
    for i in range(n): pum(t+i*p,g+i*1.5,.9-.1*i)
