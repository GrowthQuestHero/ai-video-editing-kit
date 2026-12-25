// Pressure cooker (outside + cutaway), open pot, gas stove, potatoes, steam. Generic shape, no brand, no lid text.
// Metres. The counter top is y = 0, the cooker stands on the right burner. Cutaway: everything in front of z = 0 opens (setOpen 0..1).
// Used by the pressure cooker Short (Dec 24, 2026); made to be reused for the rice cooker Short.
import {T,V,S,C,world,studio,std,mesh,group,cyl,tube,roundedBox,canvasTex,speckle,rand,grainTex,h01,cl,ease,mix,lin,pi,sin,cos,abs,min,max,floor,sqrt,exp} from 'kit'
export const rig=group(world)                                   // stove + pots. Lives in the kitchen or on the dark stage: toStage(true/false)
export const toStage=dark=>{(dark?studio:world).add(rig);floorS.visible=!!dark}
const floorS=mesh(new T.CylinderGeometry(1.1,1.1,.02,64),std({color:0x18222d,roughness:.38,metalness:.25}),[0,-.011,0],rig,false)
// ---------- materials ----------
const brushed=canvasTex(1024,256,(g,w,h)=>{g.fillStyle='#8c8c8c';g.fillRect(0,0,w,h);for(let i=0;i<1500;i++){const v=90+rand()*110|0;g.fillStyle=`rgba(${v},${v},${v},${.10+rand()*.22})`;g.fillRect(rand()*w,rand()*h,90+rand()*420,1)}},false)
export const ALU=std({color:0xc9ced3,metalness:.92,roughness:.62,roughnessMap:brushed,side:T.DoubleSide}),LID=std({color:0xd4d8dc,metalness:.94,roughness:.50,roughnessMap:brushed,side:T.DoubleSide}),STEEL=std({color:0xe3e7ea,metalness:1,roughness:.20,side:T.DoubleSide}),WEIGHT=std({color:0xb9c0c8,metalness:.95,roughness:.27,side:T.DoubleSide})
const CUTC=std({color:0xaab4bf,metalness:.25,roughness:.5,emissive:0x2a3138,emissiveIntensity:.5}),CUTT=std({color:0xc3cdd6,metalness:.25,roughness:.45,emissive:0x323a42,emissiveIntensity:.5}),CUTW=std({color:0x5f7389,metalness:.25,roughness:.45,emissive:0x28323c,emissiveIntensity:.5}),PINM=std({color:0xff9d2e,metalness:.2,roughness:.35,emissive:0x7a3600,emissiveIntensity:.45,side:T.DoubleSide})
const BAK=std({color:0x15161a,roughness:.42}),RUB=std({color:0x16171a,roughness:.7,emissive:0xff5a10,emissiveIntensity:0,side:T.DoubleSide})
// ---------- a turned body that can be opened: back half + front half that slides away + the two cut faces ----------
const PL=new T.Plane(V(0,0,1),0),PR=new T.Plane(V(0,0,1),0),opens=[]
let clipOn=true
function turned(prof,mat,cutMat,parent,seg=96){const pts=[...prof,prof[0]].map(p=>new T.Vector2(...p)),g=group(parent)
 const part=(a,l,m)=>{const q=new T.LatheGeometry(pts,l>4?seg:l>2?seg/2:seg/4,a,l);crease(q,pts.length);const U=q.attributes.uv;for(let i=0;i<U.count;i++){const u=U.getX(i);U.setX(i,l>4?Math.abs(1-Math.abs(4*u-2)):l>2?Math.abs(2*u-1):a>1?1-u:u)}const o=mesh(q,m,null,g);return o}
 const whole=part(pi,2*pi,mat),back=part(pi/2,pi,mat)                                              // back half: phi 90..270 (z < 0)
 const mr=mat.clone(),ml=mat.clone();mr.clippingPlanes=[PR];ml.clippingPlanes=[PL];const fr=part(0,pi/2,mr),fl=part(1.5*pi,pi/2,ml)
 const sg=new T.ShapeGeometry(new T.Shape(prof.map(p=>new T.Vector2(...p))),12),cm=cutMat.clone();cm.side=T.DoubleSide
 const cr=mesh(sg,cm,null,g,false),cL=mesh(sg,cm,null,g,false);opens.push({g,fr,fl,cr,cL,whole,back});return g}
