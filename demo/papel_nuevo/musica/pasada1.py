import sys,os,json,subprocess,numpy as np,time,sherpa_onnx
k,K=int(sys.argv[1]),int(sys.argv[2]); D='/home/claude/mus/tag/sherpa-onnx-ced-tiny-audio-tagging-2024-04-19'
T=sherpa_onnx.AudioTagging(sherpa_onnx.AudioTaggingConfig(model=sherpa_onnx.AudioTaggingModelConfig(ced=f'{D}/model.int8.onnx',num_threads=1),labels=f'{D}/class_labels_indices.csv',top_k=527))
idx=json.load(open('idx.json')); hs=sorted(idx)[k::K]; out=open(f'p1_{k}.jsonl','w'); t0=time.time(); ta=tb=0
for i,h in enumerate(hs):
    try:
        a=time.time(); r=subprocess.run(['ffmpeg','-v','quiet','-ss','12','-t','10','-i',f'm/{h}.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout; y=np.frombuffer(r,np.float32)
        if len(y)<16000*8: continue
        b=time.time(); ta+=b-a; y=y/(np.sqrt((y**2).mean())+1e-9)*.09; s=T.create_stream(); s.accept_waveform(16000,y); c={q.name:round(q.prob,3) for q in T.compute(s) if q.prob>.01}; tb+=time.time()-b
        # fuerza del pulso: autocorrelacion de los ataques
        n=len(y)//160; e=np.log1p(1000*(y[:n*160].reshape(n,160)**2).mean(1)); d=np.maximum(0,np.diff(e)); d=d-d.mean(); ac=np.correlate(d,d,'full')[len(d)-1:]; ac/=ac[0]+1e-9; L=np.arange(30,120); p=int(L[np.argmax(ac[30:120])])
        out.write(json.dumps(dict(h=h,d=idx[h][0],f=idx[h][1],c=c,pulso=round(float(ac[p]),3),bpm=round(6000/p,1)),ensure_ascii=False)+'\n'); out.flush()
    except Exception as e: print(h,e,flush=True)
    if i%50==0: print(k,i,len(hs),f'{time.time()-t0:.0f}s dec {ta:.0f} mod {tb:.0f}',flush=True)
