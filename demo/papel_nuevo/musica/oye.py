import sys,json,numpy as np,sherpa_onnx,glob
sys.path.insert(0,'b'); from montar import *
D=glob.glob('tag/*/')[0]; T=sherpa_onnx.AudioTagging(sherpa_onnx.AudioTaggingConfig(model=sherpa_onnx.AudioTaggingModelConfig(ced=D+'model.int8.onnx',num_threads=2),labels=D+'class_labels_indices.csv',top_k=12))
S=json.load(open('sel.json')); O={}
for h,n in S.items():
    try:
        x=leer(f't/{h}.mp3'); L=len(x)/SR; y=x[:int(110*SR)]; G=grilla(y); u=uno(y,G); c={}
        for p in(.15,.4,.7):
            z=x[int(L*p*SR):][:SR*10].mean(1)[::3].copy(); z=z/(np.sqrt((z**2).mean())+1e-9)*.09; s=T.create_stream(); s.accept_waveform(16000,z.astype(np.float32))
            for q in T.compute(s): c[q.name]=c.get(q.name,0)+q.prob/3
        E=energia(y,G); O[h]=dict(n=n,L=L,**G,uno=u,E=[round(float(e),1) for e in E],tags=c)
        print(h,n.split('/')[-1][:44],'| L%.0f bpm%.1f clar%.2f fase%s cam%s |'%(L,G['bpm'],G['claridad'],G['fase'],u['cambios']),', '.join(f'{k}:{v:.2f}' for k,v in sorted(c.items(),key=lambda q:-q[1]) if k!='Music')[:150],flush=True)
    except Exception as e: print(h,n,e)
json.dump(O,open('oye.json','w'),default=float,ensure_ascii=False)
