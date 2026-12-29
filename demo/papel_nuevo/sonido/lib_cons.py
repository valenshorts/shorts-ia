# lib_cons.py: gestos de sonido de los consejos absurdos. (29/12) El original no se había guardado en el repo: esta es una versión rehecha.
exec(open('/home/claude/m/lib_cues.py').read())
def rem(w,n=None,g=-7):            # remate de la escena 0: golpe sobre el insulto
    t=K(0,w,9); pum(t-.02,-5)
    if n: ad(n,t,g,pk=True)
def tres_(w,n,g=-6,d=None):        # escena 1: "la mayoría de la gente…" y el insulto con su sonido
    corte(T[1],-9); t=K(1,w); ad(n,t-.05,g,**(dict(dur=d,fo=min(.2,d/3)) if d else {})); ad('golpe',t,-9)
def fin2(w,g=-7):                   # cierre: golpe con timbal sobre el último insulto
    fin_(K(len(T)-1,w,9)-.02,g)
def err():                         # escena 2: "Esto es un error."
    corte(T[2],-8); ad('errorr',K(2,'error')-.05,-5); pum(K(2,'error'),-6)
