# single 3D objects in the same light and colours: numbers, signs, arrows, faces, bulb, flag, card
import bpy,numpy as np
from mathutils import Vector,Matrix
from body import nrm,V
from skimage.measure import marching_cubes
import os
FONT=os.environ.get('POPUP_FONT') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'graphics','fonts','Poppins-Black.ttf')
RED=(.85,.015,.012);ORG=(.95,.10,.01);BLK=(.012,.012,.015);WHT=(.86,.86,.88);ORG2=(.90,.045,.0);FAC=(1.,.60,.03);HND=(1.,.47,.02)
def M(c,m=0.,ro=.28,coat=.6,em=0,emc=None):
    a=bpy.data.materials.new('m');a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=ro;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.12
    if em:b.inputs['Emission Color'].default_value=(*(emc or c),1);b.inputs['Emission Strength'].default_value=em
    return a
def link(o,m,par):
    bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None
    if m is not None:o.data.materials.clear();o.data.materials.append(m)
    o.parent=par;return o
def empty():o=bpy.data.objects.new('e',None);bpy.context.scene.collection.objects.link(o);return o
def text(t,size,m,par,x=0,z=0,y=0,ext=.10,bev=.030,off=-.018,sp=1.):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=bpy.data.fonts.load(FONT,check_existing=True);c.size=size;c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=5;c.offset=off;c.resolution_u=16;c.align_x='CENTER';c.align_y='CENTER';c.space_character=sp
    o=bpy.data.objects.new('t',c);link(o,m,par);o.rotation_euler=(np.pi/2,0,0);bpy.context.view_layer.update();bb=[Vector(v) for v in o.bound_box];cx=(min(v.x for v in bb)+max(v.x for v in bb))/2;cy=(min(v.y for v in bb)+max(v.y for v in bb))/2;o.location=(x-cx,y,z-cy);return o
def poly(pts,m,par,ext=.10,bev=.035,r=.05,y=0,holes=()):          # rounded flat shape with depth
    def rnd(P,r):
        P=[np.array(p,float) for p in P];o=[];n=len(P)
        for i in range(n):
            a,b,c=P[i-1],P[i],P[(i+1)%n];ra=min(r,np.linalg.norm(a-b)*.48,np.linalg.norm(c-b)*.48);u=b+nrm(a-b)*ra;w=b+nrm(c-b)*ra
            for t in np.linspace(0,1,9):o.append((1-t)**2*u+2*t*(1-t)*b+t*t*w)
        return o
    c=bpy.data.curves.new('p','CURVE');c.dimensions='2D';c.fill_mode='BOTH';c.extrude=ext;c.bevel_depth=bev;c.bevel_resolution=5
    for P in (pts,)+tuple(holes):
        Q=rnd(P,r);s=c.splines.new('POLY');s.points.add(len(Q)-1)
        for i,p in enumerate(Q):s.points[i].co=(p[0],p[1],0,1)
        s.use_cyclic_u=True
    o=bpy.data.objects.new('p',c);link(o,m,par);o.rotation_euler=(np.pi/2,0,0);o.location=(0,y,0);return o
def ball(c,r,m,par,sc=(1,1,1),rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=r);o=bpy.context.object;o.scale=sc;o.location=c;o.rotation_euler=rot;o.data.materials.append(m);o.parent=par
    for p in o.data.polygons:p.use_smooth=True
    return o
