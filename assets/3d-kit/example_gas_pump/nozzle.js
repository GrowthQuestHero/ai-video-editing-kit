// Object of the gas pump Short: a petrol nozzle. N = the whole nozzle, ext = its outside, cutG = its cutaway with the shut-off mechanism, neckG = filler neck in section
import {T,V,S,mesh,std,M,shape,sweep,ribbon,dbl,roundedBox,rand,cl,ease,mix,e,lin,pi,sin,cos,abs,min,max,hypot,atan2,sqrt,exp,floor,h01} from 'kit'
import {MOUTH,dW,RN,mk,sfs} from 'gas_station'
import {fist} from 'character'
import {K} from './moments.js'
export const N=new T.Group();S.add(N);export const PIT=-25*pi/180
export const ext=new T.Group(),cutG=new T.Group();N.add(ext,cutG)
const outline=[[-.212,-.006],[-.048,-.006],[-.040,-.034],[.085,-.034],[.100,-.0225],[.100,.003],[.096,.040],[.088,.046],[-.034,.046],[-.044,.030],[-.212,.030]]
const ZN=new T.Plane(V(0,0,-1),0)   // keeps z<0
// spout centre line
const spoutPt=[];{const A=25*pi/180,r=.07;for(let i=0;i<=4;i++)spoutPt.push([.094+.006*i/4,-.010,0]);for(let i=1;i<=14;i++){const a=A*i/14;spoutPt.push([.1+r*sin(a),-.010-r*(1-cos(a)),a])}
 const [x,y]=spoutPt.at(-1);for(let i=1;i<=60;i++)spoutPt.push([x+.2*i/60*cos(A),y-.2*i/60*sin(A),A])}
const offs=(o,arr=spoutPt)=>arr.map(([x,y,a])=>V(x+o*sin(a),y+o*cos(a),0))
export const TIP=V(spoutPt.at(-1)[0],spoutPt.at(-1)[1],0),HOLEi=spoutPt.length-1-6   // hole 20 mm from the tip
export const HOLE=offs(.0112)[HOLEi]
// exterior shell
const shellG=new T.ExtrudeGeometry(shape(outline),{depth:.018,bevelEnabled:true,bevelThickness:.012,bevelSize:.0045,bevelSegments:8,curveSegments:8});shellG.translate(0,0,-.009)
const bodyOut=outline.slice(1,10),bodyG=new T.ExtrudeGeometry(shape(bodyOut),{depth:.026,bevelEnabled:true,bevelThickness:.011,bevelSize:.0045,bevelSegments:8});bodyG.translate(0,0,-.013)
const handleX=T=>0
const mkHandle=(mat,p)=>{const g=new T.CylinderGeometry(.0205,.0205,.17,40);g.rotateZ(pi/2);const o=mesh(g,mat,[-.128,.012,0],p);return o}
mesh(bodyG,M.cover,null,ext);mkHandle(M.blk,ext)
for(let i=0;i<9;i++){const g=new T.TorusGeometry(.0205,.0011,8,40);g.rotateY(pi/2);mesh(g,M.blk,[-.19+i*.014,.012,0],ext)}
{const g=new T.CylinderGeometry(.0262,.0262,.022,6);g.rotateZ(pi/2);mesh(g,M.steel,[-.222,.012,0],ext)
 const cap=mesh(new T.CylinderGeometry(.021,.023,.008,40),M.blk,[.066,.053,0],ext);mesh(new T.CylinderGeometry(.013,.013,.006,40),M.steel,[-.01,.052,0],ext)
 const col=new T.CylinderGeometry(.0155,.017,.016,40);col.rotateZ(pi/2);mesh(col,M.steel,[.108,-.0103,0],ext)}
