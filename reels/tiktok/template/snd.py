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
for i in range(1,7): add(wh(),S[i]-.25,.1)
add(boing(),S[0]+.2,.14); add(thud(),S[0]+1.55,.4)
for i in range(3): add(pop(500+i*140),S[0]+.95+i*.32,.12)
add(thud(),S[1]+.05,.3)
for d in (.8,1.15,1.5): add(thud(),S[2]+d,.2)
add(ding(),S[2]+1.95,.09); add(ding(1568),S[2]+2.4,.09)
add(pop(700),S[3]+.1,.13); add(pop(820),S[3]+.8,.13); add(pop(420),S[3]+.85,.15); add(pop(470),S[3]+1.6,.15)
add(pop(420),S[4]+.6,.12); add(ding(1320),S[4]+1.5,.08); add(ding(1568),S[4]+2.75,.08); add(thud(),S[4]+2.95,.45)
for i in range(5): add(click(),S[5]-.5+i*.09,.2)
add(thud(),S[5]+.02,.3); add(pop(520),S[6]+.3,.14)
for i in range(7):
    w=subprocess.run(['ffmpeg','-loglevel','error','-i',f's{i+1}.wav','-af','loudnorm=I=-16:TP=-2','-ac','1','-ar',str(sr),'-f','f32le','-'],stdout=subprocess.PIPE).stdout; add(np.frombuffer(w,'f4').astype(float),S[i],1)
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(m,-1,1)*32700).astype('<i2').tobytes())