// hard edges where the outline turns sharply, smooth elsewhere
function crease(g,n){const nn=g.toNonIndexed();nn.computeVertexNormals();const P=nn.attributes.position,N=nn.attributes.normal,M=new Map(),k=i=>[P.getX(i),P.getY(i),P.getZ(i)].map(v=>Math.round(v*2e5)).join();for(let i=0;i<P.count;i++){const q=k(i);if(!M.has(q))M.set(q,[]);M.get(q).push(i)}
 const O=N.array.slice(),a=V(),b=V(),s=V();for(const L of M.values())for(const i of L){a.fromArray(O,i*3);s.set(0,0,0);for(const j of L){b.fromArray(O,j*3);if(a.dot(b)>.72)s.add(b)}const h=Math.hypot(P.getX(i),P.getZ(i));if(h>1e-6){const tx=P.getZ(i)/h,tz=-P.getX(i)/h,d=s.x*tx+s.z*tz;s.x-=d*tx;s.z-=d*tz}s.normalize();N.setXYZ(i,s.x,s.y,s.z)}g.copy(nn)}
// 0 = closed, 1 = the whole front half is gone. yaw = how far the whole rig is turned
export function setOpen(k){const th=k*pi/2;for(const o of opens){o.whole.visible=k<=.004;o.back.visible=k>.004;o.fr.visible=o.fl.visible=k>.004&&k<.999;o.cr.visible=o.cL.visible=k>.004;o.cr.rotation.y=-(pi/2-th);o.cL.rotation.y=-(pi/2+th)}
 for(const c of [cooker,openPot]){}clipFor(th);inner.visible=innerP.visible=k>.004;holeD.visible=k<.004}
let TH=0;function clipFor(th){TH=th}
// clip planes are in world space and the two pots stand on different spots, so each body gets its own copy
function placePlanes(){for(const o of opens){const c=o.g.getWorldPosition(V());for(const [m,s] of [[o.fr,1],[o.fl,-1]]){const n=V(s*cos(TH),0,-sin(TH)),P=m.material.clippingPlanes[0]===PR||m.material.clippingPlanes[0]===PL?(m.material.clippingPlanes=[new T.Plane()])[0]:m.material.clippingPlanes[0];P.setFromNormalAndCoplanarPoint(n,c);if(TH<.004)P.constant+=9}}}
export const finish=()=>{rig.updateMatrixWorld(true);placePlanes();steam.end()}
// ---------- stove ----------
export const TOPY=.092,BX=.155                                  // height of the pan supports, burners at x = -BX and +BX
const stove=group(rig);{const st=std({color:0xd9dde1,metalness:.95,roughness:.26,roughnessMap:brushed}),b=mesh(roundedBox(.66,.052,.36,.012,10),st,[0,.040,0],stove);for(const x of [-.29,.29])for(const z of [-.14,.14])mesh(cyl(.014,.017,.016,20),BAK,[x,.008,z],stove)
 for(const s of [-1,1]){mesh(cyl(.092,.096,.004,60),std({color:0x9ea6ad,metalness:.9,roughness:.35}),[s*BX,.067,0],stove);mesh(cyl(.030,.036,.013,40),std({color:0xb08a3e,metalness:.85,roughness:.4}),[s*BX,.074,0],stove);mesh(cyl(.021,.026,.005,40),BAK,[s*BX,.082,0],stove)
  for(let i=0;i<4;i++){const a=pi/4+i*pi/2,g=group(stove,[s*BX,0,0]);g.rotation.y=a;mesh(new T.BoxGeometry(.062,.006,.007),BAK,[.062,TOPY-.003,0],g);mesh(new T.BoxGeometry(.007,.024,.007),BAK,[.092,.078,0],g)}
  mesh(new T.TorusGeometry(.094,.0035,8,60),BAK,[s*BX,.069,0],stove).rotation.x=pi/2
  const kn=group(stove,[s*BX,.040,.182]);const k1=mesh(cyl(.019,.021,.016,32),BAK,[0,0,.006],kn);k1.rotation.x=pi/2;mesh(roundedBox(.007,.034,.014,.003,3),std({color:0x2a2c31,roughness:.4}),[0,0,.018],kn).rotation.z=.5}}