const spExt=mesh(sweep(offs(0),.0115,0,2*pi,40),dbl(M.chrome),null,ext),spIn=mesh(sweep(offs(0),.0099,0,2*pi,32),M.dark,null,ext)
const dirS=V(cos(-PIT),-sin(-PIT),0)   // local spout direction
{const r=mesh(new T.RingGeometry(.0099,.0115,40),dbl(M.chrome),[TIP.x,TIP.y,0],ext);r.lookAt(TIP.clone().add(dirS));mesh(new T.CylinderGeometry(.0009,.0009,.001,8),M.steel,[0,0,0],ext).visible=false}
// the hole, seen from outside
const holeO=new T.Group();holeO.position.copy(HOLE);holeO.rotation.z=PIT;ext.add(holeO)
{mesh(new T.CylinderGeometry(.0026,.0026,.0012,28),std({color:0x020304,roughness:1}),[0,.0002,0],holeO,false);const r=mesh(new T.TorusGeometry(.0028,.00045,10,32),M.steel,[0,.0006,0],holeO);r.rotation.x=pi/2}
const haloM=new T.MeshBasicMaterial({color:0x4fd8ff,transparent:true,opacity:0,depthTest:false,toneMapped:false});const halo=mesh(new T.TorusGeometry(.0055,.0005,10,48),haloM,[0,.0012,0],holeO,false);halo.rotation.x=pi/2;halo.renderOrder=9
// guard and hose (shared by both views)
const shared=new T.Group();N.add(shared)
{const g=new T.CatmullRomCurve3([V(.078,-.036,0),V(.070,-.070,0),V(.035,-.088,0),V(-.06,-.092,0),V(-.15,-.084,0),V(-.196,-.055,0),V(-.204,-.004,0)]);mesh(new T.TubeGeometry(g,80,.0052,14),M.blk,null,shared)}
// lever
const lever=new T.Group();N.add(lever)
{const s=shape([[.008,-.004],[.008,.003],[-.02,.0035],[-.1,.0035],[-.2,.0035],[-.232,-.003],[-.236,-.0085],[-.2,-.0035],[-.1,-.0035],[-.02,-.0045]]);const g=new T.ExtrudeGeometry(s,{depth:.012,bevelEnabled:true,bevelThickness:.002,bevelSize:.0012,bevelSegments:3});g.translate(0,0,-.006);mesh(g,M.lever,null,lever)
 const p=new T.CylinderGeometry(.003,.003,.02,20);p.rotateX(pi/2);mesh(p,M.steel,[0,0,0],lever)}
// ---------- the cutaway body ----------
const top=[[-.212,.030],[-.212,.022],[-.032,.022],[-.032,.036],[.012,.036],[.012,.003],[.001,.003],[.001,-.002],[.012,-.002],[.030,-.0112],[.038,-.0112],[.052,-.003],
 [.0602,-.0026],[.0602,-.0004],[.0578,-.0004],[.0578,.0044],[.0602,.0044],[.0602,.0056],[.0718,.0056],[.0718,.0044],[.0742,.0044],[.0742,-.0004],[.0718,-.0004],[.0718,-.0018],[.0873,-.0006],[.100,-.0001],[.100,.003],[.096,.040],[.088,.046],[-.034,.046],[-.044,.030]]
const airH=[[.048,.008],[.084,.008],[.084,.0283],[.0873,.0283],[.0873,-.0003],[.0937,0],[.0937,.0347],[.084,.0347],[.084,.036],[.048,.036],[.048,.0347],[.031,.0347],[.031,-.0109],[.037,-.0109],[.037,.0283],[.048,.0283]]
const bot=[[-.212,-.006],[-.212,.002],[-.032,.002],[-.032,.003],[-.021,.003],[-.021,-.002],[-.030,-.002],[-.030,-.026],[.006,-.026],[.030,-.0158],[.038,-.0158],[.052,-.022],[.100,-.0199],[.100,-.0225],[.085,-.034],[-.040,-.034],[-.048,-.006]]
const DEP=.018,xo={depth:DEP,bevelEnabled:false}
{for(const s of [shape(top,[airH]),shape(bot)]){const g=new T.ExtrudeGeometry(s,xo);g.translate(0,0,-DEP);mesh(g,M.cut,null,cutG)}
 const backp=mesh(new T.ShapeGeometry(shape(outline)),std({color:0x4d545e,roughness:.7,metalness:.2}),[0,0,-DEP+.0004],cutG)
 const ab=mesh(new T.ShapeGeometry(shape(airH)),std({color:0x1c6d8c,emissive:0x0c4a63,emissiveIntensity:.7,roughness:.6}),[0,0,-DEP*.55],cutG)
 // red cover in section: rim around the metal
 const rimT=[[-.212,.0345],[-.212,.0305],[-.0445,.0305],[-.0343,.0465],[.0882,.0465],[.0965,.0402],[.1005,.0032],[.1005,.0016],[.1045,.0016],[.1045,.004],[.1005,.0415],[.090,.0505],[-.0365,.0505],[-.0475,.0345]]
 const rimB=[[-.052,-.0105],[-.0445,-.0385],[.087,-.0385],[.1045,-.0245],[.1045,-.0218],[.1005,-.0218],[.1005,-.0227],[.0852,-.0345],[-.0404,-.0345],[-.0484,-.0065],[-.212,-.0065],[-.212,-.0105]]
 for(const q of [rimT,rimB]){const g=new T.ExtrudeGeometry(shape(q),xo);g.translate(0,0,-DEP+.0006);mesh(g,M.cover,null,cutG)}
 mesh(new T.ShapeGeometry(shape([[.048,.008],[.084,.008],[.084,.0205],[.048,.0205]])),std({color:0x3a4048,roughness:.7}),[0,0,-DEP*.5],cutG)
 for(const x of [.0487,.0833])mesh(new T.BoxGeometry(.0030,.0052,.016),M.steel,[x,.0205,-.007],cutG)}
