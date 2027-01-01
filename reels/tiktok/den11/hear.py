# Проверка слов в озвучке: python3 hear.py s1.wav s2.wav
import glob,os,subprocess
M='sherpa-onnx-small-zipformer-ru-2024-09-18'
if not glob.glob('asr/sherpa*/'):
    subprocess.run('pip install -q --break-system-packages sherpa-onnx soundfile; mkdir -p asr; cd asr; curl -sL -o m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/%s.tar.bz2 && tar xjf m.tar.bz2'%M,shell=True,check=True)
import sherpa_onnx,soundfile as sf,glob,sys
d=glob.glob('asr/sherpa*/')[0]; g=lambda p: sorted(glob.glob(d+p))[0]
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=g('encoder*'),decoder=g('decoder*'),joiner=g('joiner*'),tokens=d+'tokens.txt',num_threads=2)
for f in sys.argv[1:]:
    x,s=sf.read(f,dtype='float32'); x=x if x.ndim==1 else x[:,0]; st=r.create_stream(); st.accept_waveform(s,x); r.decode_stream(st); print(f,st.result.text)
