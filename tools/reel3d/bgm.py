import numpy as np, json, sys, wave
SR=44100
spec=json.load(open(sys.argv[1])); out=sys.argv[2]
T=sum(s['d'] for s in spec); N=int(SR*T)+SR
t=np.arange(N)/SR; y=np.zeros(N)
def n2f(n): return 440*2**((n-69)/12)
chords=[[57,60,64,67],[53,57,60,64],[48,52,55,59],[55,59,62,65]]  # Am7 Fmaj7 Cmaj7 G7
bar=4.0
# pad
for i in range(int(T/bar)+1):
    c=chords[i%4]; s0=int(i*bar*SR); L=int((bar+1.5)*SR); s1=min(N,s0+L); tt=np.arange(s1-s0)/SR
    env=np.minimum(1,tt/1.2)*np.exp(-np.maximum(0,tt-bar)/0.6)
    for n in c:
        f=n2f(n)
        w=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*f*2.003*tt)+0.15*np.sin(2*np.pi*f*0.5*tt))
        y[s0:s1]+=0.05*env*w*(1+0.2*np.sin(2*np.pi*0.3*tt))
# plucks (8th notes arpeggio, soft)
step=0.5
for k in range(int(T/step)):
    c=chords[int(k*step/bar)%4]; n=c[[0,2,1,3,2,1,3,2][k%8]]+12
    s0=int(k*step*SR); L=int(1.4*SR); s1=min(N,s0+L); tt=np.arange(s1-s0)/SR
    env=np.exp(-tt*3.2)*np.minimum(1,tt/0.005)
    f=n2f(n); y[s0:s1]+=0.035*env*(np.sin(2*np.pi*f*tt)+0.25*np.sin(2*np.pi*2*f*tt))
# soft kick + hat on beats (lofi feel)
for k in range(int(T/1.0)):
    s0=int(k*SR); L=int(0.3*SR); tt=np.arange(L)/SR
    if s0+L>N: break
    if k%2==0: y[s0:s0+L]+=0.12*np.sin(2*np.pi*(55+60*np.exp(-tt*30))*tt)*np.exp(-tt*12)
    h0=s0+int(0.5*SR); hh=np.random.randn(int(0.05*SR))*np.exp(-np.arange(int(0.05*SR))/SR*90)*0.012
    y[h0:h0+len(hh)]+=hh
# whoosh at scene changes
rng=np.random.default_rng(1); tc=0
prev=None
for i,s in enumerate(spec[:-1]):
    tc+=s['d']
    if spec[i+1].get('st',i)==s.get('st',-1): continue
    s0=int((tc-0.35)*SR); L=int(0.7*SR); tt=np.arange(L)/SR
    nz=rng.standard_normal(L); nz=np.convolve(nz,np.ones(30)/30,'same')
    y[s0:s0+L]+=0.25*nz*np.sin(np.pi*tt/0.7)**2
# simple lowpass smoothing + fade
y=np.convolve(y,np.ones(3)/3,'same')
y[:int(0.3*SR)]*=np.linspace(0,1,int(0.3*SR)); fo=int(1.5*SR); y[int(T*SR)-fo:int(T*SR)]*=np.linspace(1,0,fo); y=y[:int(T*SR)]
y=y/np.max(np.abs(y))*0.6
st=np.stack([y,np.roll(y,300)],1)
with wave.open(out,'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes())
print('ok',T)