// fuel in the body
const cav=[[-.212,.0022],[-.032,.0022],[-.032,.0032],[-.021,.0032],[-.021,-.0022],[-.0298,-.0022],[-.0298,-.0258],[.006,-.0258],[.030,-.0156],[.038,-.0156],[.052,-.0218],[.098,-.0198],[.098,-.0004],[.0718,-.002],[.052,-.0032],[.038,-.0114],[.030,-.0114],[.012,-.0022],[.001,-.0022],[.001,.0032],[.0118,.0032],[.0118,.0358],[-.0318,.0358],[-.0318,.0218],[-.212,.0218]]
const fbM=M.fuel.clone();mesh(new T.ShapeGeometry(shape(cav)),fbM,[0,0,-.0075],cutG,false)
// half spout in section, its fuel, and the air tube
{const a0=pi,a1=2*pi,m=dbl(M.steel);mesh(sweep(offs(0),.0115,a0,a1),m,null,cutG);mesh(sweep(offs(0),.0100,a0,a1),dbl(std({color:0x828b97,metalness:.6,roughness:.45})),null,cutG)
 const cm=dbl(M.cut);mesh(ribbon(offs(-.0115),offs(-.0100),.0001),cm,null,cutG)
 const A=offs(.0100),B=offs(.0115);mesh(ribbon(A.slice(0,HOLEi-0),B.slice(0,HOLEi),.0001),cm,null,cutG);mesh(ribbon(A.slice(HOLEi+1),B.slice(HOLEi+1),.0001),cm,null,cutG)}
const spFuel=mesh(ribbon(offs(-.0099).slice(3),offs(.0030).slice(3),-.0035),M.fuel.clone(),null,cutG,false)
const airPath=[];{const o=offs(.0064);const h=offs(.0135)[HOLEi],h2=offs(.0095)[HOLEi];const c=[h,h2];for(let i=HOLEi-2;i>=6;i-=2)c.push(o[i]);c.push(V(.0962,-.0036,0),V(.0915,-.0018,0),V(.0905,.004,0),V(.0905,.024,0),V(.0895,.0305,0),V(.085,.0315,0));airPath.push(...new T.CatmullRomCurve3(c,false,'centripetal').getSpacedPoints(260))}
{const p=airPath.slice(8);const r=.0030;mesh(sweep(p,r,pi,2*pi,16),M.air,null,cutG,false);const nrm=(o)=>p.map((q,i)=>{const a=p[max(0,i-1)],b=p[min(p.length-1,i+1)],L=hypot(b.x-a.x,b.y-a.y);return V(q.x-(b.y-a.y)/L*o,q.y+(b.x-a.x)/L*o,0)})
 const em=std({color:0x8fe6ff,emissive:0x1b8fbf,emissiveIntensity:.6,roughness:.3,side:T.DoubleSide});mesh(ribbon(nrm(r),nrm(r-.0007),.0006),em,null,cutG,false);mesh(ribbon(nrm(-r),nrm(-r+.0007),.0006),em,null,cutG,false)}
