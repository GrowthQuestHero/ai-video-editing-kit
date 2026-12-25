#!/usr/bin/env python3
"""Put a new voice (and face bubble) on an already edited video. See HOW_TO.md. Built from WORK/2026-12-18_fullgym-revoice."""
import argparse,difflib,glob,json,os,re,shutil,subprocess,sys,unicodedata
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import sound; from sound import FF,SR,dec,lufs,clean_raw,mix
FONT=os.path.join(os.path.dirname(HERE),"graphics","fonts","Inter-Black.otf")
DROP=os.path.join(os.path.dirname(HERE),"work"); GAP=.14; YEL=(255,212,0)
def die(m): print("STOP:",m); sys.exit(2)
def run(*a): subprocess.run([FF,"-v","error","-y",*map(str,a)],check=True)
def probe(p):
    j=json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",p],capture_output=True,text=True).stdout or "{}")
    v=[s for s in j.get("streams",[]) if s["codec_type"]=="video" and not s.get("disposition",{}).get("attached_pic")]; au=any(s["codec_type"]=="audio" for s in j.get("streams",[]))
    if not j.get("format"): die("can't read "+p)
    rot=0
    for d in (v[0].get("side_data_list") or []) if v else []: rot=int(d.get("rotation",0)) if "rotation" in d else rot
    return dict(dur=float(j["format"]["duration"]),w=v[0]["width"] if v else 0,h=v[0]["height"] if v else 0,rot=rot,audio=au,video=bool(v))
