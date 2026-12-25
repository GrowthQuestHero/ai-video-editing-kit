import subprocess,numpy as np,sys
FF="ffmpeg"; SR=48000
def dec(args,ch=1):
    b=subprocess.run([FF,"-v","error"]+args+["-ac",str(ch),"-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    x=np.frombuffer(b,np.float32).copy(); return x.reshape(-1,ch) if ch>1 else x
def lufs(x):
    ch=1 if x.ndim==1 else x.shape[1]
    r=subprocess.run([FF,"-hide_banner","-f","f32le","-ar",str(SR),"-ac",str(ch),"-i","-","-af","ebur128=peak=true","-f","null","-"],input=x.astype(np.float32).tobytes(),capture_output=True).stderr.decode()
    s=r[r.rindex("Summary"):]; return float(s.split("I:")[1].split()[0]), float(s.split("Peak:")[1].split()[0])
def voice(raw,P,start,total,gap):
    """cleaned, levelled lines placed on the timeline; also returns speaking mask"""
    v=np.zeros(int(total*SR)+SR); m=np.zeros_like(v)
    for n,a in start.items():
        o=[]
        for i,(s,e) in enumerate(P[n]):
            y=raw[int((s-.04)*SR):int((e+.06)*SR)].astype(float).copy(); f=int(.035*SR); r=np.linspace(0,1,f); y[:f]*=r; y[-f:]*=r[::-1]
            o.append((s,e,y))
        line=np.zeros(int((sum(e-s for s,e,_ in o)+gap*(len(o)-1)+.2)*SR)); t=.04
        for s,e,y in o:
            k=int((t-.04)*SR); line[k:k+len(y)]+=y[:len(line)-k]; t+=e-s+gap
        line*=10**((-15-lufs(line)[0])/20)
        k=int((a-.04)*SR); v[k:k+len(line)]+=line; m[int((a-.12)*SR):int((a+t-gap+.15)*SR)]=1
    return v,m
def clean_raw(src):
    return dec(["-i",src,"-vn","-af","highpass=f=85,afftdn=nr=12:nf=-45,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1:g=2,deesser=i=0.3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120"])
def mix(v,m,music,out,full=-16.5,under=18):
    n=min(len(v),len(music)); v,m,music=v[:n],m[:n],music[:n]
    ml=lufs(music)[0]; up=full-ml; down=(-15-under)-ml
    # smooth the mask: 0.25 s down before, 0.6 s back up
    step=480; mm=m[::step]; g=np.empty(len(mm)); c=0.
    for i,x in enumerate(mm):
        look=mm[min(len(mm)-1,i+20)]; tgt=max(x,look); c+= (tgt-c)*(.12 if tgt>c else .035); g[i]=c
    g=np.interp(np.arange(n),np.arange(len(g))*step,g)
    mus=music*(10**((up+(down-up)*g)/20))[:,None]
    x=mus+v[:,None]
    I,_=lufs(x); gain=-14-I
    subprocess.run([FF,"-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-","-af",f"volume={gain:.2f}dB,alimiter=limit=0.80:level=0:attack=3:release=60,aresample={SR}","-c:a","pcm_s24le",out],input=x.astype(np.float32).tobytes(),check=True)
    y=dec(["-i",out],2); print(out,"LUFS/TP",lufs(y),"voice",lufs(v)[0],"music under voice",round(lufs(mus[m>0])[0],1),"music between",round(lufs(mus[m==0])[0],1))