const airPath2=new T.CatmullRomCurve3([V(.085,.0315,0),V(.066,.0325,0),V(.048,.0315,0),V(.036,.0313,0),V(.034,.027,0),V(.034,.01,0),V(.034,-.012,0),V(.040,-.0135,0),V(.05,-.0135,0)],false,'centripetal').getSpacedPoints(120)
const airAll=airPath.concat(airPath2.slice(1)),airS=[0];for(let i=1;i<airAll.length;i++)airS.push(airS[i-1]+airAll[i].distanceTo(airAll[i-1]))
const atS=(P,Sx,s)=>{let a=0,b=Sx.length-1;while(b-a>1){const m=(a+b)>>1;if(Sx[m]>s)b=m;else a=m}return P[a].clone().lerp(P[b],cl((s-Sx[a])/(Sx[b]-Sx[a])))}
// ---------- mechanism ----------
const XV=-.010,XL=.066
const valve=new T.Group();cutG.add(valve)
{mesh(new T.CylinderGeometry(.0128,.0128,.0042,40),M.valve,[0,.0053,0],valve);mesh(new T.CylinderGeometry(.0112,.0095,.0035,40),M.blk,[0,.0018,0],valve);mesh(new T.CylinderGeometry(.0026,.0026,.052,20),M.valve,[0,-.026,0],valve);mesh(new T.CylinderGeometry(.004,.004,.008,24),M.valve,[0,.010,0],valve)}
const spr=[];{const mk=len=>{const p=[];for(let i=0;i<=360;i++){const u=i/360,a=u*6.5*2*pi;p.push(V(.0078*cos(a),u*len,.0078*sin(a)))}return new T.TubeGeometry(new T.CatmullRomCurve3(p),420,.0010,8)}
 const g=mk(.0285),g2=mk(.0185);g.morphAttributes.position=[g2.attributes.position];g.morphAttributes.normal=[g2.attributes.normal];spr.push(mesh(g,M.chrome,[XV,0,0],cutG))}
const plunger=new T.Group();cutG.add(plunger)   // origin = lever pivot
{const L=.044;mesh(new T.CylinderGeometry(.0050,.0050,L-.006,32),M.latch,[0,(L-.006)/2,0],plunger)
 for(const s of [-1,1]){mesh(new T.BoxGeometry(.0018,.0110,.0028),M.latch,[s*.0041,L-.0005,-.0034],plunger);mesh(new T.BoxGeometry(.0018,.0042,.006),M.latch,[s*.0041,L-.0039,0],plunger);mesh(new T.BoxGeometry(.0018,.0016,.006),M.latch,[s*.0041,L+.0040,0],plunger)}
 mesh(roundedBox(.012,.012,.017,.003),M.latch,[0,.001,0],plunger)}
const balls=[-1,1].map(s=>mesh(new T.SphereGeometry(.0021,28,20),M.chrome,[0,0,0],cutG))
const pinG=new T.Group();cutG.add(pinG)
{mesh(new T.CylinderGeometry(.0016,.0016,.017,20),M.pin,[0,-.0085,0],pinG);mesh(new T.CylinderGeometry(.0032,.0028,.0045,24),M.pin,[0,-.0185,0],pinG);mesh(new T.CylinderGeometry(.0085,.0085,.0014,36),M.pin,[0,.0016,0],pinG);mesh(new T.CylinderGeometry(.0085,.0085,.0012,36),M.pin,[0,-.0014,0],pinG)}
const DN=44,dia=mesh(new T.PlaneGeometry(1,1,DN,12),M.rubber,null,cutG)
function setDia(h){const p=dia.geometry.attributes.position;let k=0;for(let j=0;j<=12;j++)for(let i=0;i<=DN;i++){const x=(i/DN-.5)*2*.0182,z=-(j/12)*.016,r=min(1,abs(x)/.0182),f=r<.47?1:1-ease((r-.47)/.53),roll=r>.47?.0022*sin(pi*(r-.47)/.53)*(1-2*h/.0075):0
  p.setXYZ(k++,XL+x,.0205+h*f-roll,z)}p.needsUpdate=true;dia.geometry.computeVertexNormals()}
