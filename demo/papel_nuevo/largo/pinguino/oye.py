import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]; import os; os.chdir('/home/claude/mus/asr')
import warnings;import sherpa_onnx,soundfile as sf,soxr,numpy as np,json,re,unicodedata,difflib
D='sherpa-onnx-whisper-small'; R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/small-encoder.int8.onnx',decoder=f'{D}/small-decoder.int8.onnx',tokens=f'{D}/small-tokens.txt',language='es',num_threads=2,tail_paddings=800)
NN=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).split()
G=dict(l[1:].split(" ",1) for l in open('/home/claude/p/guion.txt') if l[0]=='@')
J=json.load(open('/home/claude/p/datos.json')); x,sr=sf.read(sys.argv[1],always_2d=True,dtype='float32'); ok=tot=0
for s in J['shots']:
    if s['k'] not in G: continue
    a,b=s['a']-.1,s['a']+s['d']; ref=NN(G[s['k']]); h=[]; n=int(np.ceil((b-a)/27)); 
    ws=[w['t'] for w in s['w']]; cs=[0]+[min(ws,key=lambda t:abs(t-(b-a)*i/n)) for i in range(1,n)]+[b-a]
    for i in range(n):
        y=soxr.resample(x[max(0,int((a+cs[i])*sr)):int((a+cs[i+1]+.05)*sr)].mean(1),sr,16000); q=R.create_stream(); q.accept_waveform(16000,y); R.decode_stream(q); h+=NN(q.result.text)
    m=difflib.SequenceMatcher(None,ref,h,autojunk=False); g=sum(z.size for z in m.get_matching_blocks()); ok+=g; tot+=len(ref)
    if g/len(ref)<.93: print(s['k'],f'{100*g/len(ref):.0f}%',' / '.join(' '.join(ref[i1:i2])+'→'+' '.join(h[j1:j2]) for op,i1,i2,j1,j2 in m.get_opcodes() if op!='equal'))
print('TOTAL',f'{100*ok/tot:.1f}%')
