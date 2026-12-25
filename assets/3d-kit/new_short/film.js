// The shots of this Short, one per line. Names must match "shots" in story.json. Two worked examples: this one and example_gas_pump/film.js.
// q = {t: second of the film, s: second of the shot, u: 0..1 through the shot, len, a: start, b: end}
import {T,V,S,world,mix,cl,e,lin,snap,sin,cos,pi,max,abs} from 'kit'
import {film,at,CLICKS} from 'film'
import {shot,view,travel,hit,place,inside,holds,headAt,shocked} from 'shots'
import {man,clicker,CLICKER,pinch,look,think,smile,shock,curious} from 'character'
import {room} from 'room'
import {pen,setPen,TOP,TIP,PUSH,cut,setInside,P} from './object.js'
room('office')
const [C1,C2]=CLICKS,GRIP=clicker(V(0,TOP-PUSH,0),V(0,-1,0),V(.6,0,.8)),FINGERS=pinch(V(0,-.046,0),V(0,1,0),V(1,0,.5))
const tap=(t,c)=>e(t,c-.13,c)*(1-e(t,c+.05,c+.20))                                   // thumb down and up again around second c
const thumb=k=>()=>man.hand('Right',CLICKER.up,CLICKER.down,k)
// he holds the pen in his fist, thumb on the button. push 0..1, out = tip out or not
function clicking(q,push,out,o={}){place(V(-.05,.35,-.2),o.sz||.55);setPen(out,push);holds(q,pen,GRIP,{at:[-.05,1.33,.40],dir:[.10,1,.10],up:[0,0,1],hand:thumb(push),thing:V(0,-.03,0),...o})}
const mid=()=>pen.localToWorld(V(0,-.015,0)),tip=()=>pen.localToWorld(TIP.clone())
const out=t=>t<C1?0:t<C2?1:0
const taps=(q,L)=>L.reduce((a,c)=>max(a,tap(q.t,c)),0)
const shots={
 hook(q){clicking(q,tap(q.t,C1),out(q.t),{face:curious,sz:.35});const a=shot(q,mid(),.27,{from:1.0,to:.92,yaw:.05,d:.28}),b=view(tip(),.105,.10,.0,34,.18),k=snap(q.t,C1-.02,.22);a.cam=a.cam.map((v,i)=>v.clone().lerp(b[i],k));return hit(a,q.t,C1,.004)},
 out(q){clicking(q,0,1,{sz:.2});return shot(q,tip(),.062,{yaw:.30,el:-.05,from:1.4,fov:28,k:.22,tip:tip(),ang:-.75})},
 hide(q){clicking(q,tap(q.t,C2),out(q.t),{sz:.25});const r=shot(q,pen.localToWorld(V(0,-.05,0)),.20,{yaw:-.35,from:1.35,to:.55,k:.22});return hit(r,q.t,C2,.003)},
 same(q){const a=at('same button');clicking(q,taps(q,[a+.12,a+.50]),q.t>a+.12&&q.t<a+.50?1:0,{sz:.7,face:curious});return shot(q,headAt().lerp(mid(),.55),.66,{yaw:-.28,el:.10,from:1.5})},
 wonder(q){place(V(-.1,.5,-.3),.7);setPen(0,0);holds(q,pen,FINGERS,{at:[-.13,1.50,.33],dir:[.35,1,.05],up:[0,0,1],hand:'pinch',face:think,roll:.07*sin(q.s*3)});return shot(q,headAt().lerp(mid(),.30),.52,{yaw:.18,el:-.02,from:1.35})},
 into(q){inside(P(0,0),.14);setInside(0);return travel(q,P(0,-.012),P(0,.016),.21,{w2:.052,yaw:-.18,t1:.92})},
 wheel(q){inside(P(0,.016),.05);setInside(0,.42*e(q.s,.05,.30));return shot(q,P(0,.0135),.030,{fov:24,yaw:.10,from:1.5,k:.26,tip:P(.0010,.0100,.0034),ang:1.0})},
 teeth(q){inside(P(0,.016),.04);setInside(0,.42,.0034+.0008*sin(q.s*9));return shot(q,P(0,.0165),.0175,{fov:24,yaw:-.22,el:.22,from:1.5,k:.26})},
 push(q){inside(P(0,.016),.06);setInside(0,.42*e(q.s,.16,.55));return shot(q,P(0,.030),.060,{fov:24,yaw:-.12,from:.72,to:.62,k:.28})},
 turn(q){inside(P(0,.016),.04);setInside(0,.42+.20*e(q.s,.10,.45));return shot(q,P(0,.0125),.024,{fov:24,yaw:.20,el:.14,from:1.4,k:.26})},
 ledge(q){inside(P(0,.016),.04);setInside(0,.62+.36*e(q.t,at('catches')-.14,at('catches')+.04));return shot(q,P(0,.0165),.025,{fov:24,yaw:-.10,el:.02,from:1.5,k:.26,tip:P(.0004,.0186,.0056),ang:.9})},
 stays(q){inside(P(0,-.066),.05);setInside(1);return shot(q,P(0,-.070),.040,{fov:24,yaw:.16,from:1.6,k:.26})},
 slot(q){inside(P(0,.016),.04);const d=at('a slot');setInside(1,q.t<d-.10?.62*e(q.s,.05,.50):.62+.36*e(q.t,d-.10,d+.12));return shot(q,P(0,.0165),.028,{fov:24,yaw:.30,el:.05,from:1.4,k:.26,tip:P(.0036,.0215,.0042),ang:.8})},
 back(q){inside(P(0,-.050),.05);setInside(1,.62+.36*e(q.s,.18,.55));return shot(q,P(0,-.050),.036,{fov:24,yaw:-.20,from:1.5,k:.26})},
 pull(q){inside(P(0,-.066),.05);setInside(1,.62+.36*e(q.s,.10,.36));return shot(q,P(0,-.074),.032,{fov:24,yaw:.10,from:1.3,k:.26})},
 fast(q){const L=['out in','in out in','out in#2'].map((w,i)=>i<2?at(w):at('out in',2));L.push(L[2]+.40);const n=L.filter(c=>q.t>=c).length;clicking(q,taps(q,L),n%2,{sz:.6,face:smile,gaze:'camera'});return shot(q,headAt().lerp(mid(),.62),.52,{yaw:.22,from:1.5})},
 show(q){place(V(-.05,.4,-.2),.6);setPen(1,0);holds(q,pen,FINGERS,{at:[-.02,1.38,mix(.36,.50,snap(q.s,0,.3))],dir:[.30,1,.25],up:[0,0,1],hand:'pinch',face:smile,gaze:'camera'});return shot(q,headAt().lerp(mid(),.45),.60,{yaw:-.12,from:1.5,tip:pen.localToWorld(V(0,.070,0)),ang:.9})},
}
film({shots,
 cover(){place(V(-.1,.4,-.2),.8);setPen(1,0);holds({t:0,s:1},pen,FINGERS,{at:[.19,1.60,.30],dir:[.25,1,.10],up:[0,0,1],hand:'pinch',face:{brow:1.6,wide:1.4,jaw:1.1},gaze:'camera',roll:.08});return {cam:view(headAt(),.9,.05,.02),fov:34,tip:pen.localToWorld(V(0,.020,0))}},
 close(){inside(P(0,.016),.05);setInside(0,.42);return {cam:view(P(0,.0135),.028,.10,.10,24),fov:24,tip:P(.0010,.0100,.0034)}}})
