"""Sound of the pressure cooker Short. Whistle, clink and hiss are calculated here (no samples). Music: the kit's own loop, silent from FULL until the whistle ends."""
import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys,json,shutil;sys.path[:0]=[KIT+'/5_sounds',KIT+'/engine']
import numpy as np,mix as mixer
from pathlib import Path
import voice as v
EP=Path(__file__).resolve().parent;SR=48000;TL=json.loads((EP/'timeline.json').read_text());M=TL['moments'];st={n:t for t,n in TL['shots']};end=TL['end'];rng=np.random.default_rng(5)
nrm=lambda x:x/(np.abs(x).max()+1e-9)
def band(n,lo,hi,sl=.18):
    X=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);return nrm(np.fft.irfft(X*np.clip(np.minimum((f-lo)/(sl*lo),(hi-f)/(sl*hi)),0,1),n))
def smooth(n,rate): k=int(n/SR*rate)+4;return np.interp(np.arange(n)/SR*rate,np.arange(k),rng.standard_normal(k))
def whistle(d,att=.05,rel=.10):
    """cooker whistle: a shrill, breathy tone that slides up as the steam starts, its overtones, a hard hiss, and the rattle of the wobbling weight"""
    n=int(d*SR);t=np.arange(n)/SR;up=1-np.exp(-t/.045);down=np.clip((d-t)/rel,0,1)
    f0=2050*(.70+.30*up)*(1+.010*np.sin(2*np.pi*23*t)+.007*smooth(n,60))*(.90+.10*down);ph=2*np.pi*np.cumsum(f0)/SR;br=1+.35*smooth(n,180)
    tone=np.sin(ph)*br+.42*np.sin(2*ph+.6)*br+.16*np.sin(3*ph)+.30*np.sin(ph*1.337+.9)*(1+.5*smooth(n,90))
    # breath around the tone: noise ring-modulated by it, so tone and steam sound like one thing
    nb=band(n,20,420);ring=nb*np.sin(ph)+.5*band(n,20,600)*np.sin(2*ph);hiss=band(n,2600,13500);low=band(n,350,1500)
    rat=1-.30*(.5+.5*np.sin(2*np.pi*23*t+1.2*np.sin(2*np.pi*3.1*t)))**3
    y=(.60*nrm(tone)+.95*nrm(ring)+.62*hiss+.22*low)*rat;return nrm(y*np.clip(t/att,0,1)**.6*down**.8)
def metal(parts,d,knock=.3):
    n=int(d*SR);t=np.arange(n)/SR;y=sum(a*np.sin(2*np.pi*f*t+i)*np.exp(-t/tau) for i,(f,a,tau) in enumerate(parts));k=int(.006*SR);y[:k]+=band(k,2500,11000)*np.exp(-np.arange(k)/SR/.0012);return nrm(y+knock*np.sin(2*np.pi*190*t)*np.exp(-t/.02))
def hiss(d,f=lambda u:1): n=int(d*SR);u=np.arange(n)/n;y=band(n,1800,12000)+.35*band(n,500,1800);return nrm(y*f(u))
S={'siti':whistle(1.0),'siti0':None,'clink':metal([(2870,.8,.055),(4390,.55,.040),(6710,.35,.028),(1510,.35,.05)],.34),'clink2':np.concatenate([metal([(2870,.8,.05),(4390,.5,.035),(6710,.3,.02)],.075),.45*metal([(2990,.8,.05),(4510,.5,.035)],.055),.2*metal([(2940,.8,.06),(4430,.5,.04)],.25)]),
 'fade':hiss(1.0,lambda u:(1-u)**1.6*np.clip(u/.02,0,1)),'jet':hiss(1.1,lambda u:np.clip(u/.02,0,1)*(1-u)**.9),'swipe':hiss(.17,lambda u:np.sin(np.pi*u)**1.5)}
# frame 1: full whistle for .14 s, then it drops under the voice and dies away by the end of shot 1
w=whistle(1.7,.012,.7);t=np.arange(len(w))/SR;S['siti0']=w*np.interp(t,[0,.12,.24,1.2,1.7],[1,1,.20,.15,0])
# the last .45 s breathe in towards frame 1 (loop)
n=int(.45*SR);S['lead']=hiss(.45,lambda u:u**2.2)
for k,y in S.items(): v.wav_write(EP/'snd'/f'{k}.wav',nrm(y)*.89 if k!='siti0' else y*.89,SR)
m,_=v.wav_read(mixer.HERE/'music_loop.wav');N=int(round(end*SR));m=np.resize(m,(N,2)) if m.ndim>1 else np.repeat(np.resize(m,N)[:,None],2,1);m=m.copy();T=np.arange(N)/SR
a,b=M['FULL'],M['wend'];m*=np.interp(T,[0,a-.04,a,b,b+.03,end],[1,1,0,0,1,1])[:,None];v.wav_write(EP/'snd/music.wav',m,SR)
old=mixer.snd;mixer.snd=lambda k:(v.wav_read(EP/'snd'/f'{k}.wav')[0]/.89) if (EP/'snd'/f'{k}.wav').exists() else old(k)
X=[['siti0',0,None,-5],['jet',st['jump'],None,-19],['pop_1',st['plate']+.65,None,-14],['clink',st['plate']+.62,None,-20],['thud',M['X'],None,-2],['whoosh_big',M['X']-.20,None,-9],
 ['whoosh_slow',st['open']-.02,None,-12],['bubbles_loop',st['open']+.1,st['exit'],-17],['liquid_loop',st['open']+.1,st['exit'],-25],['ping',M['ring']-.03,None,-16],['riser',st['push']+.05,None,-15],
 ['air_loop',st['exit'],st['plug'],-31],['clink2',M['plug'],None,-6],['bubbles_loop',st['full'],st['pin'],-19],['riser',st['pin']+.0,None,-13],['air_loop',st['pin'],M['FULL'],-24],['ring',M['FULL'],None,-9],['thud',M['FULL'],None,-8],
 ['siti',st['whistle'],None,-1.0],['fade',M['wend']-.04,None,-13],['clink',M['clink'],None,-3],['bubbles_loop',st['two'],st['point'],-20],['pop_2',M['t95'],None,-11],['pop_3',M['t120'],None,-8],['bloop',M['soft']-.02,None,-9],
 ['pop_1',M['kp'],None,-10],['swipe',M['cross']-.05,None,-6],['thud',M['pf'],None,-5],['ping',M['pf'],None,-10],['lead',end-.45,None,-11]]
cuts=[c for c in TL['shots'] if c[1] not in ('ring','two95','cross','siti','whistle','pin','loop')]
def mix(voice=EP/'voice_cut/voice48.wav',out=EP/'mix.wav',lufs=-25.5): return mixer.mix(voice,dict(TL,shots=cuts),out,X,{'open','hole','thin'},'music',music_lufs=lufs,tmp=EP)
if __name__=='__main__':
    print(mix());import subprocess,re
    o=subprocess.run(['ffmpeg','-hide_banner','-i',str(EP/'mix.wav'),'-af','ebur128=metadata=1,ametadata=print:key=lavfi.r128.M:file=-','-f','null','-'],capture_output=True,text=True).stdout
    L=[(float(a),float(b)) for a,b in re.findall(r'pts_time:([\d.]+)\n.*?M=(-?[\d.]+)',o)];top=sorted(L,key=lambda x:-x[1])[:5];print('loudest moments',top);print('voice alone', end=' ');print(v.ff and mixer.measure(EP/'voice_clean.wav'))
