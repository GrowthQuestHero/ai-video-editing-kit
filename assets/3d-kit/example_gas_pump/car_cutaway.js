// The car sliced open, so the tank and the filler neck show. sliceCar(true) switches it on, setTank(t, fuel height, 0..1 boiling) fills it
import {T,V,world,mesh,std,M,ribbon,sweep,dbl,roundedBox,mix,cl,pi,sin,min,max,hypot,h01} from 'kit'
import {PR,PX,cyP,hP,CUTZ,carB,carW,MOUTH,dW,RN,mk,sfs} from 'gas_station'
import {fl,mtx,qt} from './nozzle.js'
const xray=new T.Group();world.add(xray)
const TK={x0:.235,x1:.98,y0:-.80,y1:-.475,r:.06}
const LV2=new T.Plane(V(0,-1,0),0)
{const prof=PR.map(([y,ix])=>V(PX+ix,y,0)),inn=prof.map((p,i)=>{const a=prof[max(0,i-1)],b=prof[min(prof.length-1,i+1)],dx=b.x-a.x,dy=b.y-a.y,L=hypot(dx,dy);return V(p.x+dy/L*.016,p.y-dx/L*.016,0)})
 // cut edge of the bodywork, in two pieces around the filler pocket
 const kx=(arr,lo,hi)=>{const o=[];for(let i=0;i<arr.length-1;i++){for(let k=0;k<12;k++){const q=arr[i].clone().lerp(arr[i+1],k/12);if(q.y>=lo&&q.y<=hi)o.push(q)}}return o}
 const cutM=dbl(std({color:0xdfe6ee,roughness:.45,metalness:.2}))
 for(const [lo,hi] of [[-.70,cyP-hP],[cyP+hP,.355],[.735,.855]]){const A=kx(prof,lo,hi),B=kx(inn,lo,hi),n=min(A.length,B.length);mesh(ribbon(A.slice(0,n),B.slice(0,n),.0015),cutM,null,xray)}
 // pocket section
 const pk=[V(PX,cyP+hP,0),V(PX+.060,cyP+hP,0),V(PX+.060,cyP+hP-.035,0)],pk2=[V(PX,cyP+hP-.006,0),V(PX+.054,cyP+hP-.006,0),V(PX+.054,cyP+hP-.035,0)];mesh(ribbon(pk,pk2,.0015),dbl(M.blk),null,xray)
 const pl=[V(PX,cyP-hP,0),V(PX+.060,cyP-hP,0),V(PX+.060,cyP-hP+.018,0)],pl2=[V(PX,cyP-hP+.006,0),V(PX+.054,cyP-hP+.006,0),V(PX+.054,cyP-hP+.018,0)];mesh(ribbon(pl,pl2,.0015),dbl(M.blk),null,xray)
 // dark interior behind the cut, floor and wheel-house hints
 const sh=new T.Shape([[PX+.012,-.66],[PX+.012,.34],[PX+.06,.36],[PX+.26,.75],[PX+.50,.84],[2.2,.86],[2.2,-.70],[PX+.06,-.70]].map(a=>new T.Vector2(...a)));const bk=mesh(new T.ShapeGeometry(sh),new T.MeshBasicMaterial({map:null,color:0x1a2531,toneMapped:false}),[0,0,-.30],xray,false)
 const sb=(w,h,d,p,c)=>mesh(roundedBox(w,h,d,.01),std({color:c,roughness:.8,metalness:.2}),p,xray,false);sb(1.9,.030,.25,[PX+1.06,-.425,-.14],0x4a5562);sb(1.9,.022,.25,[PX+1.06,-.845,-.14],0x39424d);sb(.030,.36,.25,[PX+.075,-.60,-.14],0x4a5562)
 sb(1.6,.26,.22,[PX+1.16,-.20,-.16],0x6b4a34);sb(.20,.62,.22,[PX+1.85,.10,-.16],0x6b4a34)
 // tank walls and fuel
 const rr=(k)=>{const s=new T.Shape(),x0=TK.x0-k,x1=TK.x1+k,y0=TK.y0-k,y1=TK.y1+k,r=TK.r;s.moveTo(x0+r,y0);s.lineTo(x1-r,y0);s.quadraticCurveTo(x1,y0,x1,y0+r);s.lineTo(x1,y1-r);s.quadraticCurveTo(x1,y1,x1-r,y1);s.lineTo(x0+r,y1);s.quadraticCurveTo(x0,y1,x0,y1-r);s.lineTo(x0,y0+r);s.quadraticCurveTo(x0,y0,x0+r,y0);return s}
 const o=rr(.012);o.holes.push(new T.Path(rr(0).getPoints(24)));const wg=new T.ExtrudeGeometry(o,{depth:.22,bevelEnabled:false,curveSegments:12});wg.translate(0,0,-.22);mesh(wg,std({color:0x9aa6b3,roughness:.5,metalness:.35}),null,xray)
 mesh(new T.ShapeGeometry(rr(0)),std({color:0x2a333d,roughness:.8}),[0,0,-.2],xray)
 const fm=new T.MeshPhysicalMaterial({color:0xffa51c,emissive:0xd97200,emissiveIntensity:.55,roughness:.12,transparent:true,opacity:.86,side:T.DoubleSide});mesh(new T.ShapeGeometry(rr(0)),fm,[0,0,-.012],xray,false)
}
// neck in section with its own rising fuel
const NKL=.418;const nkF=M.fuel.clone();nkF.clippingPlanes=[LV2];nkF.opacity=.92;nkF.emissiveIntensity=.7
{const p=mk(0,NKL,60);mesh(sweep(p,fl,pi,2*pi,36),M.neck,null,xray);const nn=V(-dW.y,dW.x,0),o=(s,k)=>p.map((q,i)=>q.clone().addScaledVector(nn,s*(fl(i/60)+k)));for(const s of [-1,1])mesh(ribbon(o(s,0),o(s,.0045),.002),dbl(std({color:0xdfe6ee,roughness:.4,metalness:.3})),null,xray)
 mesh(sweep(p,RN-.0004,pi,2*pi,36),nkF,null,xray,false);mesh(ribbon(o(1,-.0004),o(-1,-.0004),-.0008),nkF,null,xray,false)}
