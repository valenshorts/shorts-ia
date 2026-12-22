import sherpa_onnx,soundfile as sf,soxr,numpy as np,json,re,sys,unicodedata,difflib
D='sherpa-onnx-whisper-small'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/small-encoder.int8.onnx',decoder=f'{D}/small-decoder.int8.onnx',tokens=f'{D}/small-tokens.txt',language='es',num_threads=2,tail_paddings=800)
N=lambda s:re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()).split()
def oir(x,sr,cortes):
    o=[]
    for a,b in cortes:
        s=R.create_stream(); y=soxr.resample(x[int(a*sr):int(b*sr)].mean(1).astype(np.float32),sr,16000); s.accept_waveform(16000,y); R.decode_stream(s); o.append(s.result.text.strip())
    return ' '.join(o)
T=dict(ping=[0,3.96,8.52,12.92,19.0,23.3,29.02,33.0,37.4],mant=[0,4.28,9.88,14.84,20.32,24.64,30.49,34.70,40.45]); C=dict(ping='pinguino_1912',mant='camaron_mantis_1912')
for v in ('ping','mant'):
    w=json.load(open(f'/home/claude/valenshorts/shorts-ia/demo/manual/{C[v]}/timeline.json'))['words']; ref=N(' '.join(q['x'] for q in w)); c=[(T[v][i],T[v][i+2]) for i in(0,2,4,6)]
    for n in sys.argv[1].split(','):
        p={'voz':f'/home/claude/m/mz/{v}_funk_voz.wav','vieja':f'/home/claude/m/{v}.wav'}.get(n,f'/home/claude/m/mz/{v}_{n}.wav'); x,sr=sf.read(p,always_2d=True); t=oir(x,sr,c); h=N(t); m=sum(b.size for b in difflib.SequenceMatcher(None,ref,h,autojunk=False).get_matching_blocks()); print(f'{v} {n:7s} palabras bien {m}/{len(ref)} = {100*m/len(ref):.0f}%'); 
        if len(sys.argv)>2: print('   ',t)
