import sys,os,sherpa_onnx,soundfile as sf,soxr
D='/home/claude/mus/asr/sherpa-onnx-whisper-small';R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/small-encoder.int8.onnx',decoder=f'{D}/small-decoder.int8.onnx',tokens=f'{D}/small-tokens.txt',language='es',num_threads=2,tail_paddings=800)
x,sr=sf.read(sys.argv[1],always_2d=True,dtype='float32')
for a in sys.argv[2:]:
    p,q=map(float,a.split('-'));y=soxr.resample(x[int(p*sr):int(q*sr)].mean(1),sr,16000);s=R.create_stream();s.accept_waveform(16000,y);R.decode_stream(s);print(a,s.result.text)