const srf2=mesh(new T.CircleGeometry(1,48,0,pi),new T.MeshStandardMaterial({color:0xffd070,emissive:0xd98a10,emissiveIntensity:.7,roughness:.15,side:T.DoubleSide}),null,xray,false);srf2.rotation.x=-pi/2;srf2.scale.set(sfs,RN,1)
const line2=mesh(new T.BoxGeometry(1,.0035,.002),new T.MeshBasicMaterial({color:0xfff0c0,toneMapped:false}),null,xray,false)
const NBX=90,bbx=new T.InstancedMesh(new T.SphereGeometry(1,10,8),std({color:0xfff0cc,emissive:0xffb848,emissiveIntensity:.5,roughness:.2}),NBX);bbx.frustumCulled=false;xray.add(bbx)
// y = fuel height in the neck, a = 0..1 how violently it still boils
export function setTank(t,y,a){LV2.constant=y;const ax=MOUTH.x+(MOUTH.y-y)/-dW.y*dW.x;const w=.004*a*sin(t*31);srf2.position.set(ax,y+w,0);srf2.rotation.y=.10*a*sin(t*24);line2.position.set(ax,y+w,.0022);line2.scale.x=2*sfs-.002;line2.rotation.z=.07*a*sin(t*24)
 for(let i=0;i<NBX;i++){let x,yy,r;if(i<46){const u=(t*(1.6+1.2*h01(i,1))+h01(i,2))%1;const s=mix(.40,(MOUTH.y-y)/.766+.004,u),q=MOUTH.clone().addScaledVector(dW,s);x=q.x+(h01(i,3)-.5)*.040*.77;yy=q.y+(h01(i,3)-.5)*.040*.64;r=(.0022+.0030*h01(i,4))*(a>.02?1:0)*sin(pi*cl(u*1.04))**.5}
  else if(i<66){const u=(t*(2.0+h01(i,1))+h01(i,2))%1;x=ax+(h01(i,3)-.5)*2*sfs*.8;yy=y+.030*4*u*(1-u)*h01(i,4)*a;r=(.0016+.0022*h01(i,5))*(1-u*.5)*a}
  else{const u=(t*(.5+.6*h01(i,1))+h01(i,2))%1;x=mix(TK.x0+.12,TK.x1-.1,h01(i,3));yy=mix(TK.y0+.05,TK.y1-.02,u);r=(.003+.004*h01(i,4))*sin(pi*u)*a}
  mtx.compose(V(x,yy,.003),qt.identity(),V(r,r,r*.6));bbx.setMatrixAt(i,mtx)}bbx.instanceMatrix.needsUpdate=true}
// clip the rebuilt car body to its rear half while the section is shown
const carMats=new Set();carB.traverse(o=>{if(o.isMesh)carMats.add(o.material)});const own=new Map();carB.traverse(o=>{if(o.isMesh&&o.material){if(!own.has(o.material)){const c=o.material.clone();c.side=T.DoubleSide;c.clippingPlanes=[CUTZ];own.set(o.material,c)}o.userData.full=o.material;o.userData.cut=own.get(o.material)}})
let isCut=false;export function sliceCar(k){xray.visible=k;carW.visible=!k;if(k!==isCut){isCut=k;carB.traverse(o=>{if(o.isMesh)o.material=k?o.userData.cut:o.userData.full})}}