// ---------- flames: small blue tongues, they flicker with t ----------
const flameG=new T.ConeGeometry(.0052,.030,10,1,true);flameG.translate(0,.012,0)
const flM=new T.MeshBasicMaterial({color:0x3f8bff,transparent:true,opacity:.80,depthWrite:false,blending:T.AdditiveBlending,toneMapped:false}),flM2=new T.MeshBasicMaterial({color:0xbfe2ff,transparent:true,opacity:.9,depthWrite:false,blending:T.AdditiveBlending,toneMapped:false})
const FN=22,flames=[-1,1].map(s=>[new T.InstancedMesh(flameG,flM,FN),new T.InstancedMesh(flameG,flM2,FN)].map(m=>{m.position.set(s*BX,.074,0);m.frustumCulled=false;rig.add(m);return m}))
export function setFlames(t,left,right){const m=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();[left,right].forEach((on,j)=>flames[j].forEach((f,l)=>{f.visible=on>0;for(let i=0;i<FN;i++){const a=i/FN*2*pi,w=1+.22*sin(t*31+i*2.4+j)+.14*sin(t*47+i*5.1),r=.034+(l?0:.004);e.set(0,-a,-.95);q.setFromEuler(e);m.compose(V(r*cos(a),.002,r*sin(a)),q,V(l?.45:1,(l?.55:1)*w*on,l?.45:1));f.setMatrixAt(i,m)}f.instanceMatrix.needsUpdate=true}))}
// ---------- the cooker. Its own frame: base at y = 0 ----------
export const cooker=group(rig,[BX,TOPY,0])
const body=group(cooker),lidG=group(cooker);export const weight=group(cooker)
turned([[.0,.0],[.096,0],[.106,.004],[.111,.014],[.111,.118],[.1095,.127],[.105,.1345],[.098,.1385],[.0915,.1385],[.0905,.1365],[.0915,.1345],[.097,.1340],[.1015,.1305],[.1045,.124],[.1052,.116],[.1052,.016],[.101,.009],[.095,.0062],[0,.0062]],ALU,CUTC,body)
export const ring=turned([[.0925,.1335],[.0968,.1333],[.0998,.1300],[.0990,.1272],[.0935,.1268],[.0918,.1295]],RUB,RUB,lidG)
const HR=.0028                                                  // radius of the vent hole
turned([[HR,.1545],[.012,.1560],[.034,.1545],[.058,.1500],[.074,.1440],[.082,.1375],[.0865,.1310],[.0925,.1266],[.1005,.1262],[.1005,.1236],[.0915,.1238],[.0838,.1282],[.0790,.1352],[.0715,.1414],[.0565,.1472],[.0335,.1518],[HR,.1530]],LID,CUTC,lidG)
turned([[HR,.1512],[.0066,.1512],[.0066,.1558],[.0088,.1562],[.0088,.1590],[.0062,.1596],[.0062,.1712],[.0052,.1722],[.0036,.1722],[HR,.1706]],STEEL,CUTT,lidG,64);const holeD=mesh(cyl(.00272,.00272,.018,24),new T.MeshBasicMaterial({color:0x020305}),[0,.1608,0],lidG,false)   // the little chimney with the hole
export const HOLE=V(0,.1722,0),GAP=V(0,.1612,.0135)             // top of the hole, and the gap under the weight (cooker frame)
// weight: heavy cap with a skirt around the chimney, a pin in the middle that plugs the hole
turned([[.0,.2040],[.0095,.2036],[.0142,.2018],[.0164,.1985],[.0168,.1890],[.0160,.1868],[.0140,.1856],[.0136,.1780],[.0142,.1770],[.0142,.1745],[.0136,.1735],[.0136,.1625],[.0128,.1614],[.0100,.1614],[.0096,.1622],[.0096,.1795],[.0085,.1806],[0,.1806]],WEIGHT,CUTW,weight,72)
turned([[0,.1810],[.0046,.1810],[.0046,.1752],[.0028,.1706],[.0010,.1664],[0,.1660]],PINM,PINM,weight,48)
mesh(tube([[-.0062,.2030,0],[-.0066,.2105,0],[-.0050,.2128,0],[0,.2132,0],[.0050,.2128,0],[.0066,.2105,0],[.0062,.2030,0]],.00125,50,10),STEEL,null,weight)
// handles point to the back right, so they never hide the cutaway
const hd=group(cooker);hd.rotation.y=.42;{mesh(roundedBox(.034,.022,.030,.004,5),ALU,[.118,.112,0],hd);const h=mesh(roundedBox(.150,.024,.030,.010,10),BAK,[.205,.113,0],hd);h.rotation.z=.03
 const l=mesh(roundedBox(.150,.022,.026,.009,10),BAK,[.203,.141,0],hd);l.rotation.z=.03;mesh(roundedBox(.110,.006,.016,.0025,6),STEEL,[.082,.158,0],hd).rotation.z=-.13;mesh(roundedBox(.016,.014,.024,.003,5),STEEL,[.026,.160,0],hd);mesh(cyl(.004,.004,.030,16),STEEL,[.128,.148,0],hd)}
{const s=group(cooker,[-.048,.1515,-.030]);s.rotation.z=.12;mesh(cyl(.0085,.0085,.005,6),STEEL,[0,.002,0],s);mesh(cyl(.0045,.005,.004,20),std({color:0x8d6b32,metalness:.8,roughness:.4}),[0,.006,0],s)}   // safety plug
for(const s of [-1])mesh(roundedBox(.030,.014,.036,.006,6),BAK,[s*.124,.112,0],cooker)
export const glowRing=k=>opens.filter(o=>o.g===ring).forEach(o=>o.g.traverse(m=>{if(m.isMesh){m.material.emissiveIntensity=1.7*k;m.material.color.setHex(0x16171a).lerp(new T.Color(0xff8a2a),.8*k)}}))
// lift in metres, wobble 0..1. The pin always stays in or right above the hole: it never flies off
export function setWeight(t,lift=0,wob=0,show=true){weight.visible=show;const a=wob*.055*sin(t*61),b=wob*.045*cos(t*53);weight.position.set(wob*.00035*sin(t*47),lift+wob*lift*.16*sin(t*71),wob*.0003*cos(t*43));weight.rotation.set(b,wob*.10*sin(t*9),a);const pv=.168;weight.position.x+=pv*sin(a);weight.position.y+=pv*(1-cos(a));weight.position.z-=pv*sin(b)}
// ---------- the open pot on the left burner ----------
export const openPot=group(rig,[-BX,TOPY,0])
turned([[0,0],[.094,0],[.104,.005],[.108,.016],[.108,.126],[.117,.131],[.1165,.1335],[.1065,.1290],[.1045,.124],[.1045,.018],[.100,.009],[.093,.005],[0,.005]],STEEL,CUTC,openPot)
for(const s of [-1,1]){const h=mesh(new T.TorusGeometry(.022,.0035,10,30,pi),STEEL,[s*.108,.104,0],openPot);h.rotation.set(pi/2,0,s>0?-pi/2:pi/2)}
// ---------- inside: water, potatoes, bubbles ----------
const WAT=new T.MeshPhysicalMaterial({color:0x3fa4e8,emissive:0x0d4f86,emissiveIntensity:.55,roughness:.08,transparent:true,opacity:.17,depthWrite:false,side:T.DoubleSide}),WS=new T.MeshPhysicalMaterial({color:0x9adcff,emissive:0x2a7ab4,emissiveIntensity:.45,roughness:.12,transparent:true,opacity:.62,depthWrite:false,side:T.DoubleSide})
export const inner=group(cooker),innerP=group(openPot)
export const WATER=.074                                         // water level in the cooker: a bit over half, never above two thirds
function waterIn(g,R,y0,y1){const f=mesh(new T.PlaneGeometry(2*R,y1-y0,60,1),WAT.clone(),[0,(y0+y1)/2,-.0006],g,false),s=mesh(new T.CircleGeometry(R,48,0,pi),WS.clone(),[0,y1,0],g,false);s.rotation.x=-pi/2;f.renderOrder=3;s.renderOrder=2;const p=f.geometry.attributes.position,p0=p.array.slice(),q=s.geometry.attributes.position,q0=q.array.slice()
 return (t,k)=>{for(let i=0;i<p.count;i++){const x=p0[i*3];if(p0[i*3+1]>0)p.setY(i,p0[i*3+1]+k*wave(x,0,t))}p.needsUpdate=true;for(let i=0;i<q.count;i++)q.setZ(i,k*wave(q0[i*3],-q0[i*3+1],t));q.needsUpdate=true}}
