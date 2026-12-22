import sys,numpy as np,sherpa_onnx,soundfile as sf,soxr
D='/home/claude/mus/tag/sherpa-onnx-ced-base-audio-tagging-2024-04-19'
cfg=sherpa_onnx.AudioTaggingConfig(model=sherpa_onnx.AudioTaggingModelConfig(ced=f'{D}/model.int8.onnx',num_threads=2),labels=f'{D}/class_labels_indices.csv',top_k=527)
T=sherpa_onnx.AudioTagging(cfg)
def tags(x,sr,n=14):
    s=T.create_stream(); m=x.mean(1) if x.ndim>1 else x; m=soxr.resample(m.astype(np.float32),sr,16000); m=m/ (np.sqrt((m**2).mean())+1e-9)*.08; s.accept_waveform(16000,m); return [(a.name,a.prob) for a in T.compute(s)]
if __name__=='__main__':
    for f in sys.argv[1:]:
        x,sr=sf.read(f,always_2d=True); acc={}
        W=[x[i:i+10*sr] for i in range(0,max(1,len(x)-5*sr),10*sr)]
        for w in W:
            for n,p in tags(w,sr): acc[n]=acc.get(n,0)+p/len(W)
        print(f.split('/')[-1],'|',' · '.join(f'{n} {p:.2f}' for n,p in sorted(acc.items(),key=lambda q:-q[1])[:16]))
