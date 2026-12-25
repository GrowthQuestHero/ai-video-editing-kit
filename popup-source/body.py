# smooth 3D gym figure: joints -> signed distance body -> mesh + colours (numpy only)
import numpy as np
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,np.float64)
def nrm(v):return v/(np.linalg.norm(v)+1e-9)
def frame(yaw=0,pitch=0,roll=0):            # degrees. yaw 0 = looks at the camera (-Y), 90 = looks to the right (+X). returns right, forward, up
    y,p,r=np.radians([yaw,pitch,roll]);f=V(np.sin(y),-np.cos(y),0);u=V(0,0,1);R=np.cross(f,u)
    u2=u*np.cos(p)+f*np.sin(p);f2=f*np.cos(p)-u*np.sin(p);u3=u2*np.cos(r)+R*np.sin(r);R2=R*np.cos(r)-u2*np.sin(r);return R2,f2,u3
L_UA,L_FA,L_TH,L_SH=.29,.29,.43,.42
def ik(a,t,l1,l2,pole):
    d=t-a;L=np.linalg.norm(d)
    if L>(l1+l2)*.999:d=d*((l1+l2)*.999/L);t=a+d;L=(l1+l2)*.999
    x=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(0,l1*l1-x*x));e=nrm(d);p=pole-e*np.dot(pole,e);return a+e*x+nrm(p)*h,t
