"""How the sound set was made: every sound is calculated here, no samples, no downloads, so there is nothing to license.
python3 synth.py  writes the WAV files again (needs numpy and scipy). The mix only needs the finished WAVs."""
import sys, wave
from pathlib import Path
import numpy as np
SR=48000; rng=np.random.default_rng(7);out=None
def begin(total):
    global out,TOTAL
    TOTAL=total;out=np.zeros(int(total*SR)+2*SR)
def band(n,lo,hi):
    X=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR)
    m=np.clip(np.minimum((f-lo)/(0.15*lo+1),(hi-f)/(0.15*hi+1)),0,1); y=np.fft.irfft(X*m,n); return y/(np.abs(y).max()+1e-9)
def env(n,att,rel,shape=2.0):
    t=np.arange(n)/SR; a=np.clip(t/max(att,1e-4),0,1); r=np.clip((n/SR-t)/max(rel,1e-4),0,1); return (a*r)**shape
def dec(n,tau): return np.exp(-np.arange(n)/SR/tau)
def place(sig,t,gain_db):
    i=int(t*SR); g=10**(gain_db/20); j=min(len(out),i+len(sig)); out[i:j]+=g*sig[:j-i]
def click(dur=0.012,lo=2500,hi=7000): n=int(dur*SR); return band(n,lo,hi)*dec(n,dur/4)
def thud(f=140,dur=0.09): n=int(dur*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t*(1-0.25*t/dur))*dec(n,dur/3.5)
def ring(parts,dur,tau): n=int(dur*SR); t=np.arange(n)/SR; return sum(np.sin(2*np.pi*p*t+rng.uniform(0,6))*a for p,a in parts)*dec(n,tau)
def clack(big=False):
    s=np.zeros(int(0.25*SR)); c=click(0.01,2200,7500); s[:len(c)]+=c*0.9
    th=thud(120 if big else 160,0.12 if big else 0.07); s[:len(th)]+=th*(0.9 if big else 0.55)
    r=ring([(1250,.5),(2930,.35),(4710,.25)],0.25,0.07 if big else 0.04); s[:len(r)]+=r*(0.35 if big else 0.2)
    return s/np.abs(s).max()
def whoosh(dur=0.6,f0=250,f1=2200):
    n=int(dur*SR); hop=256; w=1024; y=rng.standard_normal(n+w); outw=np.zeros(n+w); win=np.hanning(w)
    for k,i in enumerate(range(0,n,hop)):
        p=i/n; fc=f0*(f1/f0)**p; X=np.fft.rfft(y[i:i+w]*win); f=np.fft.rfftfreq(w,1/SR)
        m=np.exp(-0.5*(np.log(np.maximum(f,1)/fc)/0.45)**2); outw[i:i+w]+=np.fft.irfft(X*m,w)*win
    s=outw[:n]; s/=np.abs(s).max()+1e-9; t=np.arange(n)/n; return s*(np.sin(np.pi*t**0.8)**1.6)
def flow(a,b,lo,hi,g,fi=.06,fo=.08):
    n=int((b-a)*SR);t=np.arange(n)/SR;y=band(n,lo,hi);wob=.8+.2*np.interp(t,np.arange(0,b-a+.2,.09),rng.random(len(np.arange(0,b-a+.2,.09))))
    e=np.clip(t/fi,0,1)*np.clip((b-a-t)/fo,0,1);r=np.sqrt((y**2).mean());place(y/r*.25*wob*e,a,g)
def blip(f,d=.05): n=int(d*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(f*t+f*4*t*t))*np.sin(np.pi*np.clip(t/d,0,1))**1.5
def bubbles(a,b,rate,g):
    t=a
    while t<b: place(blip(rng.uniform(500,1300),rng.uniform(.025,.055)),t,g+rng.uniform(-6,0));t+=rng.exponential(1/rate)

from scipy.signal import lfilter,fftconvolve,butter,sosfiltfilt,sosfilt
def norm(x): return x/(np.abs(x).max()+1e-9)
def sharp_click(body=.5):
    """hard metal snap: 1 ms broadband edge, two short metal partials, tiny low knock"""
    n=int(.16*SR);t=np.arange(n)/SR;s=np.zeros(n)
    c=band(int(.006*SR),2200,11000)*dec(int(.006*SR),.0011);s[:len(c)]+=1.0*c/np.abs(c).max()
    c2=band(int(.004*SR),3000,9000)*dec(int(.004*SR),.0009);k=int(.0095*SR);s[k:k+len(c2)]+=.45*c2/np.abs(c2).max()
    for f,a,tau in ((2350,.42,.013),(3720,.36,.010),(5480,.22,.007),(980,.25,.012)): s+=a*np.sin(2*np.pi*f*t+f)*np.exp(-t/tau)
    s+=body*np.sin(2*np.pi*(150*t-260*t*t))*np.exp(-t/.022)
    return norm(s)
