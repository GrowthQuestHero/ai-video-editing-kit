// Pressure cooker le siti kina bajauchha? One function per shot, names as in timeline.json (written by make.py)
import {R,T,V,S,C,W,H,mix,cl,e,lin,snap,ease,sin,cos,pi,max,min,abs,exp} from 'kit'
import {film,at,TL} from 'film'
import {shot,view,travel,hit,place,inside,holds,headAt} from 'shots'
import * as Man from 'character'
import {kitchen,thali} from './kitchen_cooker/kitchen.js'
import * as K from './kitchen_cooker/cooker.js'
const {man,stand,bend,near,rootDir,leftArm,holdOn,pinch,touch,LREL,LBENT,LUP}=Man,M=TL.moments,{W3}=K
kitchen()
const plate=thali(.125),stack=[0,1,2].map(i=>{const p=thali(.125);p.position.set(-.36,.003+i*.007,-.02);return p});import('kit').then(k=>{k.world.add(plate,...stack)})
const st=n=>TL.shots.find(a=>a[1]===n)[0]
// both arms in his own frame
const arm=(s,a,f)=>{man.aim(s+'Arm',s+'ForeArm',rootDir(...a));man.aim(s+'ForeArm',s+'Hand',rootDir(...f))},mx=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k)),flip=a=>[-a[0],a[1],a[2]]
const REST=[[.22,-1,.10],[.05,-.75,.60]],UP=[[.55,-.55,.45],[.10,.95,.35]]
// k 0 = bends over the cooker, curious; 1 = has jumped back, shocked
function jumpBack(q,k,t){const hop=.05*sin(pi*cl(k));stand(mix(.02,-.04,k),mix(-.50,-.70,k),mix(.10,.10,k),t,1);man.root.position.y+=hop;man.root.updateMatrixWorld(true);bend(mix(.32,-.20,k),0,.03*sin(t*9)*k)
 man.hand('Right','relax','open',cl(k*1.5));man.hand('Left','relax','open',cl(k*1.5));const a=mx(REST[0],UP[0],k),f=mx(REST[1],UP[1],k);arm('Left',a,f);arm('Right',flip(a),flip(f));Man.look(W3(0,.18,0),mix(.45,.75,k),.05*sin(t*8)*k);const s=.6+.4*cl(k*2);man.face({brow:2.3*s,wide:2.2*s,jaw:2.3*s})}
