# sep.py: saca musica y efectos de voz/<v>.mez.m4a -> voz/<v>.wav (tramos de 6 s con solape). Las .sola solo se convierten
import glob,subprocess,numpy as np,soundfile as sf,sherpa_onnx as so,os,sys
c=so.OfflineSourceSeparationConfig(model=so.OfflineSourceSeparationModelConfig(uvr=so.OfflineSourceSeparationUvrModelConfig(model='voc.onnx'),num_threads=2)); S=so.OfflineSourceSeparation(c); SR=44100
for p in ([glob.glob(f"voz/{q}.*.m4a")[0] for q in sys.argv[1:]] or sorted(glob.glob("voz/*.m4a"))):
    v=p.split('/')[1].split('.')[0]; o=f'voz/{v}.wav'
    if os.path.exists(o): continue
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
    if '.sola.' in p: sf.write(o,x,SR); print(v,'sola',flush=True); continue
    L=6*SR; H=SR//2; y=np.zeros_like(x); w=np.zeros((len(x),1),np.float32); i=0
    while i<len(x):
        z=x[i:i+L]; q=np.ascontiguousarray(z.T); r=S.process(sample_rate=SR,samples=q); d=np.array(r.stems[0].data).T[:len(z)]; f=np.ones((len(d),1),np.float32); k=min(H,len(d)//2)
        if i: f[:k,0]=np.linspace(0,1,k)
        if i+L<len(x): f[-k:,0]=np.linspace(1,0,k)
        y[i:i+len(d)]+=d*f; w[i:i+len(d)]+=f; i+=L-H
    sf.write(o,y/np.maximum(w,1e-3),SR); print(v,'ok',flush=True)
