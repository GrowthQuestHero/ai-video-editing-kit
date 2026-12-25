# the exercises: each returns (list of figures, list of gear parts, camera) for a phase q in 0..1
import numpy as np
from body import *
S=lambda q:q*q*(3-2*q)
mix=lambda a,b,q:a+(b-a)*q
MET=(.60,.61,.65);DRK=(.045,.045,.055);YEL=(.95,.10,.01);PAD=(.07,.07,.085);WHT=(.85,.85,.88)
def cyl(a,b,r,c=MET,m=.75,ro=.32):return ('cyl',np.array(a,float),np.array(b,float),r,c,m,ro)
def box(c,s,col=DRK,rot=(0,0,0),m=.1,ro=.45,bev=.02):return ('box',np.array(c,float),np.array(s,float),col,rot,m,ro,bev)
def sph(c,r,col=MET,m=.75,ro=.3):return ('sph',np.array(c,float),r,col,m,ro)
def disc(c,ax,r,t,col=DRK,m=.2,ro=.4):ax=nrm(np.array(ax,float));c=np.array(c,float);return ('cyl',c-ax*t/2,c+ax*t/2,r,col,m,ro)
def db(c,ax,r=.095,L=.15):                   # dumbbell
    ax=nrm(np.array(ax,float));c=np.array(c,float);o=[cyl(c-ax*L,c+ax*L,.018)]
    for s in(-1,1):o+=[disc(c+s*ax*(L*.80),ax,r,.075,DRK,.2,.35),disc(c+s*ax*(L*.80+.040),ax,r*.72,.012,YEL,.1,.4)]
    return o
def treadmill(q):
    a=2*np.pi*q;z=.19;pel=V(0,0,1.02+.03*np.cos(2*a+.6));f=[];toe=[]
    for k,y in((0,.09),(1,-.09)):
        b=(q+(.5 if k else 0))%1
        if b<.42:u=b/.42;p=V(mix(.34,-.40,u),y,z+.05);t=V(1,0,-.05*(u>.7))
        else:u=(b-.42)/.58;p=V(mix(-.40,.34,S(u)),y,z+.05+.42*np.sin(np.pi*u)**1.0*(1-.35*u));t=V(1,0,-1.1*np.sin(np.pi*min(1,u*1.25)) if u<.8 else .25*(u-.8)/.2)
        f.append(p);toe.append(t)
    h=[]
    for k,y in((0,.235),(1,-.235)):
        s=np.cos(a+(0 if k==0 else np.pi));h.append(V(.16+.24*-s,y*.92,1.23+.10*-s))
    j=pose(pel,py=90,pp=9,cp=11,hp=-9,hands=h,poleE=[V(-1,0,-.4)]*2,feet=f,poleK=[V(1,0,.2)]*2,toe=toe)
    g=[box((0,0,.10),(1.62,.62,.13),DRK),box((0,0,.168),(1.50,.50,.012),(.02,.02,.025)),box((0,-.315,.115),(1.55,.012,.045),YEL),box((-.80,0,.06),(.05,.60,.08),DRK)]
    g+=[cyl((.72,y,.12),(.86,y,1.22),.032,MET) for y in(-.29,.29)]+[box((.86,0,1.28),(.08,.60,.24),DRK,(0,-24,0)),box((.823,0,1.30),(.02,.42,.14),YEL,(0,-24,0))]+[cyl((.86,y,1.17),(.46,y,1.10),.022,MET) for y in(-.29,.29)]
    return [(j,LEGS,{})],g,dict(at=(.06,0,.97),h=2.02,yaw=-24,el=9)
def twists(q):
    w=mix(-52,52,q);sit=V(0,0,.72);P=frame(20+w);C=20
    f=[];tk=[]
    for s in(-1,1):f.append(sit+P[1]*.40+s*.11*P[0]+V(0,0,-.40));tk.append(P[1])
    c=frame(C);bar=sit+c[1]*.50+V(0,0,.42);h=[bar-.17*c[0],bar+.17*c[0]]
    j=pose(sit,py=20+w,pp=0,cy=C+w*.10,cp=6,hands=h,poleE=[V(0,0,-1)-c[0]*.8,V(0,0,-1)+c[0]*.8],feet=f,poleK=[P[1]+V(0,0,.8)]*2,toe=tk,hp=-4)
    g=[disc((0,0,.575),(0,0,1),.185,.07,PAD),cyl((0,0,.20),(0,0,.55),.040),disc((0,0,.20),(0,0,1),.27,.05,DRK)]
    b0=bar;g+=[cyl(b0-.27*c[0],b0+.27*c[0],.020),cyl(b0-.27*c[0]*.98,b0-.27*c[0]*.40,.028,YEL,.1,.5),cyl(b0+.27*c[0]*.40,b0+.27*c[0]*.98,.028,YEL,.1,.5)]
    return [(j,OBL,{})],g,dict(at=(.0,0,.88),h=1.56,yaw=14,el=10,arc=w)