const wave=(x,z,t)=>.0016*sin(x*95+t*13)+.0013*sin(x*151-t*17+z*60)+.0009*sin(x*233+t*23+z*90)
const wC=waterIn(inner,.1050,.0064,WATER),wP=waterIn(innerP,.1043,.0052,WATER)
// potato = two halves, so it can break open. soft 0..1
const skinT=canvasTex(512,256,(g,w,h)=>{g.fillStyle='#cf8f48';g.fillRect(0,0,w,h);speckle(g,w,h,6000,.10,40,230);for(let i=0;i<46;i++){g.fillStyle=`rgba(96,60,24,${.2+rand()*.35})`;g.beginPath();g.ellipse(rand()*w,rand()*h,2+rand()*5,1+rand()*2,rand()*3,0,7);g.fill()}}),SKIN=std({map:skinT,roughness:.72,emissive:0x8a4a10,emissiveIntensity:.5}),FLESH=std({color:0xffd07c,roughness:.95,emissive:0xb06410,emissiveIntensity:.42,bumpMap:grainTex,bumpScale:1.2})
function potato(a,b,c,sd,parent,at,rot=0){const G=group(parent,at);G.rotation.set(.1,rot,0);const H=[-1,1].map(s=>{const h=group(G),n=(x,y,z)=>1+.05*sin(3*x/a+sd)+.05*cos(2.6*y/b+sd*2)+.04*sin(4*z/c+sd*3),g=new T.SphereGeometry(1,40,28,s<0?pi/2:-pi/2,pi),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)*a,y=p.getY(i)*b,z=p.getZ(i)*c,k=n(x,y,z);p.setXYZ(i,x*k,y*k,z*k)}g.computeVertexNormals();
   const S0=mesh(g,SKIN,null,h),cp=new T.RingGeometry(.001,1,40,9),q=cp.attributes.position;for(let i=0;i<q.count;i++){const z=q.getX(i)*c,y=q.getY(i)*b,k=n(0,y,z)*.985,r=Math.hypot(q.getX(i),q.getY(i));q.setXYZ(i,s*-.0006+(r<.95?s*(.0007+.0012*sin(z*620+sd*3)*sin(y*710+sd)+.0009*sin(z*1500+y*900+s)*sin(y*1700-z*400)):0),y*k,z*k)}cp.computeVertexNormals();const F=FLESH.clone();F.side=T.DoubleSide;mesh(cp,F,null,h);return h})
 return {G,at:V(...at),b,soft(k,t=0){H.forEach((h,i)=>{const s=i?1:-1;h.rotation.z=s*(s*rot>0?.62:.98)*k;h.position.set(-s*.0060*k,-.004*k,0)});G.scale.set(1+.06*k,1-.10*k,1+.04*k);G.rotation.x=.1+.62*k;G.position.z-=.010*k;},jig(t,w){G.position.copy(at.isVector3?at:V(...at)).add(V(.0011*sin(t*7+sd),.0016*abs(sin(t*9+sd*2)),0).multiplyScalar(w));G.rotation.z=.05*w*sin(t*6+sd)}}}