def pose(pelvis,py=0,pp=0,pr=0,cy=None,cp=None,cr=0,hy=0,hp=0,hands=None,poleE=None,feet=None,poleK=None,toe=None):
    """hands/feet: (left,right) world targets, or None. angles in degrees; chest angles are world angles"""
    P=frame(py,pp,pr);C=frame(py if cy is None else cy,pp if cp is None else cp,cr);H=frame((py if cy is None else cy)+hy,(pp if cp is None else cp)+hp,cr)
    c0=np.array(pelvis,float);c1=c0+.17*nrm(P[2]+C[2]);c2=c1+.19*C[2];c3=c2+.13*C[2];nk=c3+.05*C[2];hd=nk+.05*C[2]+.12*H[2]+.015*H[1]
    j=dict(P=P,C=C,H=H,c0=c0,c1=c1,c2=c2,c3=c3,nk=nk,hd=hd)
    for s,sg in (('L',-1),('R',1)):
        k=0 if s=='L' else 1;sh=c3+sg*.185*C[0]-.01*C[2];T=np.array(hands[k],float);el=nrm(T-sh)@C[2];sh=sh+C[2]*.06*max(0,el)
        E,T=ik(sh,T,L_UA,L_FA,np.array(poleE[k],float));hp_=c0+sg*.092*P[0]-.03*P[2];F=np.array(feet[k],float);K,F=ik(hp_,F,L_TH,L_SH,np.array(poleK[k],float))
        j.update({'S'+s:sh,'E'+s:E,'W'+s:T,'H'+s:hp_,'K'+s:K,'A'+s:F,'T'+s:np.array(toe[k] if toe is not None else P[1],float)})
    return j
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def build(j,hl=(),res=.0135,hair=True,abs6=False,shirt=None):
    P,C,H=j['P'],j['C'],j['H'];pts=np.array([j[k] for k in('c0','c1','c2','c3','hd','SL','SR','EL','ER','WL','WR','HL','HR','KL','KR','AL','AR')]);lo=pts.min(0)-.27;hi=pts.max(0)+.27
    ax=[np.arange(lo[i],hi[i],res,dtype=np.float32) for i in range(3)];X,Y,Z=np.meshgrid(*ax,indexing='ij');G=(X,Y,Z)
    def loc(c):return tuple(G[i]-np.float32(c[i]) for i in range(3))
    def ell(c,F,r):
        q=loc(c);a=[(q[0]*np.float32(F[i][0])+q[1]*np.float32(F[i][1])+q[2]*np.float32(F[i][2]))/np.float32(r[i]) for i in range(3)];n=np.sqrt(a[0]**2+a[1]**2+a[2]**2);return (n-1)*np.float32(min(r))
    def cone(a,b,r1,r2):
        q=loc(a);d=b-a;L=d@d;t=np.clip((q[0]*np.float32(d[0])+q[1]*np.float32(d[1])+q[2]*np.float32(d[2]))/np.float32(L),0,1)
        return np.sqrt((q[0]-t*np.float32(d[0]))**2+(q[1]-t*np.float32(d[1]))**2+(q[2]-t*np.float32(d[2]))**2)-(np.float32(r1)+t*np.float32(r2-r1))
    # torso
    D=ell(j['c0']-.01*P[2],P,(.152,.115,.125));D=smin(D,cone(j['c0'],j['c1'],.108,.098),.08);D=smin(D,cone(j['c1'],j['c2'],.098,.112),.08)
    D=smin(D,ell(j['c2']+.02*C[2],C,(.165,.108,.165)),.07);D=smin(D,cone(j['c3']-.10*C[0],j['c3']+.10*C[0],.068,.068),.07)
    for s in(-1,1):
        D=smin(D,ell(j['c2']+.055*C[2]+s*.072*C[0]+.074*C[1],C,(.082,.042,.062)),.025)       # chest
        D=smin(D,ell(j['c2']-.005*C[2]+s*.105*C[0]-.055*C[1],C,(.070,.058,.135)),.035)       # lats
        D=smin(D,ell(j['c0']+s*.070*P[0]-.075*P[1]-.05*P[2],P,(.080,.070,.085)),.035)        # glutes
    if abs6:
        for r_ in range(3):
            for s in(-1,1):D=smin(D,ell(j['c1']+(.095-.075*r_)*C[2]+s*.040*C[0]+.092*C[1],C,(.038,.030,.033)),.008)
    D=smin(D,cone(j['c3']+.0*C[2],j['nk']+.05*C[2],.058,.050),.05)
    HD=ell(j['hd'],H,(.092,.108,.125))
    for s in 'LR':
        sg=-1 if s=='L' else 1;S,E,W=j['S'+s],j['E'+s],j['W'+s];h,K,A,T=j['H'+s],j['K'+s],j['A'+s],j['T'+s]
        D=smin(D,ell(S+.005*C[2],C,(.075,.070,.072)),.05);D=smin(D,cone(S,E,.055,.042),.045);m=S*.45+E*.55;D=smin(D,ell(m,(nrm(E-S),nrm(np.cross(E-S,C[0]+.01)),nrm(np.cross(E-S,np.cross(E-S,C[0]+.01)))),(.095,.054,.054)),.03)
        D=smin(D,cone(E,W,.046,.030),.03);D=smin(D,ell(W+.035*nrm(W-E),(nrm(W-E),)+tuple(np.linalg.svd(nrm(W-E)[None])[2][1:]),(.055,.042,.042)),.02)
        D=smin(D,cone(h,K,.088,.056),.06);D=smin(D,cone(K,A,.054,.034),.03);m=K*.68+A*.32;b=nrm(np.cross(np.cross(A-K,T),A-K));D=smin(D,ell(m-.02*b,(nrm(A-K),b,nrm(np.cross(A-K,b))),(.11,.048,.048)),.03)
        T=nrm(T);D=smin(D,cone(A-.035*T,A+.15*T,.047,.036),.03)
    D=smin(D,HD,.03)
    if hair:
        HR=ell(j['hd']+.034*H[2]-.018*H[1],H,(.103,.113,.108));rng=np.random.default_rng(3)
        for i in range(26):
            a=rng.uniform(0,2*np.pi);e=rng.uniform(.15,1.45);d=np.cos(e)*np.cos(a)*H[0]+np.cos(e)*np.sin(a)*H[1]+np.sin(e)*H[2]
            if d@H[1]>.55 and e<.8:continue
            HR=np.minimum(HR,ell(j['hd']+.045*H[2]-.014*H[1]+d*V(.095,.095,.095),H,(.036,.036,.034)))
        # keep the face free
        q=loc(j['hd']);fr=q[0]*np.float32(H[1][0])+q[1]*np.float32(H[1][1])+q[2]*np.float32(H[1][2]);up=q[0]*np.float32(H[2][0])+q[1]*np.float32(H[2][1])+q[2]*np.float32(H[2][2])
        HR=np.maximum(HR,np.minimum(fr-.035,-(up-.045)));D=np.minimum(D,HR)
    v,f,n,_=marching_cubes(D,0,spacing=(res,)*3);v=v+lo
    # colours at the vertices
    def pell(c,F,r):q=v-c;a=np.stack([(q@F[i])/r[i] for i in range(3)],1);return np.linalg.norm(a,axis=1)
    def seg(a,b):d=b-a;t=np.clip(((v-a)@d)/(d@d),0,1);return np.linalg.norm(v-a-t[:,None]*d,axis=1),t
    col=np.tile(np.float32([.72,.72,.75]),(len(v),1));glow=np.zeros(len(v),np.float32)
    if shirt is not None:
        dA=np.full(len(v),9.);tA=np.zeros(len(v))
        for s in 'LR':
            d,t=seg(j['S'+s],j['E'+s]);d2,_=seg(j['E'+s],j['W'+s]);m_=d<dA;dA[m_]=d[m_];tA[m_]=t[m_];tA[(d2<.062)&(d2<d)]=1.;dA=np.minimum(dA,d2)
        q_=v-j['c1'];up=q_@C[2];rx=np.abs(q_@C[0]);sh=(up>-.12)&(((v-j['nk'])@C[2])<.012)&(rx<.215)&~((dA<.066)&(tA>.55));sh|=(dA<.092)&(tA<.56)&(((v-j['nk'])@C[2])<.25)&(np.linalg.norm(v-j['hd'],axis=1)>.16)
        col[sh]=shirt
    # shorts
    u=(v-j['c0'])@P[2];d0=np.linalg.norm(v-j['c0'],axis=1);so=(d0<.235)&(u<.075)
    for s in 'LR':d,t=seg(j['H'+s],j['K'+s]);so|=(d<.115)&(t<.56)&(d0<.42)
    for s in 'LR':
        for q in(seg(j['S'+s],j['E'+s]),seg(j['E'+s],j['W'+s])):so&=~(q[0]<.066)
        so&=~((np.linalg.norm(v-j['W'+s],axis=1)<.10))
    col[so]=(.035,.035,.045)
    for s in 'LR':
        T=nrm(j['T'+s]);A=j['A'+s];d,t=seg(A-.035*T,A+.15*T);ank=(v-A)@nrm(j['K'+s]-A);m=(d<.066)&(ank<.035);col[m]=(.035,.035,.045);sole=m&(ank<-.026);col[sole]=(.85,.85,.87)
    if hair:
        q=v-j['hd'];fr=q@H[1];up=q@H[2];d=np.linalg.norm(q,axis=1);col[(d<.24)&((v-j['nk'])@C[2]>.03)&((up>.052)|((fr<-.02)&(up>-.03)))&(d>.088)]=(.030,.022,.020)
    hf=hl(j) if callable(hl) else hl
    for c,F,r in hf:
        w=np.clip((1.18-pell(c,F,r))/.30,0,1);w=w*w*(3-2*w);glow=np.maximum(glow,w.astype(np.float32))
    glow[so]*=.0
    return v.astype(np.float32),f[:,::-1].astype(np.int32),col,glow
