import numpy as np, wave, json, subprocess
S,END=json.loads(subprocess.check_output(['python3','film.py','times'])); sr=48000; N=int(END*sr); m=np.zeros(N); rg=np.random.default_rng(3)
def add(x,t,g):
    i=max(0,int(t*sr)); x=x[:max(0,N-i)]; m[i:i+len(x)]+=x*g
T=lambda d: np.arange(int(d*sr))/sr
def pop(f=600): t=T(.13); return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*32)
def ding(f=1320): t=T(.8); return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*6)
def thud(): t=T(.28); return np.sin(2*np.pi*(90*t-60*t*t))*np.exp(-t*14)+.2*rg.normal(size=len(t))*np.exp(-t*45)
def wh(d=.35): t=T(d); return np.convolve(rg.normal(size=len(t)),np.ones(30)/30,'same')*np.sin(np.pi*t/d)**2*2.5
def click(): t=T(.03); return np.sin(2*np.pi*2300*t)*np.exp(-t*170)
def boing(): t=T(.6); return np.sin(2*np.pi*(260*t+500*t*t))*np.exp(-t*5)
MISS,SPL=S[1]+1.3,S[1]+1.72; THR=S[4]+.45; FIX=S[5]+.15
def flip(): t=T(.5); return (np.sin(2*np.pi*3150*t)+.6*np.sin(2*np.pi*4720*t))*np.exp(-t*9)*(.7+.3*np.sin(2*np.pi*23*t))
def water(d=.9,f=1): t=T(d); n=rg.normal(size=len(t)); lo=np.convolve(n,np.ones(14)/14,'same')*3; return lo*np.exp(-t*5/f)*np.minimum(1,t*90)+.35*np.sin(2*np.pi*(180*t+260*t*t))*np.exp(-t*9)
def knock(): t=T(.16); return np.sin(2*np.pi*(310*t-400*t*t))*np.exp(-t*34)+.35*rg.normal(size=len(t))*np.exp(-t*110)
t=np.arange(N)/sr; sea=np.convolve(rg.normal(size=N),np.ones(60)/60,'same')*(.6+.4*np.sin(2*np.pi*t/4.2)); m+=sea*.05
for a in (.3,1.55,2.75,S[1]+.35): add(flip(),a,.06)
for a in (1.35,2.6): add(click(),a,.25)
add(wh(),S[1]-.25,.08); add(pop(520),1.65,.1)
add(water(.9),SPL,.28); add(water(1.1,1.5),S[2]-.3,.4); add(ding(1568),S[2]+.05,.05)
add(boing(),S[3]-.02,.1); add(wh(.5),THR,.14); add(thud(),THR+.55,.25); add(ding(1760),S[4]+1.7,.05)
add(boing(),S[5]-.5,.1); add(thud(),S[5]+.05,.35)
for i in range(3): add(knock(),FIX+.105+.42*(i+.25),.3)
add(wh(.6),S[5]+1.3,.1); add(pop(600),S[5]+2.0,.1); add(pop(720),S[5]+2.35,.1); add(ding(),S[5]+2.6,.05)
add(wh(.6),S[6]-.2,.1); h=T(1.3); add((np.sin(2*np.pi*98*h)+.6*np.sin(2*np.pi*147*h)+.3*np.sin(2*np.pi*196*h))*np.minimum(1,h*8)*np.exp(-h*2.2),S[6]+.1,.13)
add(wh(.6),S[6]+2.5,.09); add(pop(520),S[6]+3.2,.12)
for i in range(7):
    w=subprocess.run(['ffmpeg','-loglevel','error','-i',f's{i+1}.wav','-af','loudnorm=I=-16:TP=-2','-ac','1','-ar',str(sr),'-f','f32le','-'],stdout=subprocess.PIPE).stdout; add(np.frombuffer(w,'f4').astype(float),S[i],1)
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(m,-1,1)*32700).astype('<i2').tobytes())