def pop(f0=330,f1=1050,d=.075):
    """cartoon pop: fast rising sine blip with a soft mouth-pop edge"""
    n=int((d+.05)*SR);t=np.arange(n)/SR;u=np.clip(t/d,0,1);f=f0*(f1/f0)**(u**.7);ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.clip(t/.0015,0,1)*np.exp(-t/(d*.42));s+=.18*np.sin(2*ph)*np.exp(-t/(d*.25))
    c=band(int(.004*SR),900,5000)*dec(int(.004*SR),.001);s[:len(c)]+=.35*c;return norm(s)
def cutwhoosh(d=.34,lo=350,hi=3800):
    """short edit whoosh, loudest at 55 percent of its length (put that on the cut)"""
    n=int(d*SR);hop=128;w=1024;y=rng.standard_normal(n+w);o=np.zeros(n+w);win=np.hanning(w)
    for i in range(0,n,hop):
        p=i/n;fc=lo*(hi/lo)**(np.sin(np.pi*min(1,p*.95))**1.2);X=np.fft.rfft(y[i:i+w]*win);f=np.fft.rfftfreq(w,1/SR)
        o[i:i+w]+=np.fft.irfft(X*np.exp(-.5*(np.log(np.maximum(f,1)/fc)/.55)**2),w)*win
    s=norm(o[:n]);u=np.arange(n)/n;e=np.where(u<.55,(u/.55)**2.2,((1-u)/.45)**1.5);return norm(s*e)
# ---------- original music bed (own composition, no samples) ----------
mid=lambda m:440*2**((m-69)/12)
def marimba(m,vel=1,d=.9):
    f=mid(m);n=int(d*SR);t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t)*np.exp(-t/.30)+.32*vel*np.sin(2*np.pi*3.98*f*t+.4)*np.exp(-t/.07)+.10*vel*np.sin(2*np.pi*9.6*f*t)*np.exp(-t/.018)
    return s*np.clip(t/.002,0,1)*vel
def pizz(m,vel=1,d=.6):
    f=mid(m);N=max(2,int(SR/f-.5));n=int(d*SR);x=np.zeros(n);b=np.random.default_rng(m*7+int(vel*10)).standard_normal(N);x[:N]=np.convolve(b,np.ones(5)/5,'same')
    a=np.zeros(N+2);a[0]=1;a[N]=-.5*.986;a[N+1]=-.5*.986;y=lfilter([1],a,x);t=np.arange(n)/SR;return norm(y)*np.exp(-t/.17)*vel
def bass(m,d=.42,vel=1):
    f=mid(m);n=int((d+.05)*SR);t=np.arange(n)/SR;s=np.tanh(1.4*(np.sin(2*np.pi*f*t)+.28*np.sin(4*np.pi*f*t)));return s*np.clip(t/.006,0,1)*np.clip((d+.05-t)/.09,0,1)*np.exp(-t/.5)*vel
def music(total,bpm=104,breaks=(),end=None,seed=3):
    """light curious loop: Am F C G, marimba + pizzicato, soft bass and shaker. breaks=[(t0,t1)] silences; returns stereo"""
    r=np.random.default_rng(seed);st=60/bpm/2;L=np.zeros(int((total+3)*SR));Rr=np.zeros_like(L);dry=np.zeros_like(L)
    CH=[(57,60,64,69),(53,57,60,65),(55,60,64,67),(55,59,62,67)];BS=[45,41,48,43];end=end or total
    def add(s,t,g,pan=0):
        i=int(t*SR);j=min(len(L),i+len(s))
        if i<0 or j<=i:return
        L[i:j]+=s[:j-i]*g*np.cos((pan+1)*np.pi/4);Rr[i:j]+=s[:j-i]*g*np.sin((pan+1)*np.pi/4)
    k=0;nb=[60,None,64,67,None,64,72,None]
    while k*st<end-.05:
        t=k*st;b=k//8;q=k%8;c=CH[b%4];t+=r.uniform(-.004,.004) if k else 0
        if any(a-.02<=t<z for a,z in breaks):k+=1;continue
        v=[1,.55,.8,.5,.72,.6,.86,.45][q]*r.uniform(.9,1.05);ix=[0,2,3,2,1,2,3,1][q]
        if not(q in(1,5) and b%2==0): add(marimba(c[ix]+12*(b%8>=4 and q in(2,6)),v),t,.55,-.28 if q%2 else .22)
        if q in(0,3,6): add(pizz(c[[0,0,0,2,0,0,1][q]]+12,.8),t,.34,.4 if q==3 else -.4)
        if q in(0,3,6): add(bass(BS[b%4],[.5,0,0,.3,0,0,.28][q],[1,0,0,.7,0,0,.8][q]),t,.62)
        n=int(.05*SR);sh=band(n,5500,12000)*dec(n,.012 if q%2 else .008);add(sh,t,(.10 if q%2 else .05),.15)
        if q in(0,4):
            n=int(.16*SR);tt=np.arange(n)/SR;add(np.sin(2*np.pi*(52*tt+3.2*(1-np.exp(-tt/.02))))*np.exp(-tt/.055),t,.5)
        if q in(2,6): add(ring([(820,.6),(1710,.4)],.06,.012),t,.10,.1)
        k+=1
    n=int(1.1*SR);tt=np.arange(n)/SR;rr=np.random.default_rng(5);out2=[]
    for ch in(L,Rr):
        ir=rr.standard_normal(n)*np.exp(-tt/.22)*np.clip(tt/.012,0,1);ir=sosfilt(butter(2,[250,5000],'band',fs=SR,output='sos'),ir);ir/=np.sqrt((ir**2).sum())
        out2.append(ch+.20*fftconvolve(ch,ir)[:len(ch)])
    y=np.stack(out2,1);sos=butter(2,70,'high',fs=SR,output='sos');y=sosfilt(sos,y,axis=0)
    dip=sosfiltfilt(butter(1,[1900,4300],'band',fs=SR,output='sos'),y,axis=0);y=y-.38*dip
    y=y[:int(total*SR)];f=np.ones(len(y));m=int(.9*SR);f[-m:]=np.linspace(1,0,m)**1.3
    for a,z in breaks:
        i,j=int((a-.03)*SR),int(a*SR);f[i:j]*=np.linspace(1,0,j-i);f[j:int(z*SR)]*=0
    return y*f[:,None]


