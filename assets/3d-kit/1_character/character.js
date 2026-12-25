// The character: the same man in every Short (CC0 model, see LICENSE.txt). Yellow T-shirt, jeans, beard, 1.75 m.
// `man` = the rig, the functions below it = acting. His own frame: x = his left, y = up, z = the way he faces.
import {T,V as V3,world,GY,cl,mix,pi,hypot} from 'kit'
import {GLTFLoader} from '../engine/lib/loaders/GLTFLoader.js'
const V=(x=0,y=0,z=0)=>V3(x,y,z),S=x=>{x=cl(x);return x*x*(3-2*x)},{sin,cos,sqrt,atan2,abs,min,max}=Math
const FR={c:V(-.476,.948,-.039),A:V(-.28169923,-.9430294,-.17703419),L:V(-.21006005,.24064279,-.94761059),P:V(.93622664,-.22975336,-.26588169)}   // right hand: to fingertips, to little finger, out of the palm
async function loadMan(){
 const g=(await new GLTFLoader().loadAsync('/t/1_character/man.glb')).scene,bones={},rest={};let mesh
 g.updateMatrixWorld(true);g.traverse(o=>{if(o.isBone){bones[o.name]=o;rest[o.name]=o.quaternion.clone()}if(o.isMesh)mesh=o})
 mesh.material.map.anisotropy=8
 mesh.material.metalness=0;mesh.material.metalnessMap=null;mesh.material.roughness=1;mesh.material.side=T.FrontSide;mesh.castShadow=mesh.receiveShadow=true;mesh.frustumCulled=false
 const G=mesh.geometry,P=G.attributes.position,Nn=G.attributes.normal,n=P.count,I=G.index.array
 // weld by position for connectivity
 const key=new Map(),id=new Int32Array(n);for(let i=0;i<n;i++){const k=Math.round(P.getX(i)*2e4)+'_'+Math.round(P.getY(i)*2e4)+'_'+Math.round(P.getZ(i)*2e4);if(!key.has(k))key.set(k,i);id[i]=key.get(k)}
 const P0=P.array.slice(),N0=Nn.array.slice()
 function curl(side,c){P.array.set(P0);Nn.array.set(N0);const out=[];const m=side,q=V(),nv=V(),loc=[],inH=[];const J=G.attributes.skinIndex,W=G.attributes.skinWeight,hi=mesh.skeleton.bones.indexOf(bones[side<0?'RightHand':'LeftHand'])
  for(let i=0;i<n;i++){let w=0;for(let k=0;k<4;k++)if(J.getComponent(i,k)===hi)w+=W.getComponent(i,k);if(w<.3)continue;q.set(P.getX(i)*(side<0?1:-1),P.getY(i),P.getZ(i)).sub(FR.c);loc[i]=[q.dot(FR.A),q.dot(FR.L),q.dot(FR.P)];inH.push(i)}
  // thumb: flood from its tip, staying beyond the web
  const adj=new Map();for(let k=0;k<I.length;k+=3){const a=[id[I[k]],id[I[k+1]],id[I[k+2]]];if(!loc[a[0]]||!loc[a[1]]||!loc[a[2]])continue;for(let u=0;u<3;u++)for(let v=0;v<3;v++)if(u!=v){if(!adj.has(a[u]))adj.set(a[u],new Set());adj.get(a[u]).add(a[v])}}
  let tip=-1,b=1;for(const i of inH){const [t,l]=loc[i];if(t>.108&&l<b){b=l;tip=id[i]}}
  const th=new Set([tip]),st=[tip];while(st.length){const a=st.pop();for(const o of adj.get(a)||[])if(!th.has(o)&&loc[o][0]>.0815){th.add(o);st.push(o)}}
  // finger joints across the hand (index .. little)
  const lc=[-.062,-.035,-.008,.017],tM=[.090,.093,.089,.080],tP=[.131,.138,.132,.115],tD=[.158,.167,.161,.139]
  const at=(a,l)=>{if(l<=lc[0])return a[0];for(let k=1;k<4;k++)if(l<=lc[k])return mix(a[k-1],a[k],(l-lc[k-1])/(lc[k]-lc[k-1]));return a[3]}
  const mid=(T0)=>lc.map((x,k)=>{let s=0,c=0;for(const i of inH){const [t,l,v]=loc[i];if(!th.has(id[i])&&abs(l-x)<.007&&abs(t-T0[k])<.004){s+=v;c++}}return c?s/c:-.02})
  const vM=mid(tM),vP=mid(tP),vD=mid(tD)
  const rot=(o,nn,i,j,pi,pj,a)=>{const c=cos(a),s=sin(a),x=o[i]-pi,y=o[j]-pj;o[i]=pi+x*c-y*s;o[j]=pj+x*s+y*c;const u=nn[i],w=nn[j];nn[i]=u*c-w*s;nn[j]=u*s+w*c}
  for(const i of inH){const o=loc[i].slice(),[t,l,v]=o;q.set(Nn.getX(i)*(side<0?1:-1),Nn.getY(i),Nn.getZ(i));const nn=[q.dot(FR.A),q.dot(FR.L),q.dot(FR.P)]
   const isT=th.has(id[i]);let wT=isT?1:S((-.030-l)/.030)*S((t-.028)/.04)*(t<.0815?1:S((.100-t)/.02))*S((v+.030)/.016)
   if(!isT){const f=(tk,w)=>S((t-tk)/(2*w)+.5),k=1-wT*.0
    const df=(l-lc[1])/.027,ix=c.ix==null?1:mix(c.ix,1,S((l+.056)/.012))   // little finger closes a bit more; ix = how much of the curl the index finger gets
    rot(o,nn,0,2,at(tD,l),at(vD,l),ix*c.d*f(at(tD,l),.007));rot(o,nn,0,2,at(tP,l),at(vP,l),ix*(c.p+.06*df)*f(at(tP,l),.009));rot(o,nn,0,2,at(tM,l),at(vM,l),ix*(c.m+(c.mf||0)*df)*f(at(tM,l),.012))
    if(c.sp){const a=c.sp*df*f(at(tM,l),.012);rot(o,nn,0,1,at(tM,l),l,a)}}
   if(wT>0){const w=wT;if(isT){rot(o,nn,0,1,.112,-.080,(c.ti||0)*S((t-.100)/.022))}rot(o,nn,0,2,.050,-.004,(c.tv||0)*w);rot(o,nn,0,1,.050,-.040,-(c.tl||0)*w)}
   q.copy(FR.c).addScaledVector(FR.A,o[0]).addScaledVector(FR.L,o[1]).addScaledVector(FR.P,o[2]);P.setXYZ(i,q.x*(side<0?1:-1),q.y,q.z)
   q.set(0,0,0).addScaledVector(FR.A,nn[0]).addScaledVector(FR.L,nn[1]).addScaledVector(FR.P,nn[2]).normalize();Nn.setXYZ(i,q.x*(side<0?1:-1),q.y,q.z);out.push([i,P.getX(i),P.getY(i),P.getZ(i),Nn.getX(i),Nn.getY(i),Nn.getZ(i)])}
  return out}
 // hand shapes: m, p, d = bend of the three finger joints in radians; tl, tv, ti = thumb across, towards the palm, tip; ix = share of the bend the index finger gets
 const SH={fist:{m:.02,p:1.38,d:.95,mf:.04,tl:.75,tv:.62,ti:.1},loose:{m:-.06,p:1.05,d:.62,mf:.04,tl:.75,tv:.62,ti:.1},relax:{m:.35,p:.45,d:.25,mf:.08,tl:0,tv:.12},open:{m:-.10,p:.10,d:.05,mf:0,tl:.25,tv:0,sp:-.10},
  point:{m:.55,p:1.45,d:.95,mf:.04,tl:.55,tv:.70,ti:.1,ix:.06},pinch:{m:.62,p:.72,d:.35,mf:.05,tl:.10,tv:.95,ti:0},cup:{m:.28,p:.55,d:.35,mf:.03,tl:.20,tv:.45}}
 const cache={},get=(sd,n)=>{const k=sd+(typeof n=='string'?n:JSON.stringify(n));return cache[k]||(cache[k]=curl(sd,typeof n=='string'?SH[n]:n))}
 const lay=(A,B,k)=>{for(let j=0;j<A.length;j++){const a=A[j],b=B[j],i=a[0];P.setXYZ(i,mix(a[1],b[1],k),mix(a[2],b[2],k),mix(a[3],b[3],k));Nn.setXYZ(i,mix(a[4],b[4],k),mix(a[5],b[5],k),mix(a[6],b[6],k))}P.needsUpdate=Nn.needsUpdate=true}
 const cur={};function hand(side,A,B,k=0){const sd=side=='Right'?-1:1,key=JSON.stringify([A,B||A,k.toFixed(3)]);if(cur[side]===key)return;const pa=P.array.slice(),na=Nn.array.slice(),a=get(sd,A),b=get(sd,B||A);P.array.set(pa);Nn.array.set(na);lay(a,b,k);cur[side]=key}
 const grip=(k,l=0)=>{hand('Right','loose','fist',k);hand('Left','relax','open',l)}   // right: 0 loose .. 1 squeezed; left: 0 relaxed .. 1 open palm
 // straight index fingertip in the hand frame, for touching buttons
 const tips={};for(const [sd,nm] of [[-1,'Right'],[1,'Left']]){let b=null;const q=V();for(const o of get(sd,'point')){q.set(o[1]*(sd<0?1:-1),o[2],o[3]).sub(FR.c);const c=[q.dot(FR.A),q.dot(FR.L),q.dot(FR.P)];if(c[1]<-.045&&(!b||c[0]>b[0]))b=c}tips[nm]=b}
 const ids={};const tip=(side,shape,finger='thumb')=>{const sd=side=='Right'?-1:1,q=V(),lo=o=>{q.set(o[1]*(sd<0?1:-1),o[2],o[3]).sub(FR.c);return [q.dot(FR.A),q.dot(FR.L),q.dot(FR.P)]};if(!ids[sd]){let a=-1,b=-1,ba=1,bb=0;for(const o of get(sd,{m:0,p:0,d:0})){const [t,l]=lo(o);if(t>.108&&l<ba){ba=l;a=o[0]}if(l<-.045&&l>-.085&&t>bb){bb=t;b=o[0]}}ids[sd]={thumb:a,index:b}}const o=get(sd,shape).find(o=>o[0]===ids[sd][finger]);return V(...lo(o))}
 P.array.set(P0);Nn.array.set(N0);grip(1,0)
 // face shapes (bind-space offsets on the head only), applied on demand
 const F=[];for(let i=0;i<n;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i);if(y>1.50&&z>.0&&abs(x)<.085)F.push([i,x,y,z])}
 const bump=(x,y,cx,cy,rx,ry)=>{const d=((x-cx)/rx)**2+((y-cy)/ry)**2;return d<1?(1-d)**2:0}
 let last='';function face({brow=0,wide=0,smile=0,jaw=0,frown=0}={}){const k=[brow,wide,smile,jaw,frown].map(v=>v.toFixed(3)).join();if(k===last)return;last=k
  for(const [i,x,y,z] of F){let dx=0,dy=0,dz=0;const s=x<0?-1:1,ax=abs(x)
   const b=bump(ax,y,.034,1.652,.040,.026);dy+=b*(.0085*brow-.0045*frown);dz+=b*.0008*brow
   const e0=bump(ax,y,.033,1.632,.026,.017);dy+=(y-1.632)*e0*.62*wide
   const m0=bump(ax,y,.031,1.553,.022,.019);dy+=m0*.0070*smile;dx+=s*m0*.0050*smile;dz-=m0*.0015*smile
   const c0=bump(ax,y,.046,1.590,.028,.024);dy+=c0*.0028*smile;dz+=c0*.0022*smile
   if(jaw){const q=S((1.553-y)/.012)*S((z-.0)/.05);dy-=q*.013*jaw}
   P.setXYZ(i,x+dx,y+dy,z+dz)}
  P.needsUpdate=true}
 // ---- posing helpers (world space) ----
 const Q=()=>new T.Quaternion(),wp=o=>o.getWorldPosition(V()),wq=o=>o.getWorldQuaternion(Q())
 const reset=()=>{for(const k in bones)bones[k].quaternion.copy(rest[k])}
 const root=new T.Group();root.add(g)
 // turn a bone about a world axis
 const turnW=(b,axis,a)=>{const o=bones[b];o.parent.updateWorldMatrix(true,false);const p=wq(o.parent);o.quaternion.premultiply(p.clone().invert().multiply(Q().setFromAxisAngle(axis,a)).multiply(p));o.updateWorldMatrix(false,true)}
 // turn about an axis given in the character's own frame (x = his left, y up, z forward)
 const turn=(b,x,y,z,a)=>turnW(b,V(x,y,z).normalize().applyQuaternion(wq(root)),a)
 const aim=(b,ch,d)=>{const o=bones[b];o.updateWorldMatrix(true,true);const c=wp(bones[ch]).sub(wp(o)).normalize(),q=Q().setFromUnitVectors(c,d.clone().normalize()),p=wq(o.parent);o.quaternion.premultiply(p.clone().invert().multiply(q).multiply(p));o.updateWorldMatrix(false,true)}
 g.updateMatrixWorld(true);const B0={},M0=()=>new T.Matrix4();for(const s of ['Left','Right'])B0[s]=bones[s+'Hand'].matrixWorld.clone()
 const frame=(A,L,Pn,o)=>new T.Matrix4().makeBasis(A,L,Pn).setPosition(o),F0i={Right:frame(FR.A,FR.L,FR.P,FR.c).invert()}
 {const mx=v=>V(-v.x,v.y,v.z);F0i.Left=frame(mx(FR.A),mx(FR.L).negate(),mx(FR.P),mx(FR.c)).invert()}
 const len={};for(const s of ['Left','Right'])len[s]=[wp(bones[s+'Arm']).distanceTo(wp(bones[s+'ForeArm'])),wp(bones[s+'ForeArm']).distanceTo(wp(bones[s+'Hand']))]
 // put a hand frame (A to fingertips, L, P out of the palm, origin = wrist) at a world matrix
 function reach(s,H,pole,twist=.55){const b=bones,k=root.scale.x,BW=H.clone().multiply(F0i[s]).multiply(B0[s]),pos=V(),q=Q(),sc=V();BW.decompose(pos,q,sc)
  b[s+'Arm'].updateWorldMatrix(true,true);const a=wp(b[s+'Arm']),d=pos.clone().sub(a),[l1,l2]=len[s].map(v=>v*k),D=min(d.length(),(l1+l2)*.9985),over=d.length()-D;d.normalize()
  const u=(l1*l1-l2*l2+D*D)/(2*D),h=sqrt(max(0,l1*l1-u*u)),pp=pole.clone();pp.addScaledVector(d,-pp.dot(d)).normalize();const el=a.clone().addScaledVector(d,u).addScaledVector(pp,h)
  aim(s+'Arm',s+'ForeArm',el.clone().sub(a));aim(s+'ForeArm',s+'Hand',a.clone().addScaledVector(d,D).sub(el))
  const fa=b[s+'ForeArm'],ha=b[s+'Hand'],ax=wp(ha).sub(wp(fa)).normalize();const rel=q.clone().multiply(wq(ha).invert()),tw=2*atan2(rel.x*ax.x+rel.y*ax.y+rel.z*ax.z,rel.w);let t2=tw;while(t2>Math.PI)t2-=2*Math.PI;while(t2<-Math.PI)t2+=2*Math.PI
  turnW(s+'ForeArm',ax,t2*twist);ha.quaternion.copy(wq(fa).invert().multiply(q));ha.updateWorldMatrix(false,true);return over}
 return {root,bones,mesh,reset,hand,grip,tips,tip,turn,turnW,aim,reach,face,wp,wq,frame,len}}