export const potC=[potato(.031,.0225,.024,1,inner,[-.056,.0300,-.034],.25),potato(.034,.0245,.026,2.2,inner,[.012,.0315,-.030],-.15),potato(.027,.0210,.023,3.1,inner,[.070,.0285,-.038],.35),potato(.026,.021,.022,4.4,inner,[-.020,.028,-.075],.8)]
export const potP=[potato(.031,.0225,.024,1,innerP,[-.056,.0290,-.034],.25),potato(.034,.0245,.026,2.2,innerP,[.012,.0305,-.030],-.15),potato(.027,.0210,.023,3.1,innerP,[.070,.0275,-.038],.35),potato(.026,.021,.022,4.4,innerP,[-.020,.027,-.075],.8)]
const BN=90,bubG=new T.SphereGeometry(1,12,10),bubM=new T.MeshPhysicalMaterial({color:0xffffff,emissive:0xa9dcff,emissiveIntensity:.55,roughness:.05,transparent:true,opacity:.72,depthWrite:false}),bub=[inner,innerP].map(g=>{const m=new T.InstancedMesh(bubG,bubM,BN);m.frustumCulled=false;m.renderOrder=4;g.add(m);return m}),MM=new T.Matrix4(),Q0=new T.Quaternion()
// boil(t, how hard in the cooker, how hard in the open pot)
export function boil(t,kc=1,kp=1){wC(t,kc);wP(t,kp);potC.forEach(p=>p.jig(t,kc));potP.forEach(p=>p.jig(t,kp));bub.forEach((m,j)=>{const k=j?kp:kc;for(let i=0;i<BN;i++){const L=.45+.35*h01(i,3),x=t/L+h01(i,1),n=floor(x),u=x-n,a=h01(i+n*17,5)*pi,r=.098*sqrt(h01(i+n*13,7)),y=mix(.010,WATER-.001,u**1.15),s=(.0011+.0027*h01(i+n*7,9))*(.55+.6*u)*(i<BN*min(1,k)?1:0);MM.compose(V(-r*cos(a)+.002*sin(t*14+i),y,-.004-r*sin(a)*.9),Q0,V(s,s,s));m.setMatrixAt(i,MM)}m.instanceMatrix.needsUpdate=true})}
// ---------- small orange arrows: the steam pushes on every side ----------
const ag=(()=>{const s=new T.Shape();[[0,.5],[.36,.08],[.15,.08],[.15,-.5],[-.15,-.5],[-.15,.08],[-.36,.08]].forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));const g=new T.ExtrudeGeometry(s,{depth:.16,bevelEnabled:true,bevelSize:.04,bevelThickness:.04,bevelSegments:2});g.translate(0,0,-.08);return g})(),PUSH=[]
const pushM=std({color:0xff7a22,emissive:0xff4a00,emissiveIntensity:.55,roughness:.4});for(const [x,y,a] of [[-.080,.086,pi/2],[-.080,.106,pi/2],[.080,.086,-pi/2],[.080,.106,-pi/2],[-.052,.122,.12],[-.022,.128,0],[.022,.128,0],[.052,.122,-.12],[-.045,.093,pi],[0,.092,pi],[.045,.093,pi]]){const m=mesh(ag,pushM,[x,y,-.012],inner,false);m.rotation.z=a;PUSH.push({m,x,y,a})}
export function push(t,k,s=.022){PUSH.forEach(({m,x,y,a},i)=>{m.visible=k>.02;const p=.5+.5*sin(t*15+i*.7),q=k*(1+.12*p);m.scale.set(s*q,s*q,s*q);m.position.set(x-sin(a)*(.0045*p),y+cos(a)*(.0045*p),-.012)})}
// ---------- steam ----------
const puffT=canvasTex(256,256,(g,w,h)=>{for(let i=0;i<90;i++){const a=rand()*7,r=rand()**.7*62,x=128+r*cos(a),y=128+r*sin(a),R=18+rand()*38,q=g.createRadialGradient(x,y,0,x,y,R),v=205+rand()*50|0;q.addColorStop(0,`rgba(${v},${v},${v},.16)`);q.addColorStop(1,`rgba(${v},${v},${v},0)`);g.fillStyle=q;g.fillRect(0,0,w,h)}},false)
export class Puffs{constructor(n,parent=S){const g=new T.InstancedBufferGeometry(),b=new T.PlaneGeometry(1,1);g.index=b.index;g.setAttribute('position',b.attributes.position);g.setAttribute('uv',b.attributes.uv);this.a=new T.InstancedBufferAttribute(new Float32Array(n*4),4);this.b=new T.InstancedBufferAttribute(new Float32Array(n*2),2);g.setAttribute('pA',this.a);g.setAttribute('pB',this.b);this.g=g;this.max=n
  this.m=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{map:{value:puffT},tint:{value:new T.Color(1,1,1)}},vertexShader:'attribute vec4 pA;attribute vec2 pB;varying vec2 vU;varying float vA;void main(){vU=uv;vA=pB.x;float c=cos(pB.y),s=sin(pB.y);vec4 p=viewMatrix*vec4(pA.xyz,1.);p.xy+=mat2(c,s,-s,c)*position.xy*pA.w;gl_Position=projectionMatrix*p;}',fragmentShader:'uniform sampler2D map;uniform vec3 tint;varying vec2 vU;varying float vA;void main(){vec4 q=texture2D(map,vU);float a=q.a*vA*smoothstep(.5,.25,length(vU-.5));if(a<.004)discard;gl_FragColor=vec4(tint*mix(.78,1.,q.r),a);}'}));this.m.frustumCulled=false;this.m.renderOrder=20;parent.add(this.m);this.n=0}
 begin(){this.n=0}
 add(p,size,al,rot){if(al<.004||this.n>=this.max)return;const i=this.n++;this.a.setXYZW(i,p.x,p.y,p.z,size);this.b.setXY(i,al,rot)}
 end(){this.g.instanceCount=this.n;this.a.needsUpdate=this.b.needsUpdate=true;this.m.visible=this.n>0}}
