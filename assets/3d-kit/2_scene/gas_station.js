// Scene: petrol station. Forecourt, sky, canopy, a blue car with its filler flap open, a dispenser with a live counter, a hose.
// Import it and it is there. carB.visible=false hides the car, DSP.visible=false hides the dispenser.
import {T,V,world,group,mesh,std,M,canvasTex,speckle,roundedBox,rand,sweep,sin,cos,abs,min,max,hypot,sqrt,exp,pi,mix,cl,GY,setPlace} from 'kit'
setPlace('day')
// the filler neck: MOUTH = its opening, dW = the way it runs down into the car. A nozzle tip sits .105 m down dW
export const MOUTH=V(.1715093,-.1425455,0),dW=V(.6427876,-.7660444,0),RN=.027,PX=MOUTH.x-.045,sfs=RN/abs(dW.y)
export const mk=(a,b,n=20)=>{const o=[];for(let i=0;i<=n;i++)o.push(MOUTH.clone().addScaledVector(dW,mix(a,b,i/n)));return o}
export const car=group(world)
// ---------- car: lofted side with a flat patch for the filler pocket. Rear end at -z, front runs past the camera ----------
export const carB=new T.Group();car.add(carB)
const paint2=M.paint.clone();paint2.side=T.DoubleSide;export const CUTZ=new T.Plane(V(0,0,-1),.0)          // keeps z<0 for the cutaway car
const glassM=new T.MeshPhysicalMaterial({color:0x10171d,roughness:.06,metalness:.3,clearcoat:1,side:T.DoubleSide})
export const PR=[[-.70,.075],[-.665,.040],[-.62,.018],[-.52,.004],[-.30,0],[.10,0],[.20,.002],[.27,.010],[.33,.026],[.355,.040],[.36,.050],[.50,.112],[.64,.182],[.735,.236],[.745,.245],[.79,.285],[.825,.36],[.845,.48],[.855,.80]]
const zEnd=y=>y<.355?-.86:mix(-.80,-.40,cl((y-.355)/.45)),RC=y=>y<.355?.30:.16
{const NZ=90,rowsOf=(a,b,mat)=>{const pos=[],idx=[];const nr=b-a+1;for(let j=a;j<=b;j++){const [y,ix]=PR[j],z0=zEnd(y),r=RC(y);for(let i=0;i<=NZ;i++){const u=i/NZ,d=u<.35?r*1.15*(u/.35):mix(r*1.15,3.1-z0-.2,(u-.35)/.65),k=1-min(1,d/r);pos.push(PX+ix+r*(1-sqrt(max(0,1-k*k))),y,z0+d)}}
  for(let j=0;j<nr-1;j++)for(let i=0;i<NZ;i++){const p=j*(NZ+1)+i,q=p+NZ+1;const y0=PR[a+j][0],y1=PR[a+j+1][0],zz=(pos[p*3+2]+pos[p*3+5])/2;if(y0>=-.301&&y1<=.101&&zz>-.40&&zz<.40)continue;idx.push(p,p+1,q,q,p+1,q+1)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return mesh(g,mat,null,carB)}
 rowsOf(0,9,paint2);rowsOf(9,10,M.chrome);rowsOf(10,13,glassM);rowsOf(13,18,paint2)}
export const cyP=MOUTH.y+.012,wP=.083,hP=.088,rP=.03,rrect=(p,w,h,r,ox,oy)=>{p.moveTo(ox-w+r,oy-h);p.lineTo(ox+w-r,oy-h);p.quadraticCurveTo(ox+w,oy-h,ox+w,oy-h+r);p.lineTo(ox+w,oy+h-r);p.quadraticCurveTo(ox+w,oy+h,ox+w-r,oy+h);p.lineTo(ox-w+r,oy+h);p.quadraticCurveTo(ox-w,oy+h,ox-w,oy+h-r);p.lineTo(ox-w,oy-h+r);p.quadraticCurveTo(ox-w,oy-h,ox-w+r,oy-h)}
export const carW=new T.Group()   // the wheel
{const sh=new T.Shape();sh.moveTo(-.46,-.30);sh.lineTo(.46,-.30);sh.lineTo(.46,.10);sh.lineTo(-.46,.10);sh.closePath();const ho=new T.Path();rrect(ho,wP,hP,rP,0,cyP);sh.holes.push(ho)
 const g=new T.ShapeGeometry(sh,24);g.rotateY(-pi/2);const p=g.attributes.position,nn=g.attributes.normal;for(let i=0;i<nn.count;i++)nn.setXYZ(i,-1,0,0);mesh(g,paint2,[PX,0,0],carB)
 // rolled lip, pocket wall, back plate, neck
 const lp=[];{const s=new T.Path();rrect(s,wP,hP,rP,0,cyP);for(const q of s.getSpacedPoints(120))lp.push(V(PX+.001,q.y,-q.x))}
 mesh(new T.TubeGeometry(new T.CatmullRomCurve3(lp,true),160,.0032,8,true),paint2,null,carB)
 const wall=new T.Shape();rrect(wall,wP+.004,hP+.004,rP,0,cyP);const inn=new T.Path();rrect(inn,wP,hP,rP,0,cyP);wall.holes.push(inn);const wg=new T.ExtrudeGeometry(wall,{depth:.062,bevelEnabled:false,curveSegments:16});wg.rotateY(-pi/2);mesh(wg,M.blk,[PX+.064,0,0],carB)
 const bk=new T.Shape();rrect(bk,wP+.004,hP+.004,rP,0,cyP);const bh=new T.Path();bh.absellipse(0,MOUTH.y+(PX+.055-MOUTH.x)*dW.y/dW.x,RN+.0076,(RN+.0076)/abs(dW.x),0,2*pi);bk.holes.push(bh);const bg=new T.ShapeGeometry(bk,20);bg.rotateY(-pi/2);mesh(bg,std({color:0x222428,roughness:.6,side:T.DoubleSide}),[PX+.055,0,0],carB)
 mesh(sweep(mk(-.02,.2,30),RN+.008,0,2*pi,40),M.dark,null,carB);const tr=mesh(new T.TorusGeometry(.037,.004,14,56),M.steel,MOUTH.toArray(),carB);tr.lookAt(MOUTH.clone().sub(dW))
 // open flap, hinged on the rear edge
 const fs=new T.Shape();rrect(fs,wP-.003,hP-.003,rP,0,0);const fg=new T.ExtrudeGeometry(fs,{depth:.004,bevelEnabled:true,bevelThickness:.002,bevelSize:.002,bevelSegments:3,curveSegments:16});const f=new T.Group();f.position.set(PX-.004,cyP,-wP-.004);mesh(fg,M.paint,[wP,0,0],f);f.rotation.y=pi*.5+pi*.58;carB.add(f)
 const cap=mesh(new T.CylinderGeometry(.026,.026,.016,32),M.blk,[.075,0,.013],f);cap.rotation.x=pi/2
 // wheel in dark arch trim, door shut line, handle, tail lamp, crease
 const wx=PX,wy=GY+.315,wz=.30;carB.add(carW);const ac=new T.Shape();ac.absarc(0,0,.375,-.12,pi+.12);ac.absarc(0,0,.10,pi+.12,-.12,true);const ag=new T.ExtrudeGeometry(ac,{depth:.012,bevelEnabled:true,bevelThickness:.004,bevelSize:.004,bevelSegments:3,curveSegments:40});ag.rotateY(-pi/2);mesh(ag,M.blk,[wx+.004,wy,wz],carW)
 const ty=mesh(new T.CylinderGeometry(.315,.315,.20,64),std({color:0x141416,roughness:.85}),[wx+.082,wy,wz],carW);ty.rotation.z=pi/2;const tt=mesh(new T.TorusGeometry(.262,.053,16,64),std({color:0x17171a,roughness:.85}),[wx-.012,wy,wz],carW);tt.rotation.y=pi/2;tt.scale.z=.5
 const rm=mesh(new T.CylinderGeometry(.205,.205,.012,48),M.steel,[wx-.022,wy,wz],carW);rm.rotation.z=pi/2;for(let i=0;i<5;i++){const s=mesh(roundedBox(.014,.17,.05,.006),M.chrome,[0,0,0],carW);const a=i/5*2*pi;s.position.set(wx-.031,wy+cos(a)*.105,wz+sin(a)*.105);s.rotation.x=a}
 const hb=mesh(new T.CylinderGeometry(.035,.035,.02,24),M.chrome,[wx-.034,wy,wz],carW);hb.rotation.z=pi/2
 mesh(new T.BoxGeometry(.003,.92,.005),M.dark,[PX-.0004,-.13,.74],carB);mesh(roundedBox(.022,.022,.17,.009),M.paint,[PX-.012,.16,.92],carB)
 mesh(roundedBox(.010,.007,2.6,.003),M.chrome,[PX+.002,.205,.72],carB,false)
 const tl=mesh(roundedBox(.05,.24,.20,.02),new T.MeshPhysicalMaterial({color:0xb00d12,emissive:0x5a0406,emissiveIntensity:.8,roughness:.15,clearcoat:1}),[PX+.070,.12,-.745],carB);tl.rotation.y=.62}
// ---------- forecourt ----------
const pano=canvasTex(4096,1024,(g0,w,h)=>{const c2=document.createElement('canvas');c2.width=w;c2.height=h;const g=c2.getContext('2d'),hz=h*.60;let gr=g.createLinearGradient(0,0,0,hz);gr.addColorStop(0,'#5f9fdc');gr.addColorStop(.75,'#cfe3f0');gr.addColorStop(1,'#f3ead8');g.fillStyle=gr;g.fillRect(0,0,w,h)
 for(let i=0;i<30;i++){const x=i/30*w+rand()*90,bw=70+rand()*130,bh=60+rand()*170,c=150+rand()*70|0;g.fillStyle=`rgb(${c+18},${c+6},${c-10})`;g.fillRect(x,hz-bh,bw,bh+8);g.fillStyle='rgba(60,72,90,.55)';for(let a=10;a<bw-14;a+=24)for(let b=14;b<bh-14;b+=30)g.fillRect(x+a,hz-bh+b,12,16)}
 for(let i=0;i<70;i++){const x=rand()*w,r=26+rand()*58;g.fillStyle=`rgb(${58+rand()*34|0},${104+rand()*40|0},${50+rand()*20|0})`;g.beginPath();g.arc(x,hz-r*.45,r,0,2*pi);g.fill()}
 g.fillStyle='#9b9a97';g.fillRect(0,hz,w,h-hz);g.fillStyle='#b9b7b2';g.fillRect(0,hz,w,14)
 for(let i=0;i<9;i++){const x=(i+.3)/9*w,c=['#e8e8e6','#c23a33','#3a6ea8','#d8b13c'][i%4];g.fillStyle=c;g.beginPath();g.roundRect(x,hz-34,150,40,14);g.fill();g.fillStyle='#26303a';g.beginPath();g.roundRect(x+30,hz-54,88,26,10);g.fill();g.fillStyle='#17181a';g.beginPath();g.arc(x+32,hz+6,13,0,7);g.arc(x+118,hz+6,13,0,7);g.fill()}
 g0.filter='blur(7px)';g0.drawImage(c2,0,0,w,h)})
const sky=mesh(new T.CylinderGeometry(11,11,11,64,1,true),new T.MeshBasicMaterial({map:pano,side:T.BackSide,toneMapped:false}),[0,GY+11*(.5-.40)+.75,0],car,false);sky.receiveShadow=false
const gTex=canvasTex(1024,1024,(g,w,h)=>{g.fillStyle='#8d8c89';g.fillRect(0,0,w,h);speckle(g,w,h,130000,.20,80,190);for(let i=0;i<16;i++){const x=rand()*w,y=rand()*h,r=30+rand()*90,q=g.createRadialGradient(x,y,2,x,y,r);q.addColorStop(0,'rgba(40,38,36,.20)');q.addColorStop(1,'rgba(40,38,36,0)');g.fillStyle=q;g.fillRect(0,0,w,h)}g.strokeStyle='rgba(44,44,46,.6)';g.lineWidth=5;g.strokeRect(2,2,w-4,h-4)});gTex.repeat.set(9,9)
const ground2=mesh(new T.PlaneGeometry(22,22),std({map:gTex,roughness:.88}),[0,GY,0],car);ground2.rotation.x=-pi/2
// canopy: posts, ceiling, lamps
{const cm=std({color:0xf4f4f1,roughness:.6}),gm=std({color:0x12805c,roughness:.45});for(const [x,z] of [[-2.7,-2.6],[-2.7,2.2],[2.9,-2.9]]){mesh(roundedBox(.26,4,.26,.03),cm,[x,GY+2,z],car);mesh(roundedBox(.28,.55,.28,.03),gm,[x,GY+.75,z],car)}
 mesh(new T.BoxGeometry(9.5,.3,8.5),cm,[-.6,GY+3.95,-.4],car,false);mesh(new T.BoxGeometry(9.6,.16,8.6),gm,[-.6,GY+3.86,-.4],car,false)
 const lm=new T.MeshBasicMaterial({color:0xffffff,toneMapped:false});for(const x of [-2.6,-.9,.8])for(const z of [-2.2,.2,2.4]){const l=mesh(new T.PlaneGeometry(.8,.4),lm,[x,GY+3.775,z],car,false);l.rotation.x=pi/2}}
// dispenser with a live counter
export const DSP=new T.Group();DSP.position.set(-1.34,GY,-.62);DSP.rotation.y=.66;car.add(DSP)
const cntC=document.createElement('canvas');cntC.width=640;cntC.height=400;const cntT=new T.CanvasTexture(cntC);cntT.colorSpace=T.SRGBColorSpace;let cntL='';
export function counter(v,stop){const s=v.toFixed(2)+(stop?'!':'');if(s===cntL)return;cntL=s;const g=cntC.getContext('2d');g.fillStyle='#0c1210';g.fillRect(0,0,640,400);g.textAlign='right';g.font='bold 128px "JetBrains Mono"';g.fillStyle=stop?'#ffd43a':'#7dffb0';g.fillText((v*101.5).toFixed(0),600,150);g.fillText(v.toFixed(2),600,330);g.textAlign='left';g.font='bold 40px "Inter"';g.fillStyle='#e8f2ec';g.fillText('AMOUNT',30,54);g.fillText('LITRES',30,234);g.fillStyle='#1f2c26';g.fillRect(0,192,640,6);cntT.needsUpdate=true}
{const wh=new T.MeshPhysicalMaterial({color:0xf2f3f1,roughness:.35,clearcoat:.6}),gn=new T.MeshPhysicalMaterial({color:0x12805c,roughness:.35,clearcoat:.6}),dk=std({color:0x1b1e21,roughness:.6})
 mesh(roundedBox(.80,.10,.56,.02),std({color:0xb9b8b3,roughness:.9}),[0,.05,0],DSP);mesh(roundedBox(.62,1.02,.40,.03),wh,[0,.60,0],DSP);mesh(roundedBox(.625,.20,.405,.02),gn,[0,.30,0],DSP);mesh(roundedBox(.68,.50,.44,.04),wh,[0,1.36,0],DSP);mesh(roundedBox(.70,.15,.46,.04),gn,[0,1.68,0],DSP)
 mesh(roundedBox(.56,.36,.02,.01),dk,[0,1.365,.222],DSP);const sc=mesh(new T.PlaneGeometry(.51,.32),new T.MeshBasicMaterial({map:cntT,toneMapped:false}),[0,1.365,.2335],DSP,false)
 const sg=mesh(new T.PlaneGeometry(.50,.115),new T.MeshBasicMaterial({map:canvasTex(512,118,(g,w,h)=>{g.fillStyle='#12805c';g.fillRect(0,0,w,h);g.fillStyle='#fff';g.font='900 84px "Inter Black","Inter"';g.textAlign='center';g.textBaseline='middle';g.fillText('PETROL',w/2,h/2+5)})}),[0,1.68,.2335],DSP,false)
 for(const s of [-1,1]){mesh(roundedBox(.13,.30,.05,.02),dk,[s*.19,.92,.205],DSP)}
 {const g=roundedBox(.045,.15,.05,.012);mesh(g,M.cover,[.19,.93,.24],DSP);mesh(new T.CylinderGeometry(.011,.011,.12,16),M.chrome,[.19,.83,.24],DSP)}
 mesh(new T.CylinderGeometry(.028,.028,.06,24),M.steel,[.36,1.02,0],DSP).rotation.z=pi/2}
// hose, rebuilt per frame from the nozzle N to the dispenser
const hoseM=std({color:0x131416,roughness:.55}),hose=mesh(new T.BufferGeometry(),hoseM,null,car);hose.frustumCulled=false
export function setHose(N){N.updateMatrixWorld(true);const a=N.localToWorld(V(-.226,.012,0)),d=N.localToWorld(V(-.40,.012,0)).sub(a).normalize(),b=DSP.localToWorld(V(.39,1.02,0));const p1=a.clone().addScaledVector(d,.11);p1.y-=.012;const p2=a.clone().addScaledVector(d,.22);p2.y-=.12
 const lo=V(mix(a.x,b.x,.40),GY+.10,mix(a.z,b.z,.30)-.02),l2=V(mix(a.x,b.x,.72),GY+.12,mix(a.z,b.z,.72));const c=new T.CatmullRomCurve3([a,p1,p2,V(mix(p2.x,lo.x,.62),mix(p2.y,lo.y,.52),mix(p2.z,lo.z,.6)),lo,l2,V(b.x+.10,GY+.62,b.z+.06),V(b.x+.05,b.y-.05,b.z+.03),b],false,'centripetal');hose.geometry.dispose();hose.geometry=new T.TubeGeometry(c,110,.0145,14)}