// thick front edge of the rubber disc
const edge=mesh(new T.BufferGeometry(),M.rubber,null,cutG);const edgeIdx=[];for(let i=0;i<DN;i++){const k=i*2;edgeIdx.push(k,k+1,k+2,k+2,k+1,k+3)}edge.geometry.setAttribute('position',new T.BufferAttribute(new Float32Array((DN+1)*6),3));edge.geometry.setIndex(edgeIdx)
function setEdge(){const p=dia.geometry.attributes.position,q=edge.geometry.attributes.position;for(let i=0;i<=DN;i++){const x=p.getX(i),y=p.getY(i);q.setXYZ(i*2,x,y+.0011,.0009);q.setXYZ(i*2+1,x,y-.0011,.0009)}q.needsUpdate=true;edge.geometry.computeVertexNormals();edge.geometry.computeBoundingSphere()}
const suctionM=new T.MeshBasicMaterial({color:0x7fe3ff,transparent:true,opacity:0,toneMapped:false,depthWrite:false})
const arrows=[-.0115,0,.0115].map(x=>{const g=new T.Group();cutG.add(g);const s=shape([[-.0008,0],[-.0008,.0045],[-.0023,.0045],[0,.0078],[.0023,.0045],[.0008,.0045],[.0008,0]]);const m=mesh(new T.ShapeGeometry(s),suctionM,[0,0,0],g,false);g.position.set(XL+x,.0235,.004);return g})
// ---------- fuel stream particles ----------
const curveOf=(pts)=>{const c=new T.CatmullRomCurve3(pts.map(p=>V(p[0],p[1],0)),false,'centripetal');const n=700,Q=[],Hh=[];for(let i=0;i<=n;i++){const u=i/n,q=c.getPoint(u);const f=u*(pts.length-1),k=min(pts.length-2,floor(f));Q.push(q);Hh.push(mix(pts[k][2],pts[k+1][2],f-k))}
 const t=[0];for(let i=1;i<=n;i++)t.push(t[i-1]+Q[i].distanceTo(Q[i-1])*min(1.6,(Hh[i]/.0085))/.34);return {Q,Hh,t,T:t[n]}}
const tail=[[.020,-.0135,.0065],[.034,-.0135,.0019],[.046,-.0135,.0055],[.056,-.0132,.0080],[.075,-.0118,.0076],[.094,-.0128,.0062]].concat(offs(-.0033).filter((p,i)=>i>6&&i%6==0).map(p=>[p.x,p.y,.0060]))
export const cP=cos(PIT),sP=sin(PIT),toW=p=>V(p.x*cP-p.y*sP,p.x*sP+p.y*cP,p.z),toL=p=>V(p.x*cP+p.y*sP,-p.x*sP+p.y*cP,p.z)
export const tipW=toW(TIP),holeW=toW(HOLE)
const jet=[];for(let i=1;i<=8;i++){const s=i*.02,q=toW(offs(-.0033).at(-1)).addScaledVector(dW,s);q.y-=1.6*s*s;jet.push(q)}
tail.push(...jet.map((q,i)=>{const l=toL(q);return [l.x,l.y,mix(.006,.0045,i/7)]}))
const head=[[-.21,.012,.0085],[-.12,.012,.0085],[-.045,.012,.0085]]
const FA=curveOf(head.concat([[-.031,.013,.006],[-.0272,.0095,.0024],[-.0225,.0068,.0018],[-.0168,.0015,.0022],[-.0155,-.006,.004],[-.004,-.0135,.0075]],tail))
const FB=curveOf(head.concat([[-.028,.022,.005],[-.012,.027,.005],[.003,.023,.004],[.0073,.012,.0024],[.0038,.0066,.0018],[-.0035,.0012,.0022],[-.0035,-.006,.004],[.004,-.0132,.0075]],tail))
const NS=520,streak=new T.InstancedMesh(new T.SphereGeometry(1,10,8),M.streak,NS);streak.frustumCulled=false;cutG.add(streak)
const sd=[];for(let i=0;i<NS;i++)sd.push([rand(),rand()*2-1,rand(),.6+rand()*.7])
const NB=90,bubs=new T.InstancedMesh(new T.SphereGeometry(1,16,12),M.bub,NB);bubs.frustumCulled=false;cutG.add(bubs)
const NI=26,intake=new T.InstancedMesh(new T.SphereGeometry(1,12,10),M.bub,NI);intake.frustumCulled=false;cutG.add(intake)
export const mtx=new T.Matrix4(),qt=new T.Quaternion(),ZA=V(0,0,1),hide=new T.Matrix4().makeScale(0,0,0)
// ---------- filler neck, fuel in the neck (world frame) ----------
export const neckG=new T.Group();S.add(neckG)
export const fl=u=>RN+.010*exp(-u*60)
const LVL=new T.Plane(V(0,-1,0),0),LVLup=new T.Plane(V(0,1,0),0)
{const p=mk(0,.42,60);mesh(sweep(p,fl,pi,2*pi,36),M.neck,null,neckG);mesh(sweep(p,u=>fl(u)+.0035,pi,2*pi,36),M.dark,null,neckG)
 const nn=V(-dW.y,dW.x,0);const o=(s,k)=>p.map((q,i)=>q.clone().addScaledVector(nn,s*(fl(i/60)+k)));for(const s of [-1,1])mesh(ribbon(o(s,0),o(s,.0035),.0001),dbl(M.cut),null,neckG)}