export const man=await loadMan();world.add(man.root)
// ================= acting. Call stand() first in every shot that shows him: it resets the whole pose =================
export const rootDir=(x,y,z)=>V(x,y,z).applyQuaternion(man.root.quaternion)            // direction in his frame -> world
export const near=(x,y,z)=>man.root.localToWorld(V(x,y,z))                             // point in his frame -> world (y from the floor; chest 1.25, eyes 1.64)
export function stand(x,z,yaw,t,sway=1){man.reset();man.root.position.set(x,GY,z);man.root.rotation.y=yaw;man.root.updateMatrixWorld(true);man.turn('Spine02',0,0,1,.012*sin(t*1.7)*sway);man.turn('Spine01',1,0,0,.010*sin(t*2.3+1)*sway)}   // yaw 0 = faces the camera, pi/2 = faces +x (right of the picture)
export function bend(p,y=0,r=0){for(const [b,k] of [['Spine02',.34],['Spine01',.33],['Spine',.33]]){if(p)man.turn(b,1,0,0,p*k);if(y)man.turn(b,0,1,0,y*k);if(r)man.turn(b,0,0,1,r*k)}}   // lean forward +, twist, tilt
export function headT(yaw,pitch,roll=0){man.turn('neck',0,1,0,yaw*.42);man.turn('neck',1,0,0,pitch*.4);man.turn('Head',0,1,0,yaw*.58);const h=rootDir(1,0,0).applyAxisAngle(V(0,1,0),yaw);man.turnW('Head',h,pitch*.6);if(roll)man.turnW('Head',rootDir(0,0,1).applyAxisAngle(V(0,1,0),yaw),roll)}   // + yaw to his left, + pitch down, + roll to his left shoulder
export function lookYP(w){const o=man.wp(man.bones.Head).add(V(0,.07,0)),d=w.clone().sub(o).applyQuaternion(man.root.quaternion.clone().invert());return [atan2(d.x,d.z),-atan2(d.y,hypot(d.x,d.z))]}
export function look(w,k=1,roll=0){const [y,p]=lookYP(w);headT(max(-1.25,min(1.25,y))*k,p*k,roll)}   // head turns to a world point
export function leftArm(a,f,open=0){man.aim('LeftArm','LeftForeArm',rootDir(...a));man.aim('LeftForeArm','LeftHand',rootDir(...f));if(open)man.aim('LeftHand','LeftHand',rootDir(0,1,0))}   // upper arm and forearm directions in his frame
export const LREL=[[.20,-1,.02],[.10,-1,.22]],LBENT=[[.25,-1,.05],[.0,-.72,.55]],LUP=[[.35,-.80,.45],[-.05,.85,.50]]   // left arm: hanging, relaxed bent, thrown up in surprise
export const holdPole=(x=-.55,y=-.5,z=-.65)=>rootDir(x,y,z)                            // where the right elbow points
// hand frame for a fist around a bar. c = point on the bar, toLittle = along the bar from thumb to little finger, palm = from the palm into the bar, r = bar radius
export function fist(c,toLittle,palm,r=.0205,tilt=.60,side='Right'){const m=side=='Right'?1:-1,L0=toLittle.clone().normalize(),P=palm.clone().addScaledVector(L0,-palm.dot(L0)).normalize(),A=L0.clone().cross(P).multiplyScalar(m*cos(tilt)).addScaledVector(L0,-sin(tilt)),L=P.clone().cross(A);return man.frame(A,L,P,c.clone().addScaledVector(P,-(r+.011)).addScaledVector(A,-.066).addScaledVector(L,.010*m))}
// general grip: hand point hp meets object point op, hand direction hd runs along object direction od, the palm looks towards `palm`. hp, hd in the hand frame (x to the fingertips, y to the little finger, z out of the palm), the rest in the object's own coordinates
export function grab(hp,hd,op,od,palm){const f=(a,z)=>{const x=a.clone().normalize(),w=z.clone().addScaledVector(x,-z.dot(x)).normalize();return new T.Matrix4().makeBasis(x,w.clone().cross(x),w)},Q=f(od,palm).multiply(f(hd,V(0,0,1)).transpose()),t=V(0,0,1);return Q.setPosition(op.clone().sub(hp.clone().applyMatrix4(Q)))}
// thin round things (pen, key, screw, match): held in the fist with the thumb on top. top = where the thumb presses, down = the way it hangs
export const CLICKER={up:{m:.02,p:1.30,d:.95,mf:.04,tl:.40,tv:.60,ti:.5},down:{m:.02,p:1.30,d:.95,mf:.04,tl:.40,tv:.60,ti:1.2}}
export function clicker(top,down,palm){const th=man.tip('Right',CLICKER.down),c=V(.066,-.010,.018);return grab(th.clone().add(V(0,.004,0)),c.sub(th),top,down,palm)}
// between thumb and index finger. c = the spot, along = the way the thing points away from the hand, palm = towards the thumb side
export function pinch(c,along,palm,gap=0){const a=man.tip('Right','pinch'),b=man.tip('Right','pinch','index'),m=a.clone().lerp(b,.5);return grab(m,V(1,-.25,.35),c,along,palm)}
// put a hand on something that has a hand frame in its own coordinates (from fist()). Move the object first, the arm follows
export function holdOn(obj,frame,{side='Right',pole,twist=.55}={}){obj.updateMatrixWorld(true);return man.reach(side,obj.matrixWorld.clone().multiply(frame),pole||holdPole(side=='Right'?-.55:.55),twist)}
// index fingertip on world point p. dir = the way the finger points, palm = the way the palm faces
export function touch(p,dir,palm,{side='Right',pole,twist=.55}={}){const m=side=='Right'?1:-1,[ta,tl,tp]=man.tips[side],A=dir.clone().normalize(),P=palm.clone().addScaledVector(A,-palm.dot(A)).normalize(),L=P.clone().cross(A);man.hand(side,'point');return man.reach(side,man.frame(A,L,P,p.clone().addScaledVector(A,-ta).addScaledVector(L,-tl*m).addScaledVector(P,-tp)),pole||holdPole(-.55*m),twist)}
export const shock={brow:1.5,wide:1.35,jaw:1.25},smile={brow:.6,smile:1,wide:.15},think={brow:-.1,wide:.1,frown:.9},curious={brow:.75,wide:.35},calm={}   // for man.face()
