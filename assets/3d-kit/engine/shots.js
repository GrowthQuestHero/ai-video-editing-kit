// Ready-made cameras and poses, so a new Short only needs its object, its scene and one line per shot.
import {T,V,S,look,mix,cl,e,lin,snap,sin,cos,tan,pi,abs,max,exp,move,mixV,addV,shake,sunAt,keyAt,studio,GY} from 'kit'
import * as Man from 'character'
const {man,stand,bend,headT,leftArm,rootDir,near,holdOn,holdPole,touch,LREL,LBENT,LUP}=Man
// ---------- cameras ----------
// view of point p, w metres wide, seen from yaw (+ = camera goes to the right) and el (+ = from above). The point sits in the upper third, clear of the captions
export const view=(p,w,yaw=0,el=.08,fov=34,k=.30)=>{const d=w/2/(tan(fov*pi/360)*9/16),dir=V(sin(yaw)*cos(el),sin(el),cos(yaw)*cos(el)),up=V(0,1,0).addScaledVector(dir,-dir.y).normalize(),l=p.clone().addScaledVector(up,-w*k);return [l.clone().addScaledVector(dir,d),l]}
// one shot: whips in to p, then keeps creeping closer. w = how wide (face .45, bust .8, waist 1.2, whole body 2.4, hand .30, small part .05)
// from = start width x (1.6 pushes in, .6 pulls out), swing = how far it swings round while it moves, d = seconds of the whip, tip = point for the red arrow, ang = where the arrow comes from
export const shot=(q,p,w,{yaw=0,el=.08,fov=34,k=.30,from=1.5,to=.90,swing=.22,d=.32,roll=0,tip=null,ang=.6,size=1,gap}={})=>({cam:move(q,view(p,w*from,yaw-swing,el*1.2,fov,k),view(p,w,yaw,el,fov,k),view(p,w*to,yaw+swing*.35,el,fov,k),d),fov,roll:roll*(1-cl(q.u)),tip,ang,size,gap})
// a slow travel along the inside: from point a to point b
export const travel=(q,a,b,w,{yaw=.05,el=.08,fov=24,k=.30,w2=w,t0=0,t1=1,tip=null,ang=.3,size=1}={})=>({cam:mixV(view(a,w,yaw,el,fov,k),view(b,w2,yaw+.10,el,fov,k),e(q.s,t0*q.len,t1*q.len)),fov,tip,ang,size})
export const hit=(r,t,c,a=.004)=>{r.cam=addV(r.cam,shake(t,c,a));return r}                       // camera knock at second c
// switch between the real place and the dark cutaway stage. Call one of them first in every shot
export function place(p=V(-.1,.3,0),sz=1.2,dir){look(false);man.root.visible=true;sunAt(p,sz,dir)}
export function inside(p=V(0,0,0),sz=.32){look(true);man.root.visible=false;keyAt(p,sz)}
// ---------- poses: him at a counter or in the open. spot = [x, z, turn] ----------
export const SPOT=[-.20,-.52,.10]
export const headAt=()=>man.wp(man.bones.Head).add(V(0,.08,0)),chestAt=()=>man.wp(man.bones.Spine).add(V(0,.10,0))
const st=(q,[x,z,y]=SPOT,sway=1)=>stand(x,z,y,q.t,sway)
export function idle(q,o={}){st(q,o.spot);leftArm(...LREL);man.grip(0,0);Man.look(V(0,.55,2.2),.8);man.face(o.face)}
// holds the thing in his right hand. put(pos, group) places the object: at = where in his own frame, look = 'thing' | 'camera' | point
export function holds(q,obj,grip,{spot,at=[-.12,1.28,.38],from=null,dir=null,up=null,gaze='thing',thing=null,face=null,pole=null,twist=.55,bendBy=0,k=1,sway=1,hand=null,left=LBENT,roll=0}={}){
 st(q,spot,sway);if(bendBy)bend(bendBy);const p=near(...at);if(from)p.copy(near(...from).lerp(near(...at),k));obj.position.copy(p)
 if(dir){const y=rootDir(...dir).normalize(),z=(up?rootDir(...up):V(0,0,1)).clone();z.addScaledVector(y,-z.dot(y)).normalize();obj.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(y.clone().cross(z),y,z))}   // dir = where its +Y points, up = where its +Z points, both in his frame
 obj.updateMatrixWorld(true);leftArm(...left);const w=thing?obj.localToWorld(thing.clone()):obj.getWorldPosition(V());if(gaze=='thing')Man.look(w,1,roll);else if(gaze=='camera')Man.look(V(.1,.62,2.4),1,roll);else Man.look(gaze,1,roll)
 man.face(face||{});if(typeof hand=='function')hand();else if(hand)man.hand('Right',hand);else man.grip(.15,0);holdOn(obj,grip,{pole:pole?rootDir(...pole):null,twist});return w}
export function shocked(q,{spot,gaze}={}){st(q,spot);const k=snap(q.s,-.05,.28);bend(-.13*k,-.10);if(gaze)Man.look(gaze,1,.05*sin(q.s*7));else headT(-.05,.02,.05*sin(q.s*7));leftArm(...LUP,1);man.grip(0,1);man.face(Man.shock)}
// presses p with his index finger. deep(0..1) moves along dir, so animate p yourself or pass push metres
export function presses(q,p,{spot,dir=[0,-.55,.85],palm=[0,-.8,-.5],pole=null,face=null,bendBy=.12,gaze=true}={}){st(q,spot);bend(bendBy);leftArm(...LREL);if(gaze)Man.look(p,1);man.face(face||{});touch(p,rootDir(...dir),rootDir(...palm),{pole:pole?rootDir(...pole):null})}