export const steam=new Puffs(900)
const ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}
// steam that shoots out sideways from under the weight. power(t) = 0..1 at second t. It is clear right at the metal and turns white further out
export function jets(t,power,{n=300,L=.50,reach=.30,clear=.010,sp=.30,al=.62}={}){const o=cooker.localToWorld(V(0,.1612,0));for(let i=0;i<n;i++){const x=t/L+i/n+h01(i,2)*.5,k=floor(x),u=x-k,b=t-u*L,P=power(b);if(P<=.01)continue;const h=h01(i+k*31,4),side=h<.42?0:h<.84?pi:h01(i+k*7,8)*2*pi,w=(h01(i+k*11,6)-.5),az=side+w*2*sp*(h<.84?1:.3),d=.0135+reach*P*(1-(1-u)**1.7),y=(h01(i+k*3,5)-.42)*d*.24+.10*u*u*reach/.30*.55
  steam.add(V(o.x+d*cos(az),o.y+y+.0004,o.z+d*sin(az)),.006+d*.46*(.7+.6*h01(i,9)),P*al*ss(.0135+clear*.5,.0135+clear*3.6,d)*(1-u)**1.15*(h<.84?1:.45),h01(i,1)*6.3+u*2)}}
// soft cloud rising from a spot (world point). rate 0..1
export function rise(t,p,k,{n=46,L=1.5,h=.26,r=.05,size=.10,al=.20,lean=.02}={}){if(k<=.01)return;for(let i=0;i<n;i++){const x=t/L+i/n,c=floor(x),u=x-c,a=h01(i+c*13,2)*2*pi,q=r*sqrt(h01(i+c*5,3));steam.add(V(p.x+q*cos(a)*(1+u)+lean*sin(u*4+i),p.y+h*u,p.z+q*sin(a)*(1+u)*.7),size*(.35+u),k*al*ss(0,.18,u)*(1-u)**1.2,h01(i,1)*6.3+u*1.4)}}
// steam inside the cooker above the water (cutaway)
export function fog(t,k,{n=70,al=.13}={}){if(k<=.01)return;const o=cooker.getWorldPosition(V());for(let i=0;i<n;i++){const L=1.1,x=t/L+i/n+h01(i,2),c=floor(x),u=x-c,X=(h01(i+c*7,3)-.5)*.17,y=mix(WATER+.004,.140-abs(X)*.20,u);steam.add(V(o.x+X+.004*sin(t*5+i),o.y+y,o.z-.010-.05*h01(i+c*3,4)),.034+.020*h01(i,6),k*al*sin(pi*u)**.7,h01(i,1)*6+t*.8)}}
// little light-blue dashes: the clear steam. mode 'plug' = pressing on the pin from below, 'out' = up the hole, around, out under the weight
const DN=110,dg=new T.CapsuleGeometry(.00042,.0024,3,8),dashM=new T.MeshBasicMaterial({color:0x9fe6ff,transparent:true,opacity:.92,depthWrite:false,toneMapped:false}),dash=new T.InstancedMesh(dg,dashM,DN);dash.frustumCulled=false;dash.renderOrder=6;cooker.add(dash);const YA=V(0,1,0)
const pathOut=(u,s)=>{const P=[[0,.128],[.0012,.150],[.0014,.1700],[.0040,.1757],[.0079,.1752],[.0082,.1690],[.0081,.1640],[.0098,.1600],[.0150,.1590],[.0230,.1602]],x=cl(u)*(P.length-1),i=min(P.length-2,floor(x)),f=x-i;return [mix(P[i][0],P[i+1][0],f)*s,mix(P[i][1],P[i+1][1],f)]}
export function dashes(t,mode,k=1,lift=0){dash.visible=!!mode&&k>.01;if(!dash.visible)return;for(let i=0;i<DN;i++){const s=i%2?1:-1,on=h01(i,8)<k?1:0;let a,b,z;if(mode=='plug'){const L=.30,x=t/L+h01(i,1),n=floor(x),u=x-n,wide=h01(i+n*3,2);const x0=(wide-.5)*.030,x1=(wide-.5)*.0040,q=ease(min(1,u*1.25)),y=mix(.128,.1655,u);a=[mix(x0,x1,q),y];b=[mix(x0,x1,ease(min(1,(u+.05)*1.25))),y+.002];z=-.0008}
  else if(mode=='up'){const L=.26,x=t/L+h01(i,1),n=floor(x),u=x-n,w=(h01(i+n*3,2)-.5),y=mix(.120,.186,u),q=x0=>x0<.150?mix(.030,.0040,cl((x0-.120)/.030)):x0<.172?.0040:.0040+(x0-.172)*.5;a=[w*q(y),y];b=[w*q(y+.002),y+.002];z=-.0008}
  else{const L=.34,x=t/L+i/DN,u=x-floor(x);a=pathOut(u,s);b=pathOut(u+.02,s);z=-.0008-.0010*h01(i,4)}
  const d=V(b[0]-a[0],b[1]-a[1],0).normalize();MM.compose(V(a[0]+(mode=='out'?s*.0003*(h01(i,5)-.5):0),a[1],z),new T.Quaternion().setFromUnitVectors(YA,d),V(on,on,on));dash.setMatrixAt(i,MM)}dash.instanceMatrix.needsUpdate=true}
// everything off / closed: call it first in every shot
export function resetRig({dark=false,open=0,pot=false,t=0,left=0,right=1}={}){toStage(dark);openPot.visible=pot;setOpen(open);setWeight(t,0,0,true);glowRing(0);push(t,0);dashes(t,null);setFlames(t,left,right);boil(t,1,1);potC.forEach(p=>p.soft(0));potP.forEach(p=>p.soft(0));steam.begin();finish()}
export const W3=(x,y,z=0)=>cooker.localToWorld(V(x,y,z))