const plateAt=(k,t)=>{plate.position.set(mix(-.36,-.33,k),.024+.10*k,mix(-.02,-.06,k));plate.rotation.set(.12*k,0,-.10*k)}
const idlePlates=()=>{plate.position.set(-.36,.024,-.02);plate.rotation.set(0,0,0)}
const stage=(p,sz)=>{inside(p,sz)}
const pres=t=>{const a=st('push'),f=st('full');if(t<f)return .06+.58*e(t,a+.08,a+1.05);if(t<st('thin'))return mix(.64,1,e(t,f+.05,M.FULL));if(t<st('point'))return 1-.24*e(t,st('thin')+.05,M.clink);return .76+.24*e(t,st('point')+.1,M.pf-.05)}
const jp=(a,b,lo=0)=>t=>t<a?0:t<b?1:mix(1,lo,e(t,b,b+.5))
const wob=t=>.72+.28*sin(t*38)
// frame 1 and the last frame use the same function, so the Short loops
function hookView(q,t){place(V(.05,.40,-.15),.75);K.resetRig({t});idlePlates();K.setWeight(t,.0026+.0007*sin(t*38),1);K.jets(t,()=>1,{reach:.30,clear:.010,sp:.34,n:330,al:.46});K.finish();jumpBack(q,snap(t,.10,.38),t);const a=cl(t/1.2);const p=V(.120+.02*a,.262,.245-.045*a),l=V(.112+.02*a,.262+.056,-.10);return {cam:[p,l],fov:62,roll:.03*sin(t*5)*exp(-abs(t)*2)}}
const shots={
 hook:q=>hookView(q,q.t),
 loop:q=>hookView(q,q.t-TL.end),
 jump(q){place(V(.05,.45,-.25),.9);K.resetRig({t:q.t});idlePlates();K.setWeight(q.t,.0026*wob(q.t),1);K.jets(q.t,t=>1-.6*e(t,q.a+.35,q.b),{reach:.40,sp:.36,n:320,al:.40});K.finish();jumpBack(q,1,q.t);return shot(q,V(.05,.57,-.45),.90,{yaw:.10,el:.03,from:1.25,to:.93})},
 plate(q){place(V(-.05,.40,-.2),.9);K.resetRig({t:q.t});K.setWeight(q.t,0);K.rise(q.t,W3(0,.165,0),.55,{r:.008,size:.05,h:.16,al:.22,n:30});K.finish();stand(-.06,-.50,-.10,q.t);bend(.10,-.10);const k=e(q.s,.55,1.15);plateAt(k,q.t);man.face({brow:.9,smile:1.9,wide:.3});arm('Left',...REST);man.hand('Left','relax');
  const r=e(q.s,-.25,.42);const tgt=plate.position.clone();man.hand('Right','open','pinch',r);const fr=pinch(V(.0,.012,-.122),V(.1,0,1),V(0,1,0));if(r<1){const g=plate.position.clone();plate.position.add(V(.10*(1-r),.20*(1-r),-.10*(1-r)));holdOn(plate,fr,{pole:rootDir(-.7,-.6,-.35)});plate.position.copy(g)}else holdOn(plate,fr,{pole:rootDir(-.7,-.6,-.35)});Man.look(r<1||q.s<.8?tgt:V(.1,.62,2.2),1,.04);return shot(q,V(-.10,.60,-.40),.80,{yaw:-.12,el:.06,from:1.3,to:.92})},
 no(q){place(V(-.05,.40,-.2),.9);K.resetRig({t:q.t});K.setWeight(q.t,0);K.rise(q.t,W3(0,.165,0),.55,{r:.008,size:.05,h:.16,al:.22,n:30});K.finish();stand(-.06,-.50,-.10,q.t);bend(.02,0);plateAt(1,q.t);arm('Left',...REST);man.hand('Right','pinch');holdOn(plate,pinch(V(.0,.012,-.122),V(.1,0,1),V(0,1,0)),{pole:rootDir(-.7,-.6,-.35)});const x=e(q.t,M.X-.02,M.X+.12);man.face({brow:.6+.8*x,smile:1.9*(1-x),wide:.2+.9*x,jaw:.7*x});Man.look(V(.1,.62,2.2),1,.05*sin(q.s*8)*x);return hit(shot(q,V(-.08,.64,-.40),.66,{yaw:-.05,el:.05,from:1.15,to:.90,d:.2}),q.t,M.X+.06,.008)},
 open(q){stage(V(.155,.19,0),.34);K.resetRig({dark:1,t:q.t,open:e(q.s,.10,.62)});K.fog(q.t,1);K.finish();return shot(q,W3(0,.105),.36,{yaw:-.20,el:.10,from:1.25,to:.86,k:.27})},
 boil(q){stage(V(.155,.17,0),.26);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.5);K.finish();return travel(q,W3(-.02,.052),W3(.0,.105),.215,{fov:30,w2:.23,yaw:-.14,el:.10,k:.25,t1:1})},
 lid(q){stage(V(.155,.24,0),.26);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.2);K.finish();return shot(q,W3(0,.150),.27,{yaw:.16,el:.16,from:1.35,to:.9,k:.24})},
 ring(q){stage(V(.06,.22,0),.12);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.2);const g=e(q.t,M.ring-.05,M.ring+.12);K.glowRing(g*(.80+.20*sin(q.t*16)));K.finish();return shot(q,W3(-.088,.128),.066,{yaw:-.28,el:.20,from:1.6,to:.88,k:.24})},
 push(q){stage(V(.155,.19,0),.30);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.9,{al:.15});K.push(q.t,mix(.55,1.15,e(q.s,.05,.9)));K.setWeight(q.t,0,.05);K.glowRing(.25);K.finish();return shot(q,W3(-.012,.105),.285,{yaw:.10,el:.06,from:1.3,to:.92,k:.27})},
 exit(q){stage(V(.155,.26,0),.26);K.resetRig({dark:1,t:q.t});K.setWeight(q.t,0,0,false);S.environmentIntensity=1.25;K.rise(q.t,W3(0,.186),.8,{r:.002,size:.028,h:.11,al:.30,n:30,L:.8,lean:.006});K.finish();return shot(q,W3(0,.15),.31,{yaw:-.35,el:.50,from:1.25,to:.80,k:.24,swing:.4})},
 hole(q){stage(V(.155,.26,0),.10);K.resetRig({dark:1,t:q.t});K.setWeight(q.t,0,0,false);S.environmentIntensity=1.35;K.rise(q.t,W3(0,.186),.8,{r:.002,size:.022,h:.09,al:.24,n:26,L:.8,lean:.006});K.finish();return shot(q,W3(0,.1722),.052,{yaw:-.22,el:.62,from:5.2,to:.86,d:.55,k:.24,tip:W3(.0,.1722,.0010),ang:-1.0,size:.92,gap:20})},
 drop(q){stage(V(.155,.27,0),.10);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.2);K.setWeight(q.t,mix(.050,.010,e(q.s,.05,q.len)),0);K.dashes(q.t,'up',.6);K.finish();return shot(q,W3(0,.185),.094,{yaw:-.12,el:.05,from:1.35,to:.90,k:.25})},
 plug(q){stage(V(.155,.27,0),.08);const u=q.t-M.plug,k=u<0?.010*(1-e(q.t,q.a,M.plug)**1.6):.0011*abs(sin(u*22))*exp(-u*11);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.2);K.setWeight(q.t,k,0);K.dashes(q.t,u<0?'out':'plug',.55);K.finish();return hit(shot(q,W3(0,.1735),.056,{yaw:.10,el:.04,from:1.35,to:.84,k:.25}),q.t,M.plug,.0006)},
 full(q){stage(V(.155,.21,0),.30);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,2.4,{al:.16});K.push(q.t,1.15);K.setWeight(q.t,.0001,.25);K.finish();return shot(q,W3(-.012,.120),.27,{yaw:-.14,el:.05,from:1.25,to:.88,k:.27})},
 pin(q){stage(V(.155,.27,0),.06);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,2);const k=e(q.s,.1,1.2);K.setWeight(q.t,.00015+.00035*k*(.5+.5*sin(q.t*57)),.15+.55*k);K.dashes(q.t,'plug',1);K.finish();return shot(q,W3(0,.1705),.038,{yaw:-.08,el:.03,from:1.5,to:.80,k:.25})},
 whistle(q){stage(V(.155,.27,0),.12);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.6);const u=snap(q.s,-.03,.10);K.setWeight(q.t,(.0027+.0004*sin(q.t*44))*u,.9);K.jets(q.t,t=>e(t,q.a-.02,q.a+.05),{reach:.13,L:.30,clear:.0035,sp:.22,n:420,al:.42});K.dashes(q.t,'out',1);K.finish();return hit(shot(q,W3(0,.172),.104,{yaw:-.06,el:.04,from:.80,to:.94,d:.16,k:.24,tip:W3(.0150,.1602,.004),ang:2.45,size:.62,gap:16}),q.t,q.a+.02,.0016)},
 siti(q){place(V(.05,.45,-.25),.9);K.resetRig({t:q.t});idlePlates();K.setWeight(q.t,.0027*wob(q.t),1);K.jets(q.t,()=>1,{reach:.40,sp:.36,n:330,al:.40});K.finish();jumpBack(q,.92,q.t);man.face({brow:1.8,wide:1.6,smile:1.2,jaw:1});return shot(q,V(.06,.56,-.45),.84,{yaw:-.08,el:.03,from:1.2,to:.90,d:.2})},
 thin(q){stage(V(.155,.26,0),.16);K.resetRig({dark:1,t:q.t});const k=t=>mix(1,.12,e(t,q.a,q.b-.10));K.setWeight(q.t,.0027*mix(1,.4,e(q.s,.1,q.len)),mix(1,.4,q.u));K.jets(q.t,k,{reach:.26,L:.42,sp:.30,n:320});K.finish();return shot(q,W3(0,.172),.150,{yaw:.18,el:.10,from:1.25,to:.90,k:.24})},
 basyo(q){stage(V(.155,.27,0),.08);const u=q.t-M.clink,d=M.clink-.16,k=q.t<d?.0014+.0002*sin(q.t*40):u<0?.0014*(1-((q.t-d)/.16)**2):.0007*abs(sin(u*24))*exp(-u*12);K.resetRig({dark:1,t:q.t,open:1});K.fog(q.t,1.2);K.setWeight(q.t,k,u<0?.35:.35*exp(-u*10));K.jets(q.t,t=>.30*(1-e(t,q.a,M.clink-.05)),{reach:.18,L:.4,sp:.25,n:200});K.dashes(q.t,u<0?'out':'plug',u<0?.4:.35);K.finish();return hit(shot(q,W3(0,.176),.062,{yaw:-.12,el:.04,from:1.45,to:.86,k:.25}),q.t,M.clink,.0007)},
 two(q){return pots(q,V(0,.213,0),.66,{yaw:-.08,from:1.08,to:.94})},
 two95(q){return pots(q,V(.0,.208,0),.63,{to3:V(-.045,.196,0),w2:.54,yaw:-.14,fov:34})},
 hot(q){return pots(q,V(-.01,.206,0),.62,{to3:V(.045,.198,0),w2:.54,yaw:.04,fov:34})},
 soft(q){return pots(q,V(0,.150,0),.425,{yaw:0,from:1.25,to:.97,k:.12,el:.12,swing:.08})},
 point(q){return pointing(q,.95,{yaw:.12,from:1.08,up:.150})},
 cross(q){return pointing(q,.74,{yaw:-.05,from:1.2,no:1})},
 real(q){return pointing(q,.60,{yaw:.10,from:1.25,yes:1})},
}
function pots(q,p,w,o){stage(V(0,.19,0),.46);K.resetRig({dark:1,t:q.t,open:1,pot:true,left:1,right:1});K.fog(q.t,1.6);K.rise(q.t,V(-K.BX,K.TOPY+.085,-.03),1,{r:.075,size:.10,h:.24,al:.17,n:60});K.setWeight(q.t,.0001,.12);const s=e(q.t,M.soft-.10,M.soft+.42);K.potC.forEach((c,i)=>c.soft(cl(s*1.15-.05*i)));K.potP.forEach(c=>c.soft(0));K.finish();return o.to3?travel(q,p,o.to3,w,{el:.12,k:.10,...o}):shot(q,p,w,{el:.12,k:.10,swing:.14,...o})}
function pointing(q,w,{no,yes,up=0,...o}){place(V(-.05,.45,-.2),.9);K.resetRig({t:q.t});idlePlates();K.setWeight(q.t,.0001,.1);K.rise(q.t,W3(0,.165,0),.45,{r:.008,size:.05,h:.16,al:.20,n:30});K.finish();const r=snap(q.t,st('point')-.12,.35);stand(.06,-.50,.05,q.t);bend(.02,.05);arm('Left',...REST);man.hand('Left','relax');
 const p=V(mix(-.25,-.045-.235*w,r),mix(.12,.60+up*.75,r)+.012*sin(q.t*9),-.18);touch(p,rootDir(-.92,.25,.32),rootDir(.1,-.5,.8),{pole:rootDir(-.5,-.9,-.1)});const nod=yes?.10*sin((q.t-M.pf)*13)*exp(-max(0,q.t-M.pf)*2.2)*(q.t>M.pf?1:0):0,sh=no?.13*sin((q.t-M.cross+.25)*15)*e(q.t,M.cross-.25,M.cross-.1):0;Man.look(V(.08+sh*2.2,.62-nod*2,2.2),1,.03);man.face(yes?{brow:1,smile:1.8,wide:.4}:no?{brow:.3,wide:.2,frown:.7}:{brow:.8,smile:.5,wide:.3});return shot(q,V(-.045,.69+.06*w+up,-.42),w,{el:.03,to:.92,...o})}
