// The gas pump Short, 21 shots in 26.5 s. The worked example: copy a shot from here, change the target and the words.
// Every shot gets q = {s: seconds since its start, u: 0..1, t: seconds in the film, len: its length} and returns {cam:[position, look-at], fov, roll, tip, ang}
import {T,V,mesh,cl,mix,e,lin,pi,sin,cos,abs,max,min,exp,tan,hv,mixV,snap,shake,addV,move,look,sunAt} from 'kit'
import {film,at,CLICKS} from 'film'
import {man,stand,bend,headT,lookYP,look as lookAt,leftArm,rootDir,near,holdOn,holdPole,LREL,LBENT,LUP,shock,smile} from 'character'
import {car,counter,setHose,MOUTH,dW,RN,sfs} from 'gas_station'
import {N,ext,cutG,neckG,TIP,HOLE,holeW,tipW,PIT,mech,inCar,freeN,GRIP,wL} from './nozzle.js'
import {sliceCar,setTank} from './car_cutaway.js'
import {K} from './moments.js'
const hold=(pole=holdPole(),twist=.55)=>holdOn(N,GRIP,{pole,twist}),LOW=()=>rootDir(-.7,-.55,-.45)
// real place or cutaway: switch the matching parts on
function set(cut,sliced=false){look(cut);cutG.visible=neckG.visible=cut;ext.visible=!cut;sliceCar(sliced);brimG.visible=false;man.root.visible=!cut}
// fuel just under the lip, seen from outside
const brimG=new T.Group();car.add(brimG)
const brS=mesh(new T.CircleGeometry(1,72),new T.MeshPhysicalMaterial({color:0xffa21a,emissive:0xb86000,emissiveIntensity:.55,roughness:.08,clearcoat:1,side:T.DoubleSide}),null,brimG,false);brS.rotation.x=-pi/2
const brR=[0,1,2].map(()=>{const m=mesh(new T.TorusGeometry(1,.02,6,60),new T.MeshBasicMaterial({color:0xffe9b0,transparent:true,opacity:.6,toneMapped:false}),null,brimG,false);m.rotation.x=pi/2;return m})
function brimFuel(t){brimG.visible=true;const y=-.1685+.0016*exp(-(t-2.05)*2)*sin(t*22),ax=MOUTH.x+(MOUTH.y-y)/-dW.y*dW.x;brS.position.set(ax,y,0);brS.scale.set(sfs+.003,RN+.004,1);brR.forEach((m,i)=>{const q=((t*1.5+i/3)%1);m.position.set(ax-.004,y+.0006,0);m.scale.set((.010+.022*q)*1.25,.010+.022*q,.6);m.material.opacity=.55*(1-q)})}
const h=holeW,cutaway=(q,A,B,D,d)=>{set(true);mech(q.t);return {cam:move(q,A,B,D,d),tip:h,ang:.10}}
// he looks at the spout he holds up
function heldUp(q,rock=0){stand(-.56,-.24,.86,q.t);bend(-.02);freeN(near(-.115,1.30,.335),rootDir(.20,.80,.55),rootDir(.55*sin(rock),.55,-.80*cos(rock)));leftArm(...LBENT);man.grip(.15,0);hold();return N.localToWorld(TIP.clone())}
const shots={
 hook(q){const {t}=q,c=K.click1;set(false,true);counter(31.2+3.2*min(t,c),t>c);inCar(t,c,1);stand(-.375,-.205,pi/2,t);bend(.07,-.10);const k=e(t,c+.02,c+.20),[ly,lp]=lookYP(V(.05,-.05,0));headT(mix(-1.22+.10*sin(t*2.2),ly,k),mix(-.06,lp,k),mix(.10,0,k));leftArm([.55,-.80,-.28],[-.35,-.62,.62]);man.grip(1,0);man.face({brow:mix(.1,1,k),wide:mix(-.1,.9,k)});hold(LOW());setHose(N)
  const y=mix(-.315,-.1695,Math.pow(lin(t,0,c),1.1));setTank(t,y+(t>c?.004*exp(-(t-c)*9)*sin((t-c)*40):0),t<c?1:max(0,1-(t-c)*7));sunAt(V(-.1,-.1,0),1.7)
  const A=[V(.84,.03,1.58),V(-.055,.075,-.08)],B=[V(.80,.05,1.50),V(-.040,.050,-.07)],Z=[V(.50,.12,.98),V(.055,-.105,0)];let v=mixV(A,B,Math.pow(lin(t,0,c),1.3));v=mixV(v,Z,snap(t,c+.05,.20)*.86);v=mixV(v,Z,e(t,c+.2,q.b)*.6);return {cam:addV(v,shake(t,c,.014)),fov:44,roll:.04*(1-lin(t,0,c))}},
 jolt(q){const {s,t}=q;set(false);inCar(t,K.click1,1);counter(34.18,1);stand(-.42,-.205,pi/2-.12,t);const k=snap(s,-.05,.30);bend(-.10*k,-.12);const [ly,lp]=lookYP(V(.02,-.02,.03)),w=e(s,.46,.70);headT(mix(ly*.75,-.95,w),mix(lp*.92,.02,w),.05*sin(s*7));leftArm(...LUP,1);man.grip(1,1);man.face(shock);hold(LOW());setHose(N);sunAt(V(-.3,.3,-.1),1.2)
  return {cam:mixV(mixV([V(.05,.60,1.95),V(-.29,.430,-.12)],[V(.03,.63,1.60),V(-.255,.435,-.12)],snap(s,0,.26)),[V(0,.63,1.46),V(-.265,.448,-.12)],e(s,.2,q.len)),fov:34,roll:-.03}},
 brim(q){const {t}=q;set(false);inCar(t,K.click1,1);stand(-.44,-.215,pi/2,t);headT(0,.5);leftArm(...LREL);man.grip(1,0);hold(LOW());setHose(N);brimFuel(t);sunAt(V(.10,-.12,0),.55,[-1.5,1.7,1.5]);return {cam:move(q,[V(-.33,.20,.36),V(.135,-.220,.015)],[V(-.225,.150,.245),V(.148,-.212,.013)],[V(-.180,.125,.205),V(.150,-.202,.012)],.3),fov:30}},
 squeeze(q){const {s,t}=q,p=.5+.5*sin((s-.12)*2*pi*2.35-pi/2);set(false);inCar(1e3,K.click1,p);N.position.y+=.003*p;N.rotation.z+=.012*p;stand(-.44,-.215,pi/2,t);bend(.05);leftArm(...LREL);lookAt(V(-.05,0,0),.9);man.grip(p,0);hold(LOW());setHose(N);sunAt(V(-.10,0,0),.7);return {cam:move(q,[V(-.30,.12,.92),V(-.13,-.055,0)],[V(-.17,.07,.64),V(-.088,-.085,0)],[V(-.10,.05,.585),V(-.082,-.088,0)],.30),fov:32}},
 lift(q){const {s,t}=q,k=e(s,0,.62);set(false);stand(-.56,-.24,mix(1.25,.86,k),t);bend(mix(.10,-.03,k));const p=near(-.13,.98,.44).lerp(near(-.115,1.265,.345),k);p.y+=.05*sin(pi*k)*.6;freeN(p,rootDir(mix(.02,.16,k),mix(-.35,.80,k),mix(.95,.58,k)),rootDir(0,mix(.9,.55,k),mix(.35,-.80,k)));leftArm(...LBENT);lookAt(N.localToWorld(TIP.clone()),mix(.6,1,k),.06*sin(s*4));man.grip(.15,0);man.face({brow:.75,wide:.35});hold();setHose(N);sunAt(V(-.4,.2,0),1.5);return {cam:move(q,[V(.10,.42,2.10),V(-.36,.18,0)],[V(.06,.55,1.62),V(-.30,.36,0)],[V(.02,.58,1.46),V(-.285,.385,0)],.42),fov:34}},
 inspect(q){const {s}=q;set(false);const tp=heldUp(q,.30*sin(s*3.4));lookAt(tp,1,-.10+.07*sin(s*5));man.face({brow:mix(.5,-.2,q.u),wide:.15,frown:.9*q.u});setHose(N);sunAt(V(-.3,.5,0),.9);const m=tp.clone().lerp(man.wp(man.bones.Head),.36);m.y-=.10;return {cam:move(q,[m.clone().add(V(.40,-.02,1.08)),m],[m.clone().add(V(.42,.02,.86)),m.clone().add(V(.02,0,0))],[m.clone().add(V(.32,.03,.86)),m.clone().add(V(.012,0,0))],.3),fov:34}},
 tip(q){set(false);heldUp(q);man.root.visible=false;setHose(N);sunAt(V(-.3,.6,0),.35);const f=face1(30);let v=mixV(f(.30,.55,.10),f(.080,.35,.05),snap(q.s,0,.36));v=mixV(v,f(.052,.18,0),e(q.s,.3,q.len));return {cam:v,fov:30,tip:N.localToWorld(HOLE.clone()),ang:.62,size:1.18}},
 fill(q){const {s,t}=q;set(false);inCar(t,1e9,1);counter(12.4+s*7.2,0);stand(-.44,-.215,pi/2,t);bend(.02,.05);headT(.15,.42);leftArm(...LREL);man.grip(1,0);man.face();hold(LOW());setHose(N);sunAt(V(-.2,-.1,0),1.7);return {cam:move(q,[V(-1.72,.72,1.70),V(-.30,.27,-.05)],[V(-1.40,.58,1.34),V(-.20,.215,-.02)],[V(-1.22,.50,1.12),V(-.12,.165,0)],.40),fov:38}},
 air:q=>cutaway(q,hv(h,.200,.10,.08),hv(h,.066,.14,.09),hv(h,.050,.22,.12),.45),
 tube(q){const A=hv(h.clone().lerp(wL(.24,-.05),.35),.075,.10,.06),B=hv(wL(.165,-.012),.110,.10,.05),D=hv(wL(.078,.012),.098,.05,.04),r=cutaway(q,A,B);r.cam=mixV(mixV(A,B,e(q.s,0,1.0)),D,e(q.s,.70,q.len-.12));return r},
 rise:q=>{const r=cutaway(q,hv(h,.1),hv(h,.1));r.cam=mixV(hv(h.clone().add(V(0,-.030,0)),.165,.08,.11,.20),hv(h.clone().add(V(0,-.012,0)),.105,.10,.09,.24),e(q.s,0,q.len));return r},
 cover:q=>cutaway(q,hv(h,.110,.10,.08),hv(h,.056,.16,.10),hv(h,.049,.20,.12),.30),
 block:q=>{const r=cutaway(q,hv(h,.1),hv(h,.1));r.cam=mixV(hv(h,.036,-.12,.10),hv(h,.050,.02,.07),e(q.s,0,q.len));return r},
 suck:q=>cutaway(q,hv(wL(.066,.012),.150,.06,.05),hv(wL(.066,.018),.082,.05,.04),hv(wL(.066,.018),.072,.09,.05),.34),
 disc:q=>{const r=cutaway(q,hv(h,.1),hv(h,.1));r.cam=mixV(hv(wL(.066,.020),.050,-.10,.05),hv(wL(.066,.018),.060,.08,.05),e(q.s,0,q.len));return r},
 latch:q=>cutaway(q,hv(wL(.066,.004),.078,.04,.03),hv(wL(.066,0),.044,.10,.03),hv(wL(.066,0),.040,.16,.04),.42),
 spring:q=>{const r=cutaway(q,hv(h,.1),hv(h,.1));r.cam=mixV(hv(wL(-.010,.012),.052,-.12,.06),hv(wL(-.010,.008),.070,.06,.04),e(q.s,0,q.len));return r},
 slam(q){const r=cutaway(q,hv(h,.1),hv(h,.1)),{t}=q;let v=mixV(hv(wL(.030,-.006),.165,.05,.03),hv(wL(.026,-.004),.142,.07,.04),e(t,q.a,K.slam));v=mixV(v,hv(wL(-.004,0),.090,.05,.03),snap(t,K.slam+.08,.16));r.cam=addV(v,shake(t,K.slam+.10,.0035));return r},
 heard(q){const {s,t}=q,k=e(s,.10,.42);set(false);stand(-.56,-.24,.62,t);bend(-.02);freeN(near(-.16,1.16,.36),rootDir(.20,.72,.66),rootDir(0,.68,-.73));leftArm(...LBENT);const [cy,cp]=lookYP(V(0,.66,2.2)),[ly,lp]=lookYP(N.localToWorld(TIP.clone())),n=max(0,s-.42);headT(mix(ly,cy,k),mix(lp,cp,k)+.10*sin(n*13)*exp(-n*3),.07*k);man.grip(.15,0);man.face({brow:.65*k,smile:k,wide:.1});hold();setHose(N);sunAt(V(-.4,.2,0),1.4);return {cam:move(q,[V(.02,.55,1.95),V(-.40,.28,0)],[V(-.06,.62,1.32),V(-.405,.395,0)],[V(-.10,.63,1.20),V(-.41,.41,0)],.30),fov:34}},
 // he offers the nozzle to the camera, spout tipped down so the hole faces us
 show(q){const {s,t}=q,k=snap(s,-.02,.30);set(false);stand(-.62,-.30,.18,t,.6);bend(.03,.10);freeN(near(mix(-.10,-.06,k),mix(1.12,1.285,k),mix(.34,.44,k)),rootDir(.20,-.16,.95),rootDir(.05,.97,.18),0,1);leftArm(...LBENT);const [cy,cp]=lookYP(V(-.42,.52,1.15));headT(cy,cp+.03,.08);man.grip(.15,0);man.face(smile);hold(rootDir(-.8,-.6,-.1),.5);setHose(N);sunAt(V(-.3,.3,.2),1.3);return {cam:move(q,[V(-.34,.40,1.95),V(-.50,.33,0)],[V(-.38,.36,1.30),V(-.475,.285,0)],[V(-.385,.36,1.20),V(-.47,.28,0)],.32),fov:44,tip:N.localToWorld(HOLE.clone()),ang:.80}},
 air2:q=>cutaway({...q,t:K.cover+(q.t-(q.b-.64))*.72},hv(h,.110,.12,.09),hv(h,.054,.16,.10),hv(h,.040,.22,.12),.32),
}
// a view straight onto the hole while he holds the nozzle: f(width, up, side)
function face1(fov){const w=N.localToWorld(HOLE.clone()),n=V(sin(-PIT),cos(-PIT),0).applyQuaternion(N.quaternion),x=V(cos(-PIT),-sin(-PIT),0).applyQuaternion(N.quaternion),y=n.clone().cross(x),off=tan(fov*pi/360);return (width,a,b)=>{const D=width/2/(off*9/16),dir=n.clone().addScaledVector(y,a).addScaledVector(x,b).normalize(),p=w.clone().addScaledVector(dir,D),c=dir.clone().negate(),up=V(0,1,0).addScaledVector(c,-c.y).normalize().multiplyScalar(-D*off*.36);return [p.add(up),w.clone().add(up)]}}
function coverPose(){set(false);counter(34.18,1);stand(-.62,-.30,.25,0);bend(0,.04);freeN(near(-.045,1.35,.40),rootDir(.20,.95,.15),rootDir(-.9,.3,.1),0,1);leftArm(...LREL);const [y,p]=lookYP(N.localToWorld(HOLE.clone()));headT(y*.55,p*.5,.06);man.grip(.15,0);man.face({brow:1.8,wide:1.4,jaw:1.1});hold(rootDir(-.8,-.6,-.1),.5);setHose(N);sunAt(V(-.5,.4,0),1.2)}
film({shots,blur:{tube:3},
 cover(){coverPose();return {cam:[V(-.42,.72,1.75),V(-.50,.60,-.2)],fov:34,tip:N.localToWorld(HOLE.clone())}},
 close(){coverPose();return {cam:face1(30)(.040,.35,.05),fov:30,only:N,bg:0xd7e6f2,tip:N.localToWorld(HOLE.clone())}}})