def tube(P,r,m,par,taper=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=8;c.use_fill_caps=True;s=c.splines.new('NURBS');s.points.add(len(P)-1)
    for i,p in enumerate(P):s.points[i].co=(*p,1);s.points[i].radius=1 if taper is None else taper[i]
    s.use_endpoint_u=True;s.order_u=min(4,len(P));o=bpy.data.objects.new('c',c);link(o,m,par)
    for p in (P[0],P[-1]):ball(p,r*(1 if taper is None else taper[0]),m,par)
    return o
def cyl(a,b,r,m,par,bev=.012):
    a,b=Vector(a),Vector(b);d=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=d.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();w=o.modifiers.new('b','BEVEL');w.width=bev;w.segments=4;w.limit_method='ANGLE';o.data.materials.append(m);o.parent=par
    for p in o.data.polygons:p.use_smooth=True
    o.modifiers.new('wn','WEIGHTED_NORMAL');return o
def mesh(v,f,m,par):
    me=bpy.data.meshes.new('s');me.vertices.add(len(v));me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel());f=np.asarray(f,np.int32);me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool));o=bpy.data.objects.new('s',me);link(o,m,par);return o
sway=lambda q,a=14:np.radians(a*np.sin(2*np.pi*q))
ARW=[(0,.52),(.46,.02),(.20,.02),(.20,-.50),(-.20,-.50),(-.20,.02),(-.46,.02)]
def num(t,m=None,h=.80,a=16,size=1.35):
    def f(q):
        e=empty();text(t,size,m() if m else M(BLK),e,ext=.13,bev=.045,off=-.02);e.rotation_euler=(0,0,sway(q,a));return dict(h=h,el=6)
    return f
def cross(q):
    e=empty();L,w=.60,.155;P=[(w,w),(w,L),(-w,L),(-w,w),(-L,w),(-L,-w),(-w,-w),(-w,-L),(w,-L),(w,-w),(L,-w),(L,w)];c=np.cos(np.pi/4)
    poly([(c*(x-y),c*(x+y)) for x,y in P],M(RED,ro=.25),e,ext=.11,bev=.045,r=.055);e.rotation_euler=(0,0,sway(q,12));return dict(h=1.14,el=5)
def arrow(q):e=empty();poly(ARW,M(ORG2,ro=.42,coat=.15),e,ext=.09,bev=.04,r=.05);e.rotation_euler=(0,0,sway(q,20)+.2);return dict(h=1.24,el=5)
def arrowb(q):e=empty();poly(ARW,M(BLK,ro=.25),e,ext=.09,bev=.04,r=.05);e.rotation_euler=(0,0,sway(q,20)+.2);return dict(h=1.24,el=5)
def arrowd(q):e=empty();poly([(x,-y) for x,y in ARW][::-1],M(ORG2,ro=.42,coat=.15),e,ext=.09,bev=.04,r=.05);e.rotation_euler=(0,0,sway(q,20)+.2);return dict(h=1.24,el=5)
def plus1(q):e=empty();text('+1%',1.0,M(BLK),e,ext=.10,bev=.035,off=-.016);e.rotation_euler=(0,0,sway(q,10)+.12);return dict(h=.66,el=6)
def rewind(q):
    e=empty();m=M(BLK)
    for dx in(-.30,.34):poly([(dx-.36,0),(dx+.28,.42),(dx+.28,-.42)],m,e,ext=.10,bev=.045,r=.06)
    e.rotation_euler=(0,0,sway(q,14)-.15);return dict(h=1.10,el=5)
def nextc(q):
    e=empty();w,h=1.42,.48;poly([(-w,-h),(w,-h),(w,h),(-w,h)],M(BLK,ro=.3),e,ext=.09,bev=.05,r=.20);y=-.16
    text('NEXT',.78,M(WHT,ro=.3),e,x=-.40,y=y,ext=.05,bev=.022,off=-.010);d=.05*np.sin(2*np.pi*q)
    for dx,s in((.74+d,1),(1.06+d,1)):poly([(dx-.13,.26),(dx-.13,-.26),(dx+.20,0)],M(ORG2,ro=.42,coat=.15),e,ext=.05,bev=.03,r=.05,y=y)
    e.rotation_euler=(0,0,sway(q,9)-.14);return dict(h=1.42,el=6)