film({shots,blur:{whistle:3,siti:3},cover(){const t=9.31;place(V(.05,.40,-.15),.75);K.resetRig({t});idlePlates();K.setWeight(t,.003,1);K.finish();jumpBack({s:1},1,t);return {cam:view(headAt(),.6),fov:34,tip:W3(0,.17)}},close(){return {cam:view(W3(0,.17),.2),tip:W3(0,.17)}}})
// ================= flat graphics on top: pressure bar, X, temperatures, words =================
const oc=document.createElement('canvas');oc.width=W;oc.height=H;const g=oc.getContext('2d'),f0=window.frame
const pop=(t,a,d=.22)=>{const u=(t-a)/d;return u<=0?0:u<.45?1.25*ease(u/.45):u<.8?mix(1.25,.95,(u-.45)/.35):u<1?mix(.95,1,(u-.8)/.2):1}
function txt(s,x,y,px,{fill='#fff',w=.10,al='center',k=1,rot=0,font='"Inter Black"'}={}){if(k<=0)return;g.save();g.translate(x,y);g.rotate(rot);g.scale(k,k);g.font=`${px}px ${font}`;g.textAlign=al;g.textBaseline='middle';g.lineJoin='round';g.lineWidth=px*w*2;g.strokeStyle='#000';g.strokeText(s,0,0);g.fillStyle=fill;g.fillText(s,0,0);g.restore()}
const lerpC=(a,b,k)=>`rgb(${a.map((v,i)=>mix(v,b[i],k)|0).join()})`,GR=[46,204,96],OR=[255,150,30],RD=[240,24,32],colAt=v=>v<.62?lerpC(GR,OR,cl(v/.62)):lerpC(OR,RD,cl((v-.62)/.36))
function rr(x,y,w,h,r){g.beginPath();g.roundRect(x,y,w,h,r)}
function bar(t,a,b,{x=128,y0=440,y1=1010}={}){if(t<a||t>=b)return;const v=pres(t),full=v>.985,k=full?1+.045*sin(t*34):1,sx=full?5*sin(t*83):0,h=y1-y0,w=74;g.save();g.translate(x+sx,(y0+y1)/2);g.scale(k,k);g.translate(-x,-(y0+y1)/2);rr(x-w/2-12,y0-12,w+24,h+24,49);g.fillStyle='#fff';g.shadowColor='rgba(0,0,0,.55)';g.shadowBlur=22;g.shadowOffsetY=6;g.fill();g.shadowColor='transparent';rr(x-w/2,y0,w,h,37);g.fillStyle='#1b222b';g.fill();g.save();rr(x-w/2,y0,w,h,37);g.clip();const lv=y1-h*v,G=g.createLinearGradient(0,y1,0,y0);for(let i=0;i<=10;i++)G.addColorStop(i/10,colAt(i/10));g.fillStyle=G;g.fillRect(x-w/2,lv+5*sin(t*12),w,h);g.fillStyle='rgba(255,255,255,.35)';g.fillRect(x-w/2+12,lv+22,10,h);g.restore();for(let i=1;i<5;i++){g.fillStyle='rgba(255,255,255,.75)';g.fillRect(x+w/2-24,y0+h*i/5-2,24,4)}g.restore()
 txt('PRESSURE',58,y1+52,40,{al:'left',w:.11,fill:'#fff'});if(full&&t<st('point'))txt('FULL!',178,y0-72,82,{fill:'#ff2a2a',k:Math.min(1.25,pop(t,t>st('point')?M.pf-.05:M.FULL-.05))})}
