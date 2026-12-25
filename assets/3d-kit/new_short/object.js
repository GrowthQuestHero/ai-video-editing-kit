// The object of this Short: a click pen. Swap this file for the new object. Units are metres, +Y is up along the pen, the tip is at the bottom.
// Export: the outside (parent = world, goes in his hand), the inside (parent = studio, the dark cutaway stage), and one function that moves the mechanism.
import {T,V,world,studio,group,mesh,std,M,cyl,tube,spring,wheel,halfPipe,cl,ease,mix,e,lin,sin,cos,abs,pi,floor,dbl} from 'kit'
import {at,CLICKS} from 'film'
export const OUT=.0046,PUSH=.0068,TOP=.0790          // how far the tip travels, how far the thumb pushes, height of the button
const blue=new T.MeshPhysicalMaterial({color:0x1b62d8,roughness:.25,clearcoat:1,clearcoatRoughness:.08}),brass=std({color:0xe3b04b,metalness:.85,roughness:.28})
// ---------- outside ----------
export const pen=group(world)
mesh(cyl(.0060,.0060,.120,48),blue,[0,.002,0],pen);mesh(cyl(.0061,.0057,.030,48),M.blk,[0,-.052,0],pen);for(let i=0;i<6;i++)mesh(new T.TorusGeometry(.0060,.0005,8,48).rotateX(pi/2),M.blk,[0,-.041-i*.0042,0],pen)
mesh(cyl(.0057,.0019,.013,48),M.chrome,[0,-.0735,0],pen);mesh(cyl(.0063,.0063,.0035,48),M.chrome,[0,.0605,0],pen)
{const c=group(pen);mesh(new T.BoxGeometry(.0034,.042,.0011),M.chrome,[0,.042,.0088],c);mesh(new T.BoxGeometry(.0034,.0013,.0040),M.chrome,[0,.0605,.0076],c);mesh(new T.SphereGeometry(.0014,16,12),M.chrome,[0,.0225,.0079],c);c.rotation.y=pi*.75}
const btn=mesh(cyl(.0031,.0031,.019,32),M.chrome,[0,.0695,0],pen),nib=group(pen)
mesh(cyl(.0014,.0004,.0062,24),brass,[0,-.0817,0],nib);mesh(cyl(.0014,.0014,.008,24),brass,[0,-.0747,0],nib)
export const TIP=V(0,-.0850,0)
// k = 0 tip hidden, 1 tip out. push = 0..1 how far the thumb is down
export function setPen(k,push){nib.position.y=(1-k)*OUT*1.15;btn.position.y=.0695-mix(OUT*k,PUSH,push)}
// ---------- inside: guide ring with slots, green wheel that turns, blue pusher, refill, spring ----------
export const cut=group(studio),A=pi/2,LEDGE=.0200,DEEP=.0066                 // 4 slots, a step is 45 degrees
const slotted=a=>{const x=((a/A)%1+1)%1;return x>.30&&x<.70?LEDGE+DEEP:LEDGE+.0016*(((x+.30)%1)/.6)}
const shell=std({color:0x3f7fe0,roughness:.45,side:T.DoubleSide}),rimM=std({color:0xdfe8f4,roughness:.5,side:T.DoubleSide})
mesh(halfPipe(.0056,.0068,-.060,.062,80),shell,null,cut);for(const s of [-1,1])mesh(new T.BoxGeometry(.0013,.122,.0004),rimM,[s*.0062,.001,.0001],cut)
mesh(wheel({ri:t=>.0056,ro:.0068,bot:-.0601,top:-.060,seg:60,from:pi/2,to:1.5*pi}),shell,null,cut);{const n=[];for(let i=0;i<=20;i++)n.push([mix(.0056,.0016,i/20),mix(-.060,-.080,i/20)]);const g=new T.LatheGeometry(n.map(p=>new T.Vector2(...p)),60,pi/2,pi);mesh(g,dbl(M.steel),null,cut)}
const guide=mesh(wheel({ri:.0036,ro:.0055,bot:slotted,top:.0345,seg:720}),std({color:0xffc928,emissive:0x6a4a00,emissiveIntensity:.35,roughness:.4,side:T.DoubleSide}),null,cut)
export const rotor=group(cut),pusher=group(cut),refill=group(cut)
const green=dbl(M.latch),tooth=n=>a=>{const x=((a*n/(2*pi))%1+1)%1;return x}
mesh(wheel({ri:0,ro:.0034,bot:.0120,top:a=>.0212+.0018*tooth(8)(a),seg:720}),green,null,rotor)
for(let i=0;i<4;i++){const c=(i+.5)*A;mesh(wheel({ri:.0030,ro:.0053,bot:.0140,top:a=>LEDGE+DEEP-.0004-.0016*(1-cl((a-c+.29)/.58)),seg:24,from:c-.29,to:c+.29}),green,null,rotor)}
const bluM=dbl(M.valve);mesh(wheel({ri:.0010,ro:.0033,bot:a=>.0216+.0018*tooth(8)(a),top:.0640,seg:720}),bluM,null,pusher);mesh(cyl(.0031,.0031,.018,32),M.chrome,[0,.0720,0],pusher)
const inkM=std({color:0x1746b8,emissive:0x0a1c58,emissiveIntensity:.5,roughness:.3});mesh(cyl(.0019,.0019,.074,24),std({color:0xf2f4f7,roughness:.35}),[0,-.0255,0],refill);mesh(cyl(.00195,.00195,.048,24),inkM,[0,-.034,0],refill);mesh(cyl(.0030,.0030,.0016,24),M.steel,[0,-.0400,0],refill);mesh(cyl(.0014,.0014,.013,20),brass,[0,-.0675,0],refill);mesh(cyl(.0014,.0004,.0062,24),brass,[0,-.0771,0],refill)
const coil=mesh(spring(.0036,1,9,.00042),std({color:0xe8edf2,metalness:.7,roughness:.3}),[0,-.0600,0],cut)
// the refill's height for every moment of one push (u 0..1). from = 1 when the tip starts out. Down past the ring, turn, up again
function step(u,from){const y0=from?-OUT:0,y1=from?0:-OUT;return {y:u<.6?mix(y0,-PUSH,e(u,0,.42)):mix(-PUSH,y1,e(u,.62,.95)),turn:.5*e(u,.42,.56)+.5*e(u,.64,.84)}}
// n = pushes done so far, u = how far the next one is, lift = pulls the blue pusher up a little so the teeth show
export function setInside(n,u=0,lift=0){const s=step(u,n%2);rotor.rotation.y=-(n+s.turn)*A/2;rotor.position.y=refill.position.y=s.y;pusher.position.y=s.y+.0002+lift;coil.scale.y=.0192+s.y;return s}
export const P=(x,y,z=0)=>cut.localToWorld(V(x,y,z))          // a point inside the pen, for the cameras
cut.rotation.z=-.22