def skipc(q):
    e=empty();w,h=1.20,.44;poly([(-w,-h),(w,-h),(w,h),(-w,h)],M(BLK,ro=.3),e,ext=.08,bev=.05,r=.18);text('SKIP?',.70,M(WHT,ro=.3),e,y=-.15,ext=.05,bev=.022,off=-.010);e.rotation_euler=(0,0,sway(q,9)-.10);return dict(h=1.24,el=6)
def bulb(q):
    e=empty();n=48;prof=[(0,.98),(.20,.955),(.38,.86),(.50,.70),(.545,.50),(.50,.30),(.38,.10),(.275,-.06),(.245,-.18),(.24,-.24)];P=np.array(prof);t=np.linspace(0,1,60);k=np.linspace(0,1,len(P));from scipy.interpolate import CubicSpline;R=np.maximum(0,CubicSpline(k,P[:,0])(t));Z=CubicSpline(k,P[:,1])(t);v=[];f=[]
    for i in range(60):
        for a in range(n):v.append((R[i]*np.cos(2*np.pi*a/n),R[i]*np.sin(2*np.pi*a/n),Z[i]))
    for i in range(59):
        for a in range(n):f.append((i*n+a,i*n+(a+1)%n,(i+1)*n+(a+1)%n,(i+1)*n+a))
    on=.5+.5*np.sin(2*np.pi*q);mesh(v,np.array(f)[:,::-1],M((1.,.93,.70),ro=.15,em=.55+.35*on,emc=(1.,.85,.45)),e)
    for z,r in((-.30,.255),(-.40,.255),(-.50,.245)):cyl((0,0,z-.045),(0,0,z+.045),r,M((.10,.10,.12),.6,.3),e,.03)
    ball((0,0,-.57),.15,M(BLK),e,(1,1,.6));tube([(-.13,-.52,.14),(-.12,-.56,.42),(0,-.58,.30),(.12,-.56,.42),(.13,-.52,.14)],.024,M((1.,.25,.0),em=.6),e)
    for a in np.radians([0,40,-40,80,-80,120,-120]):
        d=V(np.sin(a),0,np.cos(a));p=V(0,0,.48);cyl(p+d*.68,p+d*.86,.040,M(BLK),e,.03)
    e.rotation_euler=(0,0,sway(q,16));return dict(h=2.12,el=5,at=(0,0,.40))