# ================= the set =================
def save(name,y,peak=.89):
    y=np.asarray(y)/(np.abs(y).max()+1e-9)*peak;p=Path(__file__).resolve().parent/(name+'.wav')
    with wave.open(str(p),'wb') as w:w.setnchannels(1 if y.ndim==1 else 2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype('<i2').tobytes())
    print(name,round(len(y)/SR,2),'s')
def loop(y,x=.25):
    """make the end run into the start without a click"""
    k=int(x*SR);r=np.linspace(0,1,k);r=r[:,None] if y.ndim>1 else r;h=y[:-k].copy();h[:k]=h[:k]*np.sqrt(r)+y[-k:]*np.sqrt(1-r);return h
def bed(lo,hi,d=4.25,bub=0,rate=10):
    begin(d);flow(0,d,lo,hi,0,.001,.001)
    if bub:bubbles(0,d-.1,rate,bub)
    return loop(out[:int(d*SR)])
def main():
    save('whoosh_1',cutwhoosh(.34,350,3800));save('whoosh_2',cutwhoosh(.28,500,5200));save('whoosh_big',cutwhoosh(.42,240,2600));save('whoosh_slow',whoosh(.85,240,1500))
    for i in range(3):save(f'pop_{i+1}',pop(330*(1+.06*i),1050*(1+.06*i)))
    s=np.zeros(int(.4*SR))
    for x,at,g in((sharp_click(),0,-1),(clack(True),0,-10),(thud(75,.2),.005,-12)):i=int(at*SR);s[i:i+len(x)]+=x*10**(g/20)
    save('click_loud',s);save('click_soft',norm(np.pad(click(.012,1500,5200),(0,int(.05*SR)))));save('tick',norm(np.pad(click(.01,3000,8000),(0,int(.04*SR)))));save('clack',clack());save('thud',np.pad(thud(75,.22),(0,480)))
    save('bloop',blip(260,.18));save('ring',ring([(520,.6),(790,.4),(1230,.25)],.6,.16));save('ping',ring([(3900,.5),(5600,.3)],.2,.04))
    n=int(.95*SR);t=np.arange(n)/SR;f0=160+150*(t/.95)**1.5;save('creak',np.sin(2*np.pi*np.cumsum(f0)/SR)*(.6+.4*np.sign(np.sin(2*np.pi*23*t)))*np.sin(np.pi*t/.95)*.6+band(n,300,1200)*.4*np.sin(np.pi*t/.95))
    n=int(1.0*SR);t=np.arange(n)/SR;y=np.random.default_rng(4).standard_normal(n+2048);o=np.zeros(n+2048);w=np.hanning(1024);f=np.fft.rfftfreq(1024,1/SR)
    for i in range(0,n,256):fc=300*5**((i/n)**1.2);o[i:i+1024]+=np.fft.irfft(np.fft.rfft(y[i:i+1024]*w)*np.exp(-.5*(np.log(np.maximum(f,1)/fc)/.16)**2),1024)*w
    save('riser',norm(o[:n])*(.35+.65*t**1.5)*np.clip(t/.01,0,1)*np.clip((1-t)/.006,0,1))
    save('liquid_loop',bed(180,1600,bub=-14,rate=14));save('air_loop',bed(2500,7000));save('bubbles_loop',(begin(4.25),bubbles(0,4.15,14,0),loop(out[:int(4.25*SR)]))[2]);save('hum_loop',bed(90,420))
    # music: own composition, 112 bpm, 16 bars = 34.3 s, runs into itself
    d=16*8*60/112/2;m=music(d*2+1,bpm=112);a=int(d*SR);save('music_loop',m[a:2*a])
if __name__=='__main__':main()