def core(q):
    e=S(q);j=pose(V(0,0,1.0),py=-14,pp=0,cy=-14,cp=2+9*e,hp=-2-3*e,hands=[V(.235,-.03,1.05),V(-.235,.05,1.05)],poleE=[V(1,.5,.1),V(-1,.5,.1)],feet=[V(.14,0,.1),V(-.14,.03,.1)],poleK=[V(0,-1,0)]*2)
    return [(j,SIX,dict(abs6=True))],[],dict(at=(0,0,1.36),h=1.02,yaw=0,el=3)
def pullup(q):
    e=S(q);B=2.18;top=mix(1.555,2.005,e);pel=V(0,.02+.06*e,top-.50);y=-18
    c=frame(y);h=[V(0,0,B-.01)-.34*c[0],V(0,0,B-.01)+.34*c[0]];P=frame(y,-6-8*e)
    f=[pel+V(0,0,-.60)-P[1]*.36+s*.07*P[0] for s in(-1,1)]
    j=pose(pel,py=y,pp=-4-7*e,cp=-4-13*e,hp=mix(-16,2,e),hands=h,poleE=[V(0,0,-1)-.9*c[0]-.2*c[1],V(0,0,-1)+.9*c[0]-.2*c[1]],feet=f,poleK=[c[1]]*2,toe=[-c[1]*.5+V(0,0,-1)]*2)
    g=[cyl(-.62*c[0]+V(0,0,B),.62*c[0]+V(0,0,B),.026)]+[cyl(s*.62*c[0]+V(0,0,.55),s*.62*c[0]+V(0,0,B+.03),.036,MET) for s in(-1,1)]+[cyl(s*.27*c[0]+V(0,0,B),s*.43*c[0]+V(0,0,B),.034,YEL,.1,.5) for s in(-1,1)]
    return [(j,lambda j:BIC(j)+[(c_,F,(r[0]*1.1,r[1]*1.5,r[2]*1.1)) for c_,F,r in LATS(j)],{})],g,dict(at=(0,0,1.47),h=1.66,yaw=0,el=-2)
