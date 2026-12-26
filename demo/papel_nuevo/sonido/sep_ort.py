# igual que sep.py pero con onnxruntime (sin sherpa_onnx): python3 sep_ort.py cala paya angu
import sys,glob,subprocess,numpy as np,soundfile as sf,onnxruntime as ort
SR=44100;N=6144;H=1024;F=3072;TT=256;C=H*(TT-1);tr=N//2;gen=C-2*tr;win=np.hanning(N+1)[:-1].astype(np.float32)
S=ort.InferenceSession('/home/claude/m/voc.onnx',providers=['CPUExecutionProvider'])
def st(x): # (2,C)->(1,4,F,T)
    p=np.pad(x,((0,0),(tr,tr)),mode='reflect'); f=np.stack([p[:,i*H:i*H+N] for i in range(TT)],1)*win; q=np.fft.rfft(f,axis=-1)[:,:,:F].transpose(0,2,1); return np.stack([q[0].real,q[0].imag,q[1].real,q[1].imag])[None].astype(np.float32)
def ist(q):
    z=np.stack([q[0]+1j*q[1],q[2]+1j*q[3]]); z=np.concatenate([z,np.zeros((2,N//2+1-F,TT))],1).transpose(0,2,1); f=np.fft.irfft(z,n=N,axis=-1)*win; L=C+N; o=np.zeros((2,L)); w=np.zeros(L)
    for i in range(TT): o[:,i*H:i*H+N]+=f[:,i]; w[i*H:i*H+N]+=win**2
    return (o/np.maximum(w,1e-8))[:,tr:tr+C]
for v in sys.argv[1:]:
    p=glob.glob(f'/home/claude/m/voz/{v}.*.m4a')[0]; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).T
    n=x.shape[1]; stp=gen//2; X=np.pad(x,((0,0),(tr+stp,tr+gen+stp))); o=np.zeros_like(X,dtype=np.float64); W=np.zeros(X.shape[1]); hw=np.hanning(gen+2)[1:-1]
    for i in range(0,X.shape[1]-C+1,stp):
        y=ist(S.run(None,{'input':st(X[:,i:i+C])})[0][0]); o[:,i+tr:i+tr+gen]+=y[:,tr:tr+gen]*hw; W[i+tr:i+tr+gen]+=hw
    y=(o/np.maximum(W,1e-6))[:,tr+stp:tr+stp+n]; sf.write(f'/home/claude/m/voz/{v}.wav',y.T,SR)
    r=x-y; d=lambda q:round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1); print(v,n/SR,'voz',d(y),'resto',d(r),flush=True)