def flag(q):
    e=empty();nx,ny=8,5;w,h=1.55,1.0;u=8;V_=[];F=[[],[]];X=np.linspace(0,w,nx*u+1);Zz=np.linspace(0,h,ny*4+1)
    for z in Zz:
        for x in X:V_.append((x-.62,-.18*np.sin(5.2*x/w-2*np.pi*q)*min(1,x/w*1.6),z+.02+.05*np.sin(4*x/w-2*np.pi*q)*x/w))
    nX=len(X)
    for i in range(len(Zz)-1):
        for k in range(nX-1):F[((i//4)+(k//u))%2].append((i*nX+k,i*nX+k+1,(i+1)*nX+k+1,(i+1)*nX+k))
    for c,f in zip(((.012,.012,.015),(.86,.86,.88)),F):o=mesh(V_,f,M(c,ro=.5,coat=.1),e);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.03
    cyl((-.65,0,-.95),(-.65,0,1.08),.050,M((.55,.55,.58),.8,.25),e);ball((-.65,0,1.12),.085,M(ORG),e);return dict(h=2.30,el=4,at=(.10,0,.10))
def bars(q):
    e=empty();s=q*q*(3-2*q)
    def bx(x,h,m):poly([(x-.30,0),(x+.30,0),(x+.30,h),(x-.30,h)],m,e,ext=.24,bev=.045,r=.05)
    bx(-.42,.78,M((.50,.50,.53),ro=.35));bx(.42,.18+.80*s,M(BLK));o=empty();o.parent=e;o.location=(.42,-.02,.98*s+.18+.42);p=poly([(x*.52,y*.52) for x,y in ARW],M(ORG2,ro=.42,coat=.15),o,ext=.07,bev=.03,r=.03);o.scale=(max(.01,s),)*3
    e.rotation_euler=(0,0,.22);return dict(h=2.02,el=8,at=(0,0,.93))
def excl(q):e=empty();text('!',1.45,M(RED,ro=.22),e,ext=.15,bev=.05,off=-.02);e.rotation_euler=(0,sway(q*2,5),sway(q,18));return dict(h=.86,el=5)
def bubble(q):                                # comment bubble, the three dots type
    e=empty();w,h=1.02,.62;t=[(-w,-h),(-.62,-h),(-.80,-h-.46),(-.16,-h),(w,-h),(w,h),(-w,h)];poly(t,M((.88,.88,.90),ro=.3),e,ext=.11,bev=.055,r=.26)
    for i in(-1,0,1):ball((i*.46,-.17,.11*max(0,np.sin(2*np.pi*(q-.12*(i+1))))),.155,M(ORG2,ro=.4,coat=.2) if i==0 else M(BLK),e,(1,.55,1))
    e.rotation_euler=(0,0,.16+.05*np.sin(2*np.pi*q));return dict(h=2.02,el=5,at=(0,0,-.18))
# ---- faces
def head(e,sq=(1,.86,1)):ball((0,0,0),1.,M(FAC,ro=.34,coat=.5),e,sq)
def on(x,z,sq=.86,out=0.):return V(x,-sq*np.sqrt(max(0,1-x*x-z*z))-out,z)
def face_shock(q):
    e=empty();head(e);w=M((.93,.93,.95),ro=.15);k=M(BLK,ro=.12);b=M((.10,.035,.012),ro=.4);dx=.05*np.sin(2*np.pi*q);dz=.03*np.cos(2*np.pi*q)
    for s in(-1,1):
        p=on(s*.36,.26);ball(p+V(0,.05,0),.285,w,e,(1,.62,1.08));ball(p+V(dx*.6,-.105,dz),.125,k,e,(1,.55,1));ball(p+V(dx*.6-.045,-.185,dz+.05),.034,w,e);tube([on(s*.16,.70,out=.03),on(s*.34,.80,out=.05),on(s*.55,.70,out=.03)],.055,b,e)
    o=1+.10*np.sin(2*np.pi*q);p=on(0,-.44);ball(p+V(0,.07,0),.27,M((.10,.006,.010),ro=.5,coat=0),e,(.92,.55,1.18*o));ball(p+V(0,-.045,-.16*o),.155,M((.80,.05,.06),ro=.35),e,(1.05,.5,.62))
    e.rotation_euler=(0,0,sway(q,9));return dict(h=2.18,el=3)
def face_strain(q):
    e=empty();head(e);b=M((.10,.035,.012),ro=.4);w=M((.93,.93,.95),ro=.15);sk=.012*np.sin(2*np.pi*q*3)
    for s in(-1,1):
        tube([on(s*.62,.44,out=.03),on(s*.40,.34,out=.04),on(s*.20,.24,out=.03)],.058,b,e);tube([on(s*.62,.05,out=.03),on(s*.40,.13,out=.04),on(s*.20,.22,out=.03)],.058,b,e);tube([on(s*.60,.68,out=.02),on(s*.38,.62,out=.03),on(s*.16,.46,out=.02)],.062,b,e)
    # clenched teeth
    a,h=.50,.20;P=[(-a,-h),(a,-h),(a,h),(-a,h)];g=empty();g.parent=e;g.location=(0,-.70,-.42+sk)
    poly([(-a-.05,-h-.05),(a+.05,-h-.05),(a+.05,h+.05),(-a-.05,h+.05)],M((.10,.01,.01),ro=.5),g,ext=.10,bev=.03,r=.16,y=.0)
    for i in range(5):
        for r_ in(0,1):
            x=-.40+i*.20;z=.098-.196*r_;poly([(x-.090,z-.088),(x+.090,z-.088),(x+.090,z+.088),(x-.090,z+.088)],w,g,ext=.05,bev=.012,r=.035,y=-.09)
    dr=M((.10,.45,1.),ro=.08,coat=1)
    for s,z,r in((1,.10,.12),(-1,.34,.09)):ball(V(s*.93,-.30,z-.10*((q*2)%1)),r,dr,e,(1,1,1.35))
    e.rotation_euler=(0,sway(q*3,2.5),sway(q,8));return dict(h=2.18,el=3)
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def hand(e):
    ax=np.arange(-.75,.95,.018,dtype=np.float32);X,Y,Z=np.meshgrid(ax,np.arange(-.45,.40,.018,dtype=np.float32),ax,indexing='ij')
    def cone(a,b,r1,r2):d=np.array(b)-np.array(a);L=d@d;q=(X-a[0],Y-a[1],Z-a[2]);t=np.clip((q[0]*d[0]+q[1]*d[1]+q[2]*d[2])/L,0,1);return np.sqrt((q[0]-t*d[0])**2+(q[1]-t*d[1])**2+(q[2]-t*d[2])**2)-(r1+t*(r2-r1))
    D=cone((-.05,0,-.16),(.10,.02,-.14),.24,.23)
    D=smin(D,cone((-.18,-.05,.0),(-.27,-.05,.46),.125,.115),.08)            # thumb up along the cheek
    D=smin(D,cone((.10,-.07,.03),(.66,-.05,.17),.118,.105),.05)             # index finger under the mouth
    for z,x in((-.09,.28),(-.24,.25),(-.37,.19)):D=smin(D,cone((.02,-.10,z),(x,-.13,z),.098,.098),.018)
    v,f,_,_=marching_cubes(D,0,spacing=(.018,)*3);v=v+np.array([ax[0],-.45,ax[0]]);return mesh(v,f[:,::-1],M(HND,ro=.36,coat=.4),e)
def face_think(q):
    e=empty();head(e);w=M((.93,.93,.95),ro=.15);k=M((.09,.03,.012),ro=.15);b=M((.10,.035,.012),ro=.4);lk=.03*np.sin(2*np.pi*q)
    for s in(-1,1):
        p=on(s*.34+.03,.22);ball(p+V(lk,.02,.02),.125,k,e,(1,.55,1.22));ball(p+V(lk-.03,-.055,.075),.030,w,e)
    tube([on(-.56,.44,out=.03),on(-.36,.47,out=.05),on(-.14,.40,out=.03)],.052,b,e);r=.03*np.sin(2*np.pi*q);tube([on(.16,.58+r,out=.03),on(.38,.72+r,out=.05),on(.60,.60+r,out=.03)],.052,b,e)
    tube([on(-.12,-.22,out=.03),on(.12,-.20,out=.05),on(.36,-.12,out=.03)],.045,b,e)
    h=hand(e);h.location=(-.36,-.86,-.66);h.rotation_euler=(0,0,.10);h.scale=(.88,)*3;e.rotation_euler=(0,sway(q,3.5),sway(q,7));return dict(h=2.42,el=3,at=(0,0,-.09))
def qmark(q):                                 # the letter shape made solid and rounded by a fine remesh: a normal bevel leaves black corners on the flat ends
    e=empty();o=text('?',1.35,M(RED,ro=.22),e,ext=.13,bev=.008,off=0.);bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object
    r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.011;r.use_smooth_shade=True;s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=26;e.rotation_euler=(0,0,sway(q,16));return dict(h=.82,el=6)
OB=dict(bubble=bubble,eight=num('8'),one=num('1'),qmark=qmark,cross=cross,arrow=arrow,arrowb=arrowb,arrowd=arrowd,plus1=plus1,rewind=rewind,next=nextc,skip=skipc,bulb=bulb,flag=flag,bars=bars,excl=excl,face_shock=face_shock,face_strain=face_strain,face_think=face_think)