def legraise(q):
    e=S(q);y=62;P=frame(y);pel=V(0,0,1.02);a=np.radians(mix(-88,14,e));L=.80
    f=[pel+(P[1]*np.cos(a)+V(0,0,1)*np.sin(a))*L+s*.075*P[0] for s in(-1,1)];td=P[1]*np.cos(a+.9)+V(0,0,1)*np.sin(a+.9)
    sh=pel+V(0,0,.50);h=[sh+P[1]*.27+s*.27*P[0]+V(0,0,-.25) for s in(-1,1)]
    j=pose(pel,py=y,pp=-3+7*e,cp=2,hp=-2,hands=h,poleE=[-P[1]-V(0,0,.6)]*2,feet=f,poleK=[P[1]+V(0,0,.6)]*2,toe=[td]*2)
    bk=pel-P[1]*.20;g=[box(bk+V(0,0,.38),(.34,.09,.72),PAD,(0,0,y)),cyl(bk-P[1]*.10+V(0,0,-.95),bk-P[1]*.10+V(0,0,.80),.040)]
    for s in(-1,1):
        m=pel+s*.27*P[0]+V(0,0,.185)+P[1]*.07;g+=[box(m,(.11,.42,.07),PAD,(0,0,y)),cyl(h[(s+1)//2]+V(0,0,-.075),h[(s+1)//2]+V(0,0,.085),.026,YEL,.1,.5)]
    g+=[box(bk+P[1]*.05+V(0,0,-.93),(.62,.80,.06),DRK,(0,0,y))]
    return [(j,ABS,{})],g,dict(at=(.20,0,1.03),h=1.98,yaw=0,el=4)
def situp(q):
    e=S(q);y=68;P=frame(y);pel=V(-.12,0,.62);tp=mix(-52,8,e);C=frame(y,tp)
    f=[pel+P[1]*.56+s*.10*P[0]+V(0,0,-.12) for s in(-1,1)]
    sh=pel+.17*nrm(frame(y,tp*.5)[2]+C[2])+.32*C[2];hd=sh+.2*C[2]
    h=[hd-s*(-.13)*C[0]*1.0+C[1]*.05-V(0,0,0) for s in(-1,1)]
    j=pose(pel,py=y,pp=tp*.45,cp=tp,hp=mix(8,14,e),hands=h,poleE=[-C[0]*1.0+C[1]*.7,C[0]*1.0+C[1]*.7],feet=f,poleK=[V(0,0,1)+.3*P[1]]*2,toe=[P[1]+V(0,0,.25)]*2)
    b=frame(y,-58);bc=pel+b[2]*.36-b[1]*.15
    g=[box(bc,(.34,.09,.82),PAD,(-58,0,y)),box(pel+V(0,0,-.17)+P[1]*.08,(.34,.46,.09),PAD,(0,0,y))]
    kn=pel+P[1]*.36+V(0,0,.0);ro=pel+P[1]*.60+V(0,0,.02)
    g+=[cyl(ro-.24*P[0],ro+.24*P[0],.062,YEL,.05,.5),cyl(pel+P[1]*.30+V(0,0,-.22),pel+P[1]*.66+V(0,0,-.30),.030),cyl(pel+P[1]*.62+V(0,0,-.30),ro,.026),cyl(pel+V(0,0,-.22),pel+V(0,0,-.44),.036),box(pel+P[1]*.05+V(0,0,-.44),(.40,1.05,.05),DRK,(0,0,y)),cyl(bc-b[1]*.05,pel-P[1]*.42+V(0,0,-.42),.030)]
    return [(j,ABS,{})],g,dict(at=(-.10,0,.85),h=1.44,yaw=0,el=8)
def pulldown(q):
    e=S(q);y=163;P=frame(y);pel=V(0,0,.62);z=mix(1.72,1.25,e);lean=mix(0,-14,e);C=frame(y,lean);br=pel+P[1]*mix(.12,.16,e)+V(0,0,z-.62)
    h=[br+s*.42*P[0] for s in(-1,1)];f=[pel+P[1]*.44+s*.17*P[0]+V(0,0,-.40) for s in(-1,1)]
    j=pose(pel,py=y,pp=lean*.4,cp=lean,hp=mix(-10,-2,e),hands=h,poleE=[V(0,0,-1)-.6*P[0]-.3*P[1],V(0,0,-1)+.6*P[0]-.3*P[1]],feet=f,poleK=[P[1]+V(0,0,.7)]*2)
    g=[box(pel+V(0,0,-.17)+P[1]*.03,(.40,.40,.09),PAD,(0,0,y)),cyl(pel+V(0,0,-.2),pel+V(0,0,-.46),.045),box(pel+P[1]*.10+V(0,0,-.46),(.60,.90,.05),DRK,(0,0,y))]
    g+=[cyl(br-.34*P[0],br+.34*P[0],.026)]+[cyl(br+s*.34*P[0],br+s*.64*P[0]+V(0,0,-.10),.034,YEL,.1,.5) for s in(-1,1)]
    top=pel+P[1]*.16+V(0,0,1.24);g+=[cyl(br,top,.012,(.2,.2,.23)),sph(top,.05,MET),cyl(top,top+P[1]*.50,.038),cyl(top+P[1]*.50+V(0,0,.03),pel+P[1]*.66+V(0,0,-.46),.045)]
    return [(j,BACK,{})],g,dict(at=(0,0,.985),h=1.94,yaw=0,el=7)
def back(q):
    e=S(q);w=.50+.04*e;z=1.62+.02*e
    j=pose(V(0,0,1.0),py=176,cy=176,cp=2-4*e,hp=0,hands=[V(-.30-.01*e,-.06,1.80),V(.30+.01*e,-.06,1.80)],poleE=[V(-1,.1,-.15),V(1,.1,-.15)],feet=[V(-.14,0,.1),V(.14,0,.1)],poleK=[V(0,1,0)]*2)
    return [(j,BACK,{})],[],dict(at=(0,0,1.44),h=1.06,yaw=0,el=3)
def press(q):
    e=S(q);y=78;P=frame(y);pel=V(.16,0,.62);tp=-86;C=frame(y,tp);sh=pel+.17*nrm(frame(y,tp)[2]*2)+.32*C[2]
    z=mix(.10,.56,e);wd=mix(.40,.21,e);h=[sh+s*wd*C[0]+V(0,0,z)+C[2]*mix(-.06,.0,e) for s in(-1,1)]
    f=[pel+P[1]*.46+s*.20*P[0]+V(0,0,-.50) for s in(-1,1)]
    j=pose(pel,py=y,pp=tp,cp=tp,hp=4,hands=h,poleE=[-C[0]*1-V(0,0,.8),C[0]*1-V(0,0,.8)],feet=f,poleK=[V(0,0,1)+.6*P[1]]*2,toe=[P[1]]*2)
    m=pel+C[2]*.33;g=[box(m+V(0,0,-.155),(.34,1.15,.09),PAD,(0,0,y)),cyl(m+C[2]*.40+V(0,0,-.18),m+C[2]*.40+V(0,0,-.60),.034),cyl(m-C[2]*.36+V(0,0,-.18),m-C[2]*.36+V(0,0,-.60),.034)]+[box(m+s*C[2]*.38+V(0,0,-.60),(.52,.09,.05),DRK,(0,0,y)) for s in(-1,1)]
    for k in(0,1):g+=db(h[k]+V(0,0,.035),P[0]*.55+P[1]*.0+C[2]*.0+V(0,0,0),.10,.15)
    return [(j,CHEST,{})],g,dict(at=(-.02,0,.76),h=1.66,yaw=30,el=13)
def row(q):
    e=S(q);y=-76;P=frame(y);pel=V(.34,0,.46);lean=mix(20,-10,e);C=frame(y,lean);sh=pel+.17*nrm(frame(y,lean*.4)[2]+C[2])+.32*C[2]
    g0=mix(.52,.17,e);bar=V(sh[0],sh[1],0)+P[1]*g0+V(0,0,mix(.78,.70,e));h=[bar+s*.075*P[0] for s in(-1,1)]
    f=[pel+P[1]*.76+s*.10*P[0]+V(0,0,-.02) for s in(-1,1)]
    j=pose(pel,py=y,pp=lean*.4,cp=lean,hp=mix(-14,2,e),hands=h,poleE=[-P[1]*1-V(0,0,.55)-.35*P[0],-P[1]*1-V(0,0,.55)+.35*P[0]],feet=f,poleK=[V(0,0,1)]*2,toe=[V(0,0,1)+.35*P[1]]*2)
    fp=pel+P[1]*.90;g=[box(pel+V(0,0,-.16)+P[1]*.02,(.36,.62,.09),PAD,(0,0,y)),cyl(pel+V(0,0,-.2),pel+V(0,0,-.44),.036),box(pel+P[1]*.42+V(0,0,-.44),(.42,1.55,.05),DRK,(0,0,y)),box(fp+V(0,0,-.02),(.46,.04,.30),MET,(-14,0,y),.6,.4)]
    tw=pel+P[1]*1.22;g+=[box(tw+V(0,0,.20),(.30,.12,1.25),DRK,(0,0,y)),box(tw+V(0,0,.0)-P[1]*.07,(.20,.02,.62),YEL,(0,0,y))]
    pu=V(tw[0],tw[1],bar[2]*0+.62)-P[1]*.08;g+=[cyl(bar,pu,.010,(.25,.25,.28)),sph(pu,.05,MET),cyl(bar-.12*P[0],bar+.12*P[0],.024,YEL,.1,.5)]
    return [(j,BACK,{})],g,dict(at=(-.16,0,.70),h=1.62,yaw=-16,el=10)
def wave(q):
    fs=[];sw=np.sin(2*np.pi*q)
    for i,(x,y,s,c) in enumerate(((0,-.30,1,(.035,.035,.045)),(-.74,.12,-1,(.85,.10,.01)),(.74,.12,1,(.30,.30,.34)))):
        a=np.radians(22+22*np.sin(2*np.pi*q+i*1.3));up=V(x+s*(.30+.24*np.sin(a)),y-.05,1.52+.24*np.cos(a)+.10);dn=V(x-s*.27,y-.02,.98)
        hR,hL=(up,dn) if s<0 else (dn,up)          # person's left hand is on the viewer's right
        j=pose(V(x,y,1.0+.015*np.sin(2*np.pi*q+i)),py=0,cr=0,hp=-2,hands=[hL,hR],poleE=[V(1,.2,-.5),V(-1,.2,-.5)],feet=[V(x+.11,y,.1),V(x-.11,y,.1)],poleK=[V(0,-1,0)]*2);fs.append((j,[],dict(shirt=c)))
    return fs,[],dict(at=(0,0,1.50),h=1.42,yaw=0,el=2,smile=1)
def dumb(q):
    a=np.radians(16+7*np.sin(2*np.pi*q));yw=np.radians(-34+16*np.sin(2*np.pi*q));ax=nrm(V(np.cos(yw),np.sin(yw),np.tan(a)*.8));o=[cyl(-ax*.50,ax*.50,.050,(.72,.72,.76),.9,.22)]
    for s in(-1,1):
        for d,r,t in((.235,.255,.115),(.345,.215,.095),(.435,.165,.075)):o.append(disc(s*ax*d,ax,r,t,(.05,.05,.06),.25,.32))
        o+=[disc(s*ax*.297,ax,.262,.014,YEL,.1,.35),disc(s*ax*.476,ax,.095,.012,YEL,.1,.35)]
    return [],o,dict(at=(0,0,0),h=.98,yaw=0,el=12)
def wipe(q):                                  # cleaning the bench: stands behind the bench, the cloth goes left and right
    x=.30*np.sin(2*np.pi*q);y=0;pel=V(.04+x*.12,.42,.86);lean=48;P=frame(y+x*20,lean*.4);C=frame(y+x*30,lean)
    cl=V(x-.02,-.02,.565);hR=cl+V(0,.0,.065);hL=V(.36,.10,.60)
    j=pose(pel,py=y+x*12,pp=lean*.45,cy=y+x*26,cp=lean,hp=-20,hands=[hL,hR],poleE=[V(1,.3,.3),V(-1,.3,.3)],feet=[V(.16,.34,.10),V(-.16,.52,.10)],poleK=[V(0,-1,0)]*2,toe=[V(.2,-1,0),V(-.2,-1,0)])
    g=[box((0,0,.50),(1.35,.34,.10),PAD),cyl((-.46,0,.46),(-.46,0,.03),.036),cyl((.46,0,.46),(.46,0,.03),.036),box((-.46,0,.03),(.09,.50,.05),DRK),box((.46,0,.03),(.09,.50,.05),DRK),box(cl,(.26,.20,.045),YEL,(0,0,x*40),.0,.8,.02)]
    return [(j,[],{})],g,dict(at=(0,.10,.82),h=1.66,yaw=0,el=14)
def swap(q):                                  # YOU and ME change places
    e=S(q);a=np.pi*e;fs=[]
    for i,c in enumerate(((.85,.10,.01),(.035,.035,.045))):
        t=a+np.pi*i;x,y=-.52*np.cos(t),.42*np.sin(t);sw=np.sin(2*np.pi*q*2+i*np.pi)*np.sin(np.pi*q);yw=0+60*np.sin(np.pi*q)*(1 if i==0 else -1);P=frame(yw)
        f=[V(x,y,.10)+s*.10*P[0]+P[1]*.20*sw*s+V(0,0,.05*max(0,sw*s)) for s in(-1,1)];h=[V(x,y,.98)+s*.30*P[0]-P[1]*(.16*sw*s)+P[1]*.05 for s in(-1,1)]
        j=pose(V(x,y,1.0-.01*abs(sw)),py=yw,hp=-2,hands=h,poleE=[-P[1]-.4*P[0],-P[1]+.4*P[0]],feet=f,poleK=[P[1]]*2,toe=[P[1]]*2);fs.append((j,[],dict(shirt=c)))
    return fs,[],dict(at=(0,0,1.0),h=2.05,yaw=0,el=6,smile=1)
def lift(q):                                  # the workout icon: barbell from the shoulders to over the head
    e=S(q);z=mix(1.50,2.02,e);kn=.05*(1-e);pel=V(0,.02,1.0-kn);j=pose(pel,py=-10,pp=0,cp=-3+3*e,hp=-6*(1-e)-2,hands=[V(.33,-.13+.10*e,z),V(-.33,-.13+.10*e,z)],poleE=[V(.6,-.35,-1),V(-.6,-.35,-1)],feet=[V(.20,-.02,.10),V(-.20,-.02,.10)],poleK=[V(.2,-1,0),V(-.2,-1,0)],toe=[V(.35,-1,0),V(-.35,-1,0)])
    b=V(0,-.13+.10*e,z);x=V(1,0,0);g=[cyl(b-.86*x,b+.86*x,.022)]
    for s in(-1,1):
        for d,r,t,c in((.56,.215,.075,DRK),(.645,.175,.065,DRK),(.715,.125,.05,YEL)):g.append(disc(b+s*d*x,x,r,t,c,.2,.35))
    return [(j,[],{})],g,dict(at=(0,0,1.18),h=2.36,yaw=12,el=5)
def chinbar(q):                               # the same pull-up, close: chin over the bar
    f,g,c=pullup(mix(.55,1,q));c.update(at=(0,0,2.02),h=.98,el=-2);return f,g,c
EX=dict(treadmill=treadmill,twists=twists,core=core,pullup=pullup,legraise=legraise,situp=situp,pulldown=pulldown,back=back,press=press,row=row,wave=wave,dumb=dumb,wipe=wipe,swap=swap,lift=lift,chinbar=chinbar)