const nkM=M.fuel.clone();nkM.clippingPlanes=[LVL];nkM.opacity=.62
{const p=mk(.05,.42);mesh(sweep(p,RN-.0003,pi,2*pi,36),nkM,null,neckG,false);const nn=V(-dW.y,dW.x,0);mesh(ribbon(p.map(q=>q.clone().addScaledVector(nn,RN-.0003)),p.map(q=>q.clone().addScaledVector(nn,-RN+.0003)),.0004),nkM,null,neckG,false)}
const surfM=new T.MeshPhysicalMaterial({color:0xffc04a,emissive:0xb86200,emissiveIntensity:.5,roughness:.08,transparent:true,opacity:.85,side:T.DoubleSide})
const surf=mesh(new T.CircleGeometry(1,64,0,pi),surfM,null,neckG,false);surf.rotation.x=-pi/2;surf.scale.set(sfs,RN,1)
const lineS=mesh(new T.BoxGeometry(1,.0011,.0008),new T.MeshBasicMaterial({color:0xffe3a0,toneMapped:false}),null,neckG,false)
const foam=new T.InstancedMesh(new T.SphereGeometry(1,12,10),std({color:0xffe7b0,emissive:0xffb040,emissiveIntensity:.4,roughness:.2}),40);foam.frustumCulled=false;neckG.add(foam)
const jetM=M.fuel.clone();jetM.clippingPlanes=[LVLup];jetM.opacity=.6;jetM.color.set(0xffc23a);jetM.emissive.set(0xa87400);const jetMesh=mesh(sweep([toW(offs(-.0033).at(-1))].concat(jet).map(p=>p.setZ(-.004)),u=>mix(.0064,.0052,u),pi,3*pi,20),jetM,null,neckG,false)
// ---------- mechanism, driven by the moments in moments.js ----------
const SQ={yp:-.046,rear:-.0346}
function leverPose(yp,rear){lever.position.set(XL,yp,0);const a=atan2(-(rear-yp),.216);lever.rotation.z=a;return yp+(rear-yp)*(XL-XV)/.216}
const level=t=>{const lo=tipW.y-.085,hi=holeW.y+.016;if(t<K.rise0)return lo;const c=holeW.y+.0025;return t<K.cover?mix(lo,c,Math.pow(lin(t,K.rise0,K.cover),.8)):mix(c,hi,1-exp(-(t-K.cover)*2.2))}
const NX=54,intakeX=new T.InstancedMesh(new T.SphereGeometry(1,12,10),M.bub,NX);intakeX.frustumCulled=false;cutG.add(intakeX)
export function mech(t){N.position.set(0,0,0);N.rotation.set(0,0,PIT);N.scale.setScalar(1)
 const lift=.0070*e(t,K.lift0,K.lift1)+(t>K.lift1?.0002*sin(t*30)*exp(-(t-K.lift1)*3):0),bi=e(t,K.ball,K.ball+.26);let drop
 {const s1=.10*e(t,K.ball+.3,K.ball+.6),s2=lin(t,K.slam,K.slam+.10)**1.6;drop=mix(s1,1,s2);if(t>K.slam+.1)drop-=.05*exp(-(t-K.slam-.1)*16)*abs(sin((t-K.slam-.1)*38))}
 const yp=SQ.yp-.014*drop,vy=max(-.052,leverPose(yp,SQ.rear))+.052;valve.position.set(XV,.0030+vy,0)
 {const y0=.0104+vy,len=.0362-y0;spr[0].position.y=y0;spr[0].morphTargetInfluences[0]=cl((.0285-len)/.010)}
 plunger.position.set(XL,yp,0);const by=yp+.044+.002-.0002;balls.forEach((b,i)=>{const s=i?1:-1;b.position.set(XL+s*mix(.0061,.0036,bi),by,.0006)})
 pinG.position.set(XL,.0205+lift,0);setDia(lift);setEdge()
 const T0=t>K.slam?K.slam+.1:1e9,run=t<T0?1:0,tf=min(t,T0),after=max(0,t-T0),lv=level(t)
 for(let i=0;i<NS;i++){const [u,ln,zz,sz]=sd[i],F=i&1?FA:FB;let tau=((u*F.T+tf)%F.T+F.T)%F.T
  let a=0,b=F.t.length-1;while(b-a>1){const m=(a+b)>>1;if(F.t[m]>tau)b=m;else a=m}
  const q=F.Q[a],q2=F.Q[min(F.Q.length-1,a+2)],q0=F.Q[max(0,a-2)],dx=q2.x-q0.x,dy=q2.y-q0.y,L=hypot(dx,dy)||1,hh=F.Hh[a]
  let x=q.x-dy/L*ln*hh*.86,y=q.y+dx/L*ln*hh*.86,z=mix(-.004,-.0145,zz);if(q.x>.054&&q.x<.078)z=mix(-.009,-.0145,zz);if(q.x>.094)z=-(.0015+zz*.006)*sqrt(max(0,1-ln*ln*.9))-.0008
  let s=1;if(q.x>TIP.x){const wy=x*sP+y*cP;s=cl((wy-(lv-.012))/.012)}
  if(after>0&&q.x>-.004){s*=cl(1-(after-.02-(q.x>.06?.12:0))/.35);x+=dx/L*after*.05;y+=dy/L*after*.05}
  if(s<=.01){streak.setMatrixAt(i,hide);continue}
  const sp=1/min(1.6,hh/.0085),len=.0021*sz*(run?min(3.2,.7+sp*.75):.9);qt.setFromAxisAngle(ZA,atan2(dy,dx));mtx.compose(V(x,y,z),qt,V(len*s,.00052*sz*s,.00052*sz*s));streak.setMatrixAt(i,mtx)}
 streak.instanceMatrix.needsUpdate=true
 const fd=after>0?cl(1-after/.45):1;spFuel.material.opacity=.62*fd;jetM.opacity=.75*cl(1-after/.2);jetMesh.visible=jetM.opacity>.01
 const vA=.15,Lt=airS.at(-1),cov=K.cover,dt=.062
 for(let i=0;i<NB;i++){const k=floor(t/dt)-i,te=k*dt,s=(t-te)*vA;if(te>cov||s>Lt||s<0){bubs.setMatrixAt(i,hide);continue}
  const q=atS(airAll,airS,s),r=(.00145+.0003*sin(k*2.3))*cl(s/.004)*(s>Lt-.012?cl((Lt-s)/.012):1);mtx.compose(V(q.x+.0004*sin(k*1.7),q.y+.0004*cos(k*2.9),-.0002),qt.identity(),V(r,r,r));bubs.setMatrixAt(i,mtx)}
 bubs.instanceMatrix.needsUpdate=true
 const nrm=V(sin(-PIT),cos(-PIT),0),tg=V(cos(-PIT),-sin(-PIT),0),io=t<cov-.05
 for(let i=0;i<NI;i++){const u=((t*1.1+i/NI)%1),A=(sd[i][1])*1.15,R0=.024*(1-u)+.0014;if(!io){intake.setMatrixAt(i,hide);continue}
  const q=HOLE.clone().addScaledVector(nrm,cos(A)*R0).addScaledVector(tg,sin(A)*R0*(1-u*.3));q.z=.001*sin(i);const wy=q.x*sP+q.y*cP;let r=.0011*sin(pi*cl(u*1.02))**.6;if(wy<lv+.001)r=0;mtx.compose(q,qt.identity(),V(r,r,r));intake.setMatrixAt(i,mtx)}
 for(let i=0;i<NX;i++){if(!io){intakeX.setMatrixAt(i,hide);continue}const u=((t*(1.0+.35*h01(i,1))+h01(i,2))%1),A=(h01(i,3)*2-1)*1.25,R0=.027*(1-u)+.0012;const q=HOLE.clone().addScaledVector(nrm,cos(A)*R0).addScaledVector(tg,sin(A)*R0*(1-u*.35));q.z=.0012*(h01(i,4)*2-1);const wy=q.x*sP+q.y*cP;let r=(.00045+.00045*h01(i,5))*sin(pi*cl(u*1.02))**.6;if(wy<lv+.001)r=0;mtx.compose(q,qt.identity(),V(r,r,r));intakeX.setMatrixAt(i,mtx)}
 intake.instanceMatrix.needsUpdate=intakeX.instanceMatrix.needsUpdate=true
 const wob=.0009*sin(t*13)*(run?1:exp(-after*4)),y=lv+wob;LVL.constant=y;LVLup.constant=-y
 const ax=MOUTH.x+(MOUTH.y-y)/-dW.y*dW.x;surf.position.set(ax,y,0);lineS.position.set(ax,y,.0008);lineS.scale.x=2*sfs-.001
 const jx=jet.reduce((a,q)=>abs(q.y-y)<abs(a.y-y)?q:a,tipW),ix=y>tipW.y?tipW.x-.012:jx.x
 for(let i=0;i<40;i++){const u=(t*(1.2+sd[i][2])+sd[i][0]*7)%1,g=run*(y<tipW.y?1:.45);const x=ix+sd[i][1]*(.004+.014*u),yy=y+(y<tipW.y?.007*4*u*(1-u)*sd[i][2]:-.022*(1-u)*sd[i][2]);const r=.0011*sd[i][3]*(1-u*.6)*g;const lx=abs(x-ax)>sfs-.003?0:1;mtx.compose(V(x,yy,-.004-.012*sd[i+40][0]),qt.identity(),V(r*lx,r*lx,r*lx));foam.setMatrixAt(i,mtx)}
 foam.instanceMatrix.needsUpdate=true
 suctionM.opacity=.95*e(t,K.lift0-.55,K.lift0-.2)*(1-e(t,K.S5-.2,K.S5+.1));arrows.forEach((a,i)=>a.position.y=.0232+lift*.7+.0012*sin(t*9+i*.6))}