function X(t){const k=pop(t,M.X,.24);if(k<=0||t>=st('open'))return;g.save();g.translate(540,850);g.scale(k,k);g.rotate(.04*sin((t-M.X)*22)*exp(-(t-M.X)*6));g.lineCap='round';for(const [c,w] of [['rgba(0,0,0,.35)',148],['#fff',132],['#ee1420',96]])for(const s of [-1,1]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(-s*235,-235);g.lineTo(s*235,235);g.stroke()}g.lineWidth=96;g.strokeStyle='#ee1420';for(const s of [-1,1]){g.beginPath();g.moveTo(-s*235,-235);g.lineTo(s*235,235);g.stroke()}g.restore()}
const scr=p=>{const v=p.clone().project(C);return [(v.x*.5+.5)*1080,(.5-v.y*.5)*1920]}
function temps(t){if(t<st('two')||t>=st('point'))return;const soft=t>=st('soft'),a=soft?[270,400]:scr(V(-K.BX,.305,0)),b=soft?[790,400]:scr(V(K.BX,.325,0));const y=min(a[1],b[1])-26;txt('95°C',max(150,a[0]),y,96,{fill:'#7fd0ff',k:pop(t,M.t95-.03)});txt('~120°C',min(905,b[0]),y,t>=M.t120?104:96,{fill:'#FFD400',k:pop(t,M.t120-.03)});if(!soft)txt('Kathmandu, 1,400 m',540,300,46,{fill:'#e8eef4',w:.09,k:t>st('two')+.05?1:0})}
function words(t){if(t>=st('point')&&t<st('loop')){const p=pop(t,M.pf-.03);if(p<=0){const k=pop(t,M.kp-.03);txt('KHANA PAKYO',560,330,104,{k});const c=ease((t-M.cross+.04)/.14);if(c>0){g.save();g.lineCap='round';for(const [col,w] of [['#fff',40],['#ee1420',26]]){g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.moveTo(190,356);g.lineTo(190+740*c,356-52*c);g.stroke()}g.restore()}}else{txt('KHANA PAKYO',560,272,62,{fill:'#c9c9c9'});g.lineCap='round';g.strokeStyle='#ee1420';g.lineWidth=16;g.beginPath();g.moveTo(330,286);g.lineTo(790,258);g.stroke();txt('PRESSURE FULL',560,378,104,{fill:'#FFD400',k:p})}}
 if(t>=M.nxt+.25&&t<TL.end-.07)txt('Next: rice cooker',540,1405,46,{w:.09,k:min(1,pop(t,M.nxt+.25))})}