# muscles
def ABS(j):C=j['C'];return [(j['c1']+.025*C[2]+.085*C[1],C,(.088,.060,.150))]
def SIX(j):C=j['C'];return [(j['c1']+(.098-.078*r_)*C[2]+s*.043*C[0]+.098*C[1],C,(.031,.05,.027)) for r_ in range(3) for s in(-1,1)]+[(j['c1']+.03*C[2]+s*.118*C[0]+.055*C[1],C,(.022,.05,.075)) for s in(-1,1)]
def OBL(j):C=j['C'];return ABS(j)+[(j['c1']+.01*C[2]+s*.095*C[0]+.03*C[1],C,(.045,.080,.095)) for s in(-1,1)]
def LATS(j):C=j['C'];return [(j['c2']-.01*C[2]+s*.105*C[0]-.075*C[1],C,(.085,.062,.150)) for s in(-1,1)]
def BACK(j):C=j['C'];return LATS(j)+[(j['c2']+.06*C[2]-.09*C[1],C,(.075,.060,.120))]
def CHEST(j):C=j['C'];return [(j['c2']+.055*C[2]+s*.075*C[0]+.085*C[1],C,(.092,.060,.072)) for s in(-1,1)]
def BIC(j):return [(j['S'+s]*.45+j['E'+s]*.55,(nrm(j['E'+s]-j['S'+s]),)+tuple(np.linalg.svd(nrm(j['E'+s]-j['S'+s])[None])[2][1:]),(.095,.066,.066)) for s in 'LR']
def LEGS(j):return [(j['H'+s]*.42+j['K'+s]*.58,(nrm(j['K'+s]-j['H'+s]),)+tuple(np.linalg.svd(nrm(j['K'+s]-j['H'+s])[None])[2][1:]),(.16,.10,.10)) for s in 'LR']+[(j['K'+s]*.68+j['A'+s]*.32,(nrm(j['A'+s]-j['K'+s]),)+tuple(np.linalg.svd(nrm(j['A'+s]-j['K'+s])[None])[2][1:]),(.13,.07,.07)) for s in 'LR']