// nozzle in the car, with the kick when it clicks at time c (drop: 0 running, 1 tripped)
export function inCar(t,c,sq=1){let pit=PIT,py=0,px=0;const j=t>c?exp(-(t-c)*15)*sin((t-c)*66):0;py+=.0065*j;pit+=.020*j;if(t<c){py+=.0005*sin(t*61);pit+=.0011*sin(t*47)}
 N.position.set(px,py,0);N.rotation.set(0,0,pit);const drop=lin(t,c,c+.05)-.10*(t>c+.05?exp(-(t-c-.05)*18)*sin((t-c-.05)*60):0);leverPose(SQ.yp-.014*drop,mix(-.058,SQ.rear,sq));return drop}
// free nozzle: handle centre h, spout-forward axis d, top axis u
export function freeN(h,d,u,sq=0,trip=1){const x=d.clone().normalize(),z=x.clone().cross(u).normalize(),y=z.clone().cross(x);N.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z));N.position.copy(h).sub(V(-.118,.012,0).applyQuaternion(N.quaternion));N.updateMatrixWorld(true);leverPose(SQ.yp-.014*trip,mix(-.060,SQ.rear,sq))}
// his fist on the handle, in the nozzle's own coordinates
export const GRIP=fist(V(-.118,.012,0),V(-1,0,0),V(0,0,-1).applyAxisAngle(V(1,0,0),-.30))
export const wL=(x,y)=>toW(V(x,y,0))
