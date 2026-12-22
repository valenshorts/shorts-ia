# "Marcha nupcial" (Wagner, 1850: dominio publico) tocada con un organo de iglesia grabado (VCSL, CC0)
import sys; sys.path.insert(0,'.')
from banda import *
MAN=Tono('vcsl/Aerophones/Edge-blown Aerophones/Pipe Organ/**/Rode_Man3Open_*.wav',r'_([A-G]#?)(\d)\.wav',0) if 0 else None
def carga(pat):
    m={}
    for f in sorted(glob.glob(f'{R}/vcsl/Aerophones/Edge-blown Aerophones/Pipe Organ/**/{pat}',recursive=True)):
        q=re.search(r'_([A-G]#?)(\d)\.wav',f); m[midi(q[1],q[2])]=f
    return m
A,P=carga('Rode_Man3Open_*.wav'),carga('Rode_Pedal_*.wav')
if __name__=='__main__':
    for n,M in(('manual',A),('pedal',P)):
        print(n,[f'{k}:{69+12*np.log2(f0(rd(M[k]),25,2500)/440)-k:+.2f}' for k in sorted(M)][:22], 'dur',[round(len(rd(M[k]))/SR,1) for k in sorted(M)][:8])