window.frame=(t,o)=>{const src=f0(t,o);g.setTransform(1,0,0,1,0,0);g.drawImage(src,0,0,W,H);g.setTransform(W/1080,0,0,H/1920,0,0);temps(t);bar(t,st('push'),st('exit'));bar(t,st('full'),st('siti'));bar(t,st('thin'),st('two'));bar(t,st('point'),st('loop'));X(t);words(t);return oc}

// ================= cover: three layers (kitchen, man, cooker), put together by cover.py =================
const cov0=window.cover
window.cover=(kind,o={})=>{if(kind=='arrow')return cov0(kind,o);const t=9.31,{cam:[cx,cy,cz],at:[lx,ly,lz],fov=40,mx=0,mz=-.5,drop=0,yaw=0,lean=0,roll=0,lift=.0045,face={},lk=.6,reach=.17,al=.55,hand=0}=o
 place(V(.05,.40,-.15),.75);K.resetRig({t,open:1,left:0,right:1});plate.visible=false;stack.forEach(p=>p.visible=false)
 K.fog(t,1.9);K.setWeight(t,lift,.5);K.jets(t,()=>1,{reach,L:.36,clear:.0035,sp:.22,n:560,al});K.dashes(t,'out',1);K.finish()
 stand(mx,mz,yaw,t,1);man.root.position.y-=drop;man.root.updateMatrixWorld(true);bend(lean,0,roll);const a=mx2(REST[0],UP[0],hand),f=mx2(REST[1],UP[1],hand);arm('Left',a,f);arm('Right',flip(a),flip(f));man.hand('Right','relax','open',hand);man.hand('Left','relax','open',hand)
 Man.look(W3(0,.18,0),lk);man.face(Object.assign({brow:2.3,wide:2.3,jaw:2.6},face))
 C.fov=fov;C.position.set(cx,cy,cz);C.up.set(0,1,0);C.lookAt(lx,ly,lz);C.aspect=W/H;C.updateProjectionMatrix();C.updateMatrixWorld(true)
 const keep=new Set(),add=g=>g.traverse(x=>keep.add(x)),hid=[],bg0=S.background;if(kind=='man')add(man.root);if(kind=='cook'){add(K.rig);add(K.steam.mesh||K.steam.m)}
 const drop0=new Set();if(kind=='bg'){[man.root,K.cooker,K.steam.mesh||K.steam.m].forEach(g=>g.traverse(x=>drop0.add(x)))}
 S.traverse(x=>{const on=kind=='all'||(kind=='bg'?!drop0.has(x):keep.has(x));if((x.isMesh||x.isInstancedMesh)&&!on&&x.visible){hid.push(x);x.visible=false}})
 if(kind=='man'||kind=='cook'){S.background=null;R.setClearColor(0,0)}
 R.setRenderTarget(null);R.clear();R.render(S,C);hid.forEach(x=>x.visible=true);S.background=bg0
 const px=p=>{const v=p.clone().project(C);return [(v.x*.5+.5)*1080,(.5-v.y*.5)*1920]},hb=man.wp(man.bones.Head)
 return [R.domElement,{gap:px(W3(.0140,.1607,0)),hole:px(W3(0,.1722,0)),top:px(hb.clone().add(V(0,.215,0))),chin:px(hb.clone().add(V(0,-.035,0))),left:px(W3(-.105,.05,0)),right:px(W3(.105,.05,0)),base:px(W3(0,0,0)),wtop:px(W3(0,.215,0))}]}
const mx2=(a,b,k)=>a.map((v,i)=>mix(v,b[i],k))