def look(files):
    n=max(1,-(-len(files)//4)); k=[files[i:i+n] for i in range(0,len(files),n)]
    with ThreadPoolExecutor(4) as e: r="".join(e.map(lambda c:subprocess.run([HERE+"/look",*c],capture_output=True,text=True).stdout,k))
    return {l.split("\t")[0]:l.split("\t")[1:] for l in r.splitlines() if "\t" in l}
def frames(src,fps,tag,tmp,vf="",pre=()):
    d=f"{tmp}/{tag}"; shutil.rmtree(d,ignore_errors=True); os.makedirs(d); run(*pre,"-i",src,"-vf",f"fps={fps}{vf},scale=960:-2","-q:v",4,d+"/%05d.jpg"); return sorted(glob.glob(d+"/*.jpg"))
# ---------- script and takes ----------
def read_script(p):
    L=[]
    for l in open(p,encoding="utf8"):
        l=l.strip().strip("`"); m=re.match(r"^(?:[-*]\s*)?(?:(\d+)[.)]?\s+)?(?:\[([^\]]+)\]\s*)?(.+)$",l)
        if not m or l.startswith(("#",">","|","---")) or not(m[1] or m[2]): continue
        L.append((len(L)+1,(m[2] or "").strip().upper(),m[3].replace("*","").strip('" ')))
    if not L: die("no lines in the script. Each line needs a number or a [SECTION], like: 1 [OPEN] Sunday ho.")
    return L
def norm(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower(); s=re.sub(r"[^a-z0-9%]","",s)
    for a,b in (("aa","a"),("ee","i"),("oo","u"),("chh","ch"),("sh","s"),("ph","f"),("bh","b"),("dh","d"),("th","t"),("kh","k"),("gh","g"),("v","b"),("w","b"),("z","j"),("g","k"),("p","b"),("d","t"),("y","i")): s=s.replace(a,b)
    return s
sim=lambda a,b: difflib.SequenceMatcher(None,a,b,False).ratio() if a and b else 0
def match(L,W):
    """align script words with heard words, in order; a later take wins when equally good.
    returns per line (share of the line heard, first word, last word+1, {heard word: script word})"""
    wn=[norm(w[2]) for w in W]; N=len(W); fr={}
    for _,_,t in L:
        for x in t.split(): fr[norm(x)]=fr.get(norm(x),0)+1
    gap=[0]+[max(0,W[j][0]-W[j-1][1]) for j in range(1,N)]; cost=[.03+.12*max(0,g-1.5) for g in gap]; E=[0.]*(N+1); B=[]
    for n,s_,t in L:
        T=[norm(x) for x in t.split()]; K=len(T); F=[[None]*(N+1) for _ in range(2*K+2)]; bp={}
        wt=[min(1,len(x)/6)/fr[x]**.5 if x else 0 for x in T]
        for j in range(N+1): F[0][j]=E[j]
        for k in range(1,K+1):
            F[2*k]=F[0]
        I=-1e9; G=[[I]*(N+1) for _ in range(K+1)]
        for k in range(1,K+1):
            for j in range(1,N+1):
                c=G[k-1][j]; q=("k",k-1,j)
                v=G[k][j-1]-cost[j-1]
                if v>c: c=v;q=("w",k,j-1)
                z=sim(T[k-1],wn[j-1]) if T[k-1] and wn[j-1] and T[k-1][0]==wn[j-1][0] or len(T[k-1])>4 else 0
                if z>=.6:
                    g=wt[k-1]*z*z+.25*j/N*wt[k-1]
                    if E[j-1]+g>c: c=E[j-1]+g;q=("start",0,j-1)
                    v=G[k-1][j-1]-cost[j-1]+g
                    if v>c: c=v;q=("m",k-1,j-1)
                G[k][j]=c; bp[k,j]=q
        X=E[:]; fromj=[None]*(N+1)
        for j in range(1,N+1):
            if G[K][j]>X[j]: X[j]=G[K][j]; fromj[j]=j
            if X[j-1]>X[j]: X[j]=X[j-1]; fromj[j]=fromj[j-1] if fromj[j-1] else -(j-1)
        B.append((bp,fromj,K,wt)); E=X
    j=N; out=[None]*len(L)
    for n in range(len(L)-1,-1,-1):
        bp,fj,K,wt=B[n]
        while fj[j] is not None and fj[j]<=0 and -fj[j]!=j: j=-fj[j]
        if not fj[j]: continue
        j=fj[j]; k=K; M={}
        while True:
            w,k2,j2=bp[k,j]
            if w in("m","start"): M[j-1]=k-1
            k,j=k2,j2
            if w=="start": break
        out[n]=[sum(wt[q] for q in M.values())/max(.01,sum(wt)),min(M),max(M)+1,M]
    # whole phrases from the first matched word up to the next line; a phrase he says again later is a retake, so the later one stays
    full=lambda x:"".join(wn[j] for j in x)
    def again(a,b):
        A,B=full(a),full(b)
        if len(A)<5 or len(B)<4: return False
        k=min(len(A),len(B)); return sim(A[:k],B[:k])>=.6 or (len(A)>=9 and max(sim(A,B[i:i+len(A)]) for i in range(0,max(1,len(B)-len(A)+1),2))>=.66)
    for n,m in enumerate(out):
        if not m: continue
        lo=max([o[2] for o in out[:n] if o] or [0]); hi=min([o[1] for o in out[n+1:] if o] or [N])
        while m[1]>lo and gap[m[1]]<.45: m[1]-=1
        while hi<N and hi>m[2] and gap[hi]<.45: hi-=1
        ph=[[m[1]]]
        for j in range(m[1]+1,hi):
            if gap[j]>=.45: ph.append([])
            ph[-1].append(j)
        nxt=[[]]; z=next((o for o in out[n+1:] if o),None)
        for j in range(hi,min(N,z[2]+1) if z else hi):
            if nxt[-1] and gap[j]>=.45: nxt.append([])
            nxt[-1].append(j)
        hit=lambda p:any(x in m[3] for x in p); last=max(i for i,p in enumerate(ph) if hit(p)); keep=[]
        for i,p in enumerate(ph):
            if any(again(p,q) for q in ph[i+1:]): continue                         # said again later
            old=any(again(q,p) for q in ph[:i])
            if not hit(p) and not old and (len(p)<4 or np.mean([W[j][3] for j in p])<.3): continue   # noise or an aside
            if i>last and not hit(p) and any(again(p,q) for q in nxt): continue     # an early try of the next line
            if i>last and not old and W[p[0]][0]-W[ph[i-1][-1]][1]>9: continue
            keep.append(p)
        keep=keep or [ph[last]]; m[1]=keep[0][0]; m[2]=keep[-1][-1]+1; ks={j for p in keep for j in p}; m[3]={j:k for j,k in m[3].items() if j in ks}
        m.append([j for j in range(m[1],m[2]) if j not in ks])
    return out
FORCED={}
def force(take,M,W):
    for z in (take or "").split(","):
        if not z: continue
        n,r=z.split("="); FORCED[int(n)]=[tuple(map(float,q.split("-"))) for q in r.split("+")]; js=[j for j,w in enumerate(W) if any(x-.1<=(w[0]+w[1])/2<=y+.1 for x,y in FORCED[int(n)])]
        if not js: die(f"--take {z}: nothing heard there")
        M[int(n)-1]=[1.,js[0],js[-1]+1,{},[j for j in range(js[0],js[-1]) if j not in js]]
def pieces_of(a,b,db,thr,snap=True):
    """speech pieces between a and b (pauses over 0.3 s removed), edges snapped to quiet"""
    q=lambda t:db[min(len(db)-1,max(0,int(t*50)))]
    for _ in range(18):
        if snap and q(a)>thr: a-=.02
    for _ in range(22):
        if snap and q(b)>thr: b+=.02
    o=[];s=None;i0,i1=int(a*50),int(b*50)
    for i in range(i0,i1+1):
        l=i<i1 and db[min(i,len(db)-1)]>thr
        if l and s is None:s=i
        if not l and s is not None:
            if o and s/50-o[-1][1]<.3:o[-1][1]=i/50
            else:o.append([s/50,i/50])
            s=None
    o=[p for p in o if p[1]-p[0]>.1] or [[a,b]]
    return [[round(max(0,p-.04),2),round(r+.06,2)] for p,r in o]
def caption_words(text,W,m,unc,n):
    """spoken words; script spelling where it is the same word or where the sound was too unclear to read"""
    T=text.split(); js=[j for j in range(m[1],m[2]) if j not in m[4]]; M=m[3]; o=[]; run_=[]; lastk=-1; odd=[]; 
    def flush(nextk):
        nonlocal run_
        miss=T[lastk+1:nextk]
        if run_:
            p=np.mean([W[j][3] for j in run_])
            if miss and p<.65:
                a,b=W[run_[0]][0],W[run_[-1]][1]; o.extend([[a+(b-a)*i/len(miss),a+(b-a)*(i+1)/len(miss),x] for i,x in enumerate(miss)]); odd.append((" ".join(W[j][2] for j in run_)," ".join(miss)))
            else:
                k=[j for j in run_ if W[j][3]>=.45]; o.extend([[W[j][0],W[j][1],W[j][2]] for j in k])
                if any(W[j][3]<.7 and len(W[j][2])>3 for j in run_): odd.append((" ".join(W[j][2] for j in run_)," ".join(W[j][2] for j in k) or "nothing"))
        run_=[]
    for j in js:
        if j in M: flush(M[j]); o.append([W[j][0],W[j][1],T[M[j]]]); lastk=M[j]
        else: run_.append(j)
    flush(len(T))
    if odd: unc.append((n,0,"; ".join(f'heard "{a}", caption says "{b}"' for a,b in odd),""))
    if m[4]: unc.append((n,0,"cut as a false start: "+" ".join(W[j][2] for j in m[4]),""))
    return o or [[W[m[1]][0],W[m[2]-1][1],text]]
# ---------- plan ----------
def make_plan(a,tmp):
    V,F=probe(a.video),probe(a.voice); L=read_script(a.script); unc=[]; notes=[]
    if not F["audio"]: die("the voice file has no sound")
    if a.music=="keep" and not V["audio"]: a.music="none"; notes.append("old video has no sound, so no music")
    W0,H0=(V["h"],V["w"]) if V["rot"]%180 else (V["w"],V["h"]); k=min(1,1920/max(W0,H0)); W,H=int(W0*k/2)*2,int(H0*k/2)*2
    bub=a.bubble=="on" and F["video"]; face=[]; proxy=None
    def jface():
        # the phone's rotation flag can be wrong: try all 4 turns and keep the one where his face is upright
        os.makedirs(tmp+"/PROXIES",exist_ok=True); lt=tmp+"/PROXIES/light.mp4"   # light copy without the rotation tag (4K 120 fps is slow)
        run("-hwaccel","videotoolbox","-display_rotation","0","-i",a.voice,"-an","-vf","fps=30,scale='if(gt(iw,ih),min(1920,iw),-2)':'if(gt(iw,ih),-2,min(1920,ih))'","-c:v","h264_videotoolbox","-b:v","16M",lt); R={"0":"null","90":"transpose=1","180":"hflip,vflip","270":"transpose=2"}; sc={}
        for r,vf in R.items():
            f=frames(lt,.2 if F["dur"]<60 else 8/F["dur"],"face"+r,tmp,","+vf,("-noautorotate",)); d=look(f); v=[[float(x) for x in q.split(",")] for g in d.values() for q in g[0].split(";")[:1] if q]
            sc[r]=sum(1 for q in v if abs(q[4])<35)
        r=max(sc,key=sc.get); p=f"{tmp}/PROXIES/face.mp4"; os.makedirs(tmp+"/PROXIES",exist_ok=True)
        run("-i",lt,"-an","-vf",f"{R[r]},fps=30,scale='if(gt(iw,ih),-2,min(1080,iw))':'if(gt(iw,ih),min(1080,ih),-2)'","-c:v","h264_videotoolbox","-b:v","14M","-metadata:s:v:0","rotate=0",p)
        f=frames(p,1,"face",tmp); d=look(f); pts=[]
        for q in f:
            g=d.get(os.path.basename(q),[""])[0]; c=[[float(x) for x in z.split(",")] for z in g.split(";") if z]
            if c: b=max(c,key=lambda z:z[2]*z[3]); pts.append([int(os.path.basename(q)[:5])-.5,*b[:4]])
        return r,sc,p,pts
    def jear():
        w=tmp+"/voice16.wav"; run("-i",a.voice,"-vn","-af","highpass=f=85","-ac",1,"-ar",16000,w); open(tmp+"/script.txt","w").write(" ".join(t for _,_,t in L))
        key=f"{os.path.getsize(a.voice)} {os.path.getmtime(a.voice)} {os.path.getmtime(a.script)}"; kf=tmp+"/words.key"
        if not(os.path.exists(kf) and open(kf).read()==key and os.path.exists(tmp+"/words.json")):
          r=subprocess.run(["uv","run","--no-project","--with","faster-whisper","python",HERE+"/hear.py",w,tmp+"/script.txt",tmp+"/words.json"],capture_output=True,text=True,cwd=tmp,env={**os.environ})
          if r.returncode: die("transcription failed: "+r.stderr[-400:])
          open(kf,"w").write(key)
        x=dec(["-i",w]); m=len(x)//960; return json.load(open(tmp+"/words.json")),20*np.log10(np.sqrt((x[:m*960].reshape(m,960)**2).mean(1))+1e-9)
    def jcards():
        f=frames(a.video,2,"card",tmp); d=look(f); t=[int(q[:5])/2-.5 for q,g in d.items() if re.search(r"EXERCISE\s*#?\d",g[1].upper())]; o=[]
        for x in sorted(t):
            if o and x-o[-1][1]<=1.1:o[-1][1]=x
            else:o.append([x,x])
        return [[max(0,p-.4),q+.6] for p,q in o if q-p>=.5]
    cards=[[float(x) for x in z.split("-")] for z in a.cards.split(",")] if a.cards else jcards(); words,db=jear()
    if bub: r,sc,proxy,face=jface(); notes.append(f"voice video turned {r} degrees (upright faces per turn: {sc})")
    if bub and len(face)<3: bub=False; notes.append("no clear face found in the voice video: no bubble")
    thr=min(np.percentile(db,10)+12,np.percentile(db,80)-10); M=match(L,words); force(a.take,M,words); P={};C={}
    for (n,s,t),m in zip(L,M):
        if not m: unc.append((n,0,t,"LINE NOT FOUND in the recording, left out")); continue
        q,i,j,_,bad=m; P[n]=[]; r=[]
        for x in [x for x in range(i,j) if x not in bad]:
            if r and x==r[-1][1]+1 and words[x][0]-words[x-1][1]<.6: r[-1][1]=x
            else: r.append([x,x])
        for x,y in r:
            for z in pieces_of(words[x][0],words[y][1],db,thr):
                if P[n] and z[0]<P[n][-1][1]+.05: P[n][-1][1]=max(z[1],P[n][-1][1])
                else: P[n].append(z)
        if n in FORCED: P[n]=[z for x,y in FORCED[n] for z in pieces_of(x,y,db,thr,False)]
        if q<.45: unc.append((n,0,f"only {q:.0%} of the script line was heard clearly, check this take",""))
        C[n]=caption_words(t,words,m,unc,n)
    k_=sorted(P)
    for x,y in zip(k_,k_[1:]):
        if P[x][-1][1]>P[y][0][0]: P[x][-1][1]=P[y][0][0]=round((P[x][-1][1]+P[y][0][0])/2,2)
    lost=len(L)-len(P)
    if lost>len(L)*.25: json.dump(words,open(tmp+"/words.json","w")); die(f"{lost} of {len(L)} script lines were not found in the recording. Check that the script and the voice file belong together.")
    ids=sorted(P); tag={n:s for n,s,_ in L}
    # sections
    order=[]
    for n in ids:
        if tag[n] and tag[n] not in order: order.append(tag[n])
    end=V["dur"]; st={}
    if a.sections:
        for z in a.sections.split(","):
            k_,v_=z.split("="); p=[float(x) for x in v_.split(":")]; st[k_.strip().upper()]=sum(x*60**i for i,x in enumerate(reversed(p)))
        fit=lambda s:next((v for k_,v in st.items() if k_ in s or s in k_),None); how="--sections"
        got={s:fit(s) for s in order}
    else:
        mid=[s for s in order if s not in("OPEN","INTRO","HOOK","OUTRO","END")]
        if cards and len(cards)>=len(mid)>0: got={s:c[0] for s,c in zip(mid,cards)}; how="EXERCISE cards"; 
        else: got={}; how="one block (no cards found, no --sections)"
    sec=[[order[0] if order else "ALL",0.,[]]]
    for n in ids:
        s=tag[n]; v=got.get(s)
        if s in("OUTRO","END") and v is None and got: v=max(sec[-1][1]+1,end-.5)
        if v is not None and v>sec[-1][1]+.01: sec.append([s,v,[]])
        sec[-1][2].append(n)
    # timing: spread, then up to 1.1x, then hold the last picture
    D=lambda n:sum(y-x for x,y in P[n])+GAP*(len(P[n])-1); START={};SP={};holds=[];rep=[];off=0.
    for i,(s,t0,ns) in enumerate(sec):
        t1=sec[i+1][1] if i+1<len(sec) else end; room=t1-t0; pad=.15 if t0==0 else .3; need=sum(D(n) for n in ns)+.22*max(0,len(ns)-1)+pad+.35; sp=1.
        if need>room: sp=min(1.1,(need-.35-pad)/max(.1,room-.35-pad)) if room>1 else 1.; sp=1.1 if sp<=0 else max(1.,sp)
        need=sum(D(n)/sp for n in ns)+.22*max(0,len(ns)-1)+pad+.35; h=max(0,need-room) if ns else 0; h=np.ceil(h*30)/30
        slack=max(0,room+h-need); g=.22+min(1.,slack/max(1,len(ns))); t=t0+off+pad
        for n in ns: START[n]=t; SP[n]=sp; t+=D(n)/sp+g
        if h: holds.append([round((t1 if i+1<len(sec) else end)*30)-2,int(round(h*30))])
        rep.append([s,round(t0+off,2),round(t1+off+h,2),len(ns),round(sp,3),round(float(h),2)]); off+=float(h)
    return dict(video=os.path.abspath(a.video),voice=os.path.abspath(a.voice),proxy=proxy,W=W,H=H,old=round(V["dur"]*30),bubble=bub,face=face,faceWH=None,P={str(n):P[n] for n in ids},C={str(n):C[n] for n in ids},START={str(n):round(START[n],3) for n in ids},SPEED={str(n):SP[n] for n in ids},holds=holds,cards=cards,sections=rep,how=how,unclear=unc,notes=notes,music=a.music,lines=len(L),lost=lost)
# ---------- render ----------
class Stream:
    def __init__(s,args,vf,w,h): s.w,s.h=w,h; s.p=subprocess.Popen([FF,"-v","quiet"]+args+["-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE,bufsize=w*h*6); s.last=None
    def next(s):
        b=s.p.stdout.read(s.w*s.h*3)
        if len(b)==s.w*s.h*3: s.last=np.frombuffer(b,np.uint8).reshape(s.h,s.w,3)
        return s.last
    def close(s): s.p.stdout.close(); s.p.kill(); s.p.wait()
def render(pl,out,tmp):
    W,H=pl["W"],pl["H"]; tall=H>W; u=(W if tall else H)/720; P={int(k):v for k,v in pl["P"].items()}; START={int(k):v for k,v in pl["START"].items()}; SP={int(k):v for k,v in pl["SPEED"].items()}; ids=sorted(P)
    holds=pl["holds"]; TOT=pl["old"]+sum(h for _,h in holds); OMAP=[]; hs=dict((int(k),v) for k,v in holds)
    for f in range(pl["old"]): OMAP+=[f]*(1+hs.get(f,0))
    new=lambda t:t+sum(h for k,h in holds if k<t*30)/30
    dur=lambda n:sum(b-a for a,b in P[n])/SP[n]+GAP*(len(P[n])-1)
    # sound
    raw=clean_raw(pl["voice"]); T=TOT/30; v=np.zeros(int(T*SR)+SR); m=np.zeros_like(v)
    for n in ids:
        t=START[n]; o=np.zeros(int((dur(n)+.4)*SR))
        for a,b in P[n]:
            y=raw[int(a*SR):int(b*SR)].astype(np.float32)
            if SP[n]>1.001: y=np.frombuffer(subprocess.run([FF,"-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",f"atempo={SP[n]}","-f","f32le","-"],input=y.tobytes(),capture_output=True).stdout,np.float32)
            y=y.astype(float).copy(); f=min(len(y)//3,int(.02*SR)); r=np.linspace(0,1,f); y[:f]*=r; y[-f:]*=r[::-1]; k=int((t-START[n])*SR); y=y[:len(o)-k]; o[k:k+len(y)]+=y; t+=(b-a)/SP[n]+GAP
        I=lufs(np.concatenate([o,o]) if len(o)<SR else o)[0]; o*=10**((-15-max(I,-50))/20); k=int(START[n]*SR); o=o[:len(v)-k]; v[k:k+len(o)]+=o; m[max(0,k-int(.12*SR)):k+len(o)]=1
    N=int(T*SR); v,m=v[:N],m[:N]
    if pl["music"]=="none": mus=np.random.default_rng(1).normal(0,1e-5,(N,2))
    else:
        if pl["music"]=="keep":
            mus=dec(["-i",pl["video"],"-vn"],2); x=int(.05*SR)
            for k,h in sorted(holds,reverse=True):
                i=int(k/30*SR); hh=int(h/30*SR); i=min(i,len(mus)); src=mus[max(0,i-hh):i]
                while 0<len(src)<hh: src=np.concatenate([src,src])[:hh]
                src=src.copy(); q=min(x,len(src)//2); r=np.linspace(0,1,q)[:,None]; src[:q]*=r; src[-q:]*=r[::-1]; mus=np.concatenate([mus[:i],src,mus[i:]])
        else: mus=dec(["-stream_loop","-1","-t",str(T+1),"-i",pl["music"],"-vn"],2)
        mus=np.pad(mus,((0,max(0,N-len(mus))),(0,0)))[:N].astype(float); f=int(1.2*SR); mus[-f:]*=np.linspace(1,0,f)[:,None]
    if pl["music"]=="none": g=10**((-14-lufs(v)[0])/20); run_=subprocess.run([FF,"-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af","alimiter=limit=0.80:level=0:attack=3:release=60","-ac","2","-c:a","pcm_s24le",tmp+"/mix.wav"],input=(v*g).astype(np.float32).tobytes(),check=True)
    else: mix(v,m,mus,tmp+"/mix.wav",under=18)
    # face
    B=int((215 if tall else 204)*(u if not tall else W/1080))//2*2; BX=W-int(34*u)-B if pl.get('bubble_right') else int(34*u); BY=(int(H*.75)-B) if tall else int(H*pl['bubble_y']) if pl.get('bubble_y') else H-int(34*u)-B; chunks=[]; vis=[]; cards=[(new(a),new(b)) for a,b in pl["cards"]]
    if pl["bubble"]:
        i=probe(pl["proxy"]); w,h=i["w"],i["h"]; F=np.array(pl["face"])
        for n in ids:
            full=n in(ids[0],ids[-1]); t=START[n]
            for j,(a,b) in enumerate(P[n]):
                d=(b-a)/SP[n]; near=F[np.abs(F[:,0]-(a+b)/2)<=max(1.6,(b-a)/2+.6)]; q=np.median(near if len(near) else F,0); x,y,fw=q[1]*w,q[2]*h,q[3]*w
                if full:
                    z=1.0 if j%2==0 else 1.15; ch=min(h,w*H/W)/z; cw=ch*W/H; ww,hh=W,H; cx=np.clip(x-cw/2,0,w-cw); cy=np.clip(y-.42*ch,0,h-ch)
                else: cw=ch=min(w,h,fw*2.1); ww=hh=B; cx=np.clip(x-cw/2,0,w-cw); cy=np.clip(y+.06*ch-ch/2,0,h-ch)
                l=GAP/2 if j else .1; e=GAP/2 if j<len(P[n])-1 else .12; t_=max(0,t-l); chunks.append((round(t_*30),round((t+d+e)*30),max(0,a-(t-t_)*SP[n]),full,f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(cx)}:{int(cy)},setpts=(PTS-STARTPTS)/{SP[n]},fps=30,scale={ww}:{hh}",n)); t+=d+GAP
            if not full:
                a_,b_=START[n]-.1,START[n]+dur(n)+.12
                if vis and a_-vis[-1][1]<.5: vis[-1][1]=b_
                else: vis.append([a_,b_])
        o=[]
        for a,b in vis:
            s=[[a,b]]
            for c,d in cards: s=[q for p,r in s for q in ([p,min(r,c)],[max(p,d),r]) if q[1]-q[0]>.3]
            o+=s
        vis=o
        for a,b in zip(chunks,chunks[1:]):
            assert b[0]>=a[0]
    ease=lambda t:max([1-(1-max(0,min(1,(t-a)/.22,(b-t)/.16)))**3 for a,b in vis if a<=t<b] or [0])
    rings={}
    def ring(d):
        S=4; m1=Image.new("L",(d*S,d*S)); ImageDraw.Draw(m1).ellipse((0,0,d*S-1,d*S-1),fill=255); m2=Image.new("L",(d*S,d*S)); q=int(5*u)*S; ImageDraw.Draw(m2).ellipse((q,q,d*S-1-q,d*S-1-q),fill=255); return [np.asarray(z.resize((d,d),Image.LANCZOS))/255. for z in(m1,m2)]
    def bubble(fr,img,k):
        d=max(int(16*u)//2*2+8,int(B*k)//2*2)
        if d not in rings: rings[d]=ring(d)
        o,i=rings[d]; im=img if d==B else np.asarray(Image.fromarray(img).resize((d,d))); x=BX+(B-d)//2; y=BY+(B-d)//2; r=fr[y:y+d,x:x+d].astype(float); r=r*(1-o[...,None])+np.array(YEL)*(o-i).clip(0)[...,None]+im*i[...,None]; fr[y:y+d,x:x+d]=r.clip(0,255)
    # captions
    size=int((66 if tall else 46)*(W/1080 if tall else u)); fo=ImageFont.truetype(FONT,size)
    def capimg(ws,key,maxw):
        d=ImageDraw.Draw(Image.new("L",(9,9))); sp=size*.36; wd=[d.textlength(x,font=fo) for x in ws]; ln=[[]]; c=0
        for x,q in zip(ws,wd):
            if ln[-1] and c+q>maxw: ln.append([]); c=0
            ln[-1].append((x,q)); c+=q+sp
        im=Image.new("RGBA",(int(maxw+40*u),int(size*1.18*len(ln)+20))); d=ImageDraw.Draw(im); y=6
        for l in ln:
            x=(im.width-sum(q for _,q in l)-sp*(len(l)-1))/2
            for t,q in l: d.text((x,y),t,font=fo,fill=YEL if t==key else "white",stroke_width=max(3,size//11),stroke_fill="black"); x+=q+sp
            y+=size*1.18
        return np.asarray(im).astype(float)
    caps=[]
    for n in ids:
        def tl(s,n=n):
            t=START[n]
            for a,b in P[n]:
                if s<=b: return t+max(0,s-a)/SP[n]
                t+=(b-a)/SP[n]+GAP
            return t-GAP
        g=[[]]; ws=pl["C"][str(n)]
        for i,(a,b,t) in enumerate(ws):
            if g[-1] and (len(g[-1])>=4 or sum(len(q[2]) for q in g[-1])+len(t)>20 or a-g[-1][-1][1]>.35 or g[-1][-1][2][-1:] in ".,?!"): g.append([])
            g[-1].append((a,b,t))
        for i,q in enumerate(g):
            if not q: continue
            a=tl(q[0][0]); b=tl(g[i+1][0][0]) if i+1<len(g) else START[n]+dur(n)+.12; b=min(b,a+2.6); w=[x[2].upper().strip(",.") if x[2].strip(",.") else x[2].upper() for x in q]; key=next((x for x in w if re.search(r"\d",x)),max(w,key=len))
            caps.append((round(a*30),max(round(b*30),round(a*30)+6),capimg(w,key,int(W*.78 if tall else W*(.78 if n in(ids[0],ids[-1]) else .59))),not pl.get('cap_low') and any(c<b and a<d for c,d in cards)))
    br=f"{max(6,round(W*H*30*.11/1e6))}M"
    e=subprocess.Popen([FF,"-v","error","-n","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-i",tmp+"/mix.wav","-map","0:v","-map","1:a","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","h264_videotoolbox","-b:v",br,"-profile:v","high","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-af","volume=0.5dB,aresample=192000,alimiter=limit=0.72:level=0:attack=3:release=60,aresample=48000","-c:a","aac_at","-b:a","256k","-movflags","+faststart","-frames:v",str(TOT),out],stdin=subprocess.PIPE)
    old=Stream(["-i",pl["video"]],f"fps=30,scale={W}:{H}:in_range=tv,format=rgb24",W,H); oi=-1; cur=cs=face=None
    for f in range(TOT):
        while oi<OMAP[f]: base=old.next(); oi+=1
        c=next((c for c in reversed(chunks) if c[0]<=f<c[1]),None)
        if c is not cur:
            if cs: cs.close()
            cs=Stream(["-ss",f"{c[2]:.4f}","-i",pl["proxy"]],c[4],*((W,H) if c[3] else (B,B))) if c else None; cur=c
        face=cs.next() if cs else None; fr=base.copy()
        if c and face is not None:
            if c[3]: fr=face.copy()
            else:
                k=ease(f/30)
                if k>.02: bubble(fr,face,k)
        for a,b,im,card in caps:
            if a<=f<b:
                h,w=im.shape[:2]; x=(W-w)//2; y=int(H*(.6 if tall else .655 if card else pl.get('cap_y',.885))-h/2); y=min(y,H-h); al=im[...,3:]/255; r=fr[y:y+h,x:x+w]; fr[y:y+h,x:x+w]=r*(1-al)+im[...,:3]*al
        e.stdin.write(fr.tobytes())
    e.stdin.close(); old.close(); cs and cs.close()
    if e.wait(): die("the final video did not encode")
    return TOT
def main():
    p=argparse.ArgumentParser(); p.add_argument("--video"); p.add_argument("--voice"); p.add_argument("--script"); p.add_argument("--out",required=True); p.add_argument("--music",default="keep"); p.add_argument("--sections"); p.add_argument("--cards",help="times in the old video where a label sits bottom-left, bubble hidden: 13-16.6,111-114"); p.add_argument("--plan-only",action="store_true"); p.add_argument("--take",help="force a take, + joins parts: 15=265.2-277.4,6=101-104+110-114.5 (seconds in the voice file)"); p.add_argument("--bubble",default="on",choices=["on","off"]); p.add_argument("--plan",help="edited plan.json: skip listening, only render")
    a=p.parse_args(); a.out=os.path.join(DROP,a.out) if not os.path.isabs(a.out) else a.out; name=re.sub(r"^\d{4}-\d\d-\d\d_","",os.path.basename(a.out.rstrip("/"))); tmp=f"{DROP}/WORK/{os.path.basename(a.out.rstrip('/'))}_revoice"; os.makedirs(tmp,exist_ok=True); os.makedirs(a.out,exist_ok=True)
    if a.plan:
        pl=json.load(open(a.plan))
        if pl["bubble"] and not os.path.exists(pl["proxy"]): die("the face proxy is gone: run the full command again")
    else:
        for q in (a.video,a.voice,a.script)+((a.music,) if a.music not in("keep","none") else ()):
            if not q or not os.path.exists(q): die(f"file not found: {q}")
        pl=make_plan(a,tmp); json.dump(pl,open(tmp+"/plan.json","w"),ensure_ascii=False,indent=1)
        if a.plan_only: print("plan:",tmp+"/plan.json"); return
    i=1
    while os.path.exists(f"{a.out}/{name}_REVOICE_v{i}.mp4"): i+=1
    o=f"{a.out}/{name}_REVOICE_v{i}.mp4"; part=tmp+"/part.mp4"; os.path.exists(part) and os.remove(part); tot=render(pl,part,tmp); os.rename(part,o); q=probe(o); I,pk=lufs(dec(["-i",o,"-vn"],2))
    ok=abs(q["dur"]-tot/30)<.1 and abs(I+14)<.6 and pk<=-1
    s="" if i==1 else f"_v{i}"; mm=lambda t:f"{int(t//60)}:{t%60:04.1f}"
    open(f"{a.out}/QC{s}.txt","w").write(f"{'PASS' if ok else 'CHECK THIS'}\nfile: {os.path.basename(o)}\nlength: {mm(q['dur'])} (old video {mm(pl['old']/30)})\nsize: {q['w']}x{q['h']}, 30 fps\nloudness: {I} LUFS, peak {pk} dB\nmusic: {pl['music']}\nlines: {pl['lines']-pl['lost']} of {pl['lines']} found\nsections from: {pl['how']}\n"+"".join(f"  {x[0]}: {mm(x[1])}-{mm(x[2])}, {x[3]} lines, voice {x[4]}x, last picture held {x[5]} s\n" for x in pl["sections"])+"".join("note: "+x+"\n" for x in pl["notes"])+"not checked: how it looks and sounds. Watch it once.\n")
    open(f"{a.out}/UNCLEAR{s}.md","w").write("# Lines to check\nTimes are in the new video.\n\n"+("".join(f"- line {n}, {mm(pl['START'].get(str(n),0)) if str(n) in pl['START'] else '-'}: {t}{' ('+w+')' if w else ''}\n" for n,_,t,w in pl["unclear"]) or "Nothing unclear.\n"))
    for d in glob.glob(tmp+"/face*")+glob.glob(tmp+"/card"): shutil.rmtree(d,ignore_errors=True)
    if ok: print(f"DONE {o}"); print(open(f"{a.out}/QC{s}.txt").read()); print(len(pl["unclear"]),"lines to check, see UNCLEAR")
    else: print("CHECK",o); print(open(f"{a.out}/QC{s}.txt").read())
if __name__=="__main__": main()
