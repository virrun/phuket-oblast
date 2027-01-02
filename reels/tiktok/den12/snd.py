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
LAND=.42; DROP=S[3]+.35; SPL=DROP+.55; PAL=S[4]+1.0; HUG=S[4]+1.75; WIDE=S[5]+2.35; MAP=S[6]+1.35; DIG=S[7]-.05
def flip(): t=T(.5); return (np.sin(2*np.pi*3150*t)+.6*np.sin(2*np.pi*4720*t))*np.exp(-t*9)*(.7+.3*np.sin(2*np.pi*23*t))
def water(d=.9,f=1): t=T(d); n=rg.normal(size=len(t)); lo=np.convolve(n,np.ones(14)/14,'same')*3; return lo*np.exp(-t*5/f)*np.minimum(1,t*90)+.35*np.sin(2*np.pi*(180*t+260*t*t))*np.exp(-t*9)
def knock(): t=T(.16); return np.sin(2*np.pi*(310*t-400*t*t))*np.exp(-t*34)+.35*rg.normal(size=len(t))*np.exp(-t*110)
t=np.arange(N)/sr; sea=np.convolve(rg.normal(size=N),np.ones(60)/60,'same')*(.6+.4*np.sin(2*np.pi*t/4.2)); m+=sea*.05
def steel(): t=T(.7); return sum(g*np.sin(2*np.pi*f*t) for f,g in ((2210,.6),(3470,.5),(5120,.3)))*np.exp(-t*7)
def paper(): t=T(.45); return np.convolve(rg.normal(size=len(t)),np.ones(5)/5,'same')*(.5+.5*np.sign(np.sin(2*np.pi*19*t)))*np.sin(np.pi*t/.45)*1.2
add(wh(.45),0,.14); add(thud(),LAND,.45); add(steel(),LAND+.08,.06); add(boing(),.5,.06)
add(wh(),S[1]-.1,.08); add(pop(520),S[1]+1.2,.1)
add(pop(620),S[2]+.35,.13); add(ding(1568),S[2]+2.1,.06); add(pop(560),S[2]+2.2,.09)
add(wh(.5),DROP,.12); add(steel(),DROP+.05,.04); add(water(.9),SPL,.3)
add(pop(420),PAL-.12,.05); add(thud(),HUG+.35,.08)
add(ding(1320),S[5]+.05,.05); add(wh(.7),WIDE-.05,.1); add(pop(600),WIDE+.7,.1); add(pop(720),WIDE+1.0,.1)
add(wh(.6),S[6]-.25,.09); add(paper(),MAP-.3,.07); add(ding(1760),MAP+1.3,.05)
add(boing(),DIG,.09); add(thud(),DIG+.5,.35); add(pop(500),DIG+.58,.12); add(wh(.6),S[7]+1.5,.09); add(pop(520),S[7]+2.1,.12)
for i in range(8):
    w=subprocess.run(['ffmpeg','-loglevel','error','-i',f's{i+1}.wav','-af','loudnorm=I=-16:TP=-2','-ac','1','-ar',str(sr),'-f','f32le','-'],stdout=subprocess.PIPE).stdout; add(np.frombuffer(w,'f4').astype(float),S[i],1)
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(m,-1,1)*32700).astype('<i2').tobytes())
