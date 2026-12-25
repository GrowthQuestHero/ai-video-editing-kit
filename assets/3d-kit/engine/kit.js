// FAST 3D kit: renderer, reflections, textures, materials and shape helpers shared by every Short.
// Units are metres. The floor is at y = GY (-0.95), so the origin sits at waist height, where hands and tables are.
import * as T from './lib/three.js'
export {T}
const QS=new URLSearchParams(location.search)
export const W=+(QS.get('w')||1080),H=+(QS.get('h')||1920)
export const R=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true})
R.setPixelRatio(1);R.setSize(W,H);document.body.append(R.domElement)
R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap
R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1;R.outputColorSpace=T.SRGBColorSpace
export const S=new T.Scene(),C=new T.PerspectiveCamera(45,9/16,.004,900)
export const V=(x,y,z)=>new T.Vector3(x,y,z),pi=Math.PI,{tan,sin,cos,abs,min,max,hypot,atan2,sqrt,exp,floor}=Math
export const cl=x=>max(0,min(1,x)),ease=x=>cl(x)**2*(3-2*cl(x)),mix=(a,b,t)=>a+(b-a)*t
export const e=(t,a,b)=>ease((t-a)/(b-a)),lin=(t,a,b)=>cl((t-a)/(b-a))
let seed=11;export const rand=()=>(seed=seed*16807%2147483647)/2147483647
export const GY=-.95
// ---------- environment for reflections ----------
export const pmrem=new T.PMREMGenerator(R)
export const envIn=(()=>{const env=new T.Scene();env.background=new T.Color(0x56606b)
 env.add(new T.Mesh(new T.BoxGeometry(10,10,10),new T.MeshBasicMaterial({color:0x7d8792,side:T.BackSide})))
 const panel=(c,w,h,p)=>{const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:c,side:T.DoubleSide}));m.position.set(...p);m.lookAt(0,0,0);env.add(m)}
 panel(0xffffff,5,2.2,[0,3.5,2]);panel(0xfff1dd,3,3,[3.5,1,-1]);panel(0xdce8f6,3,2,[-3.5,2,0]);panel(0x2a2a2a,9,9,[0,-4.5,.01])
 return pmrem.fromScene(env,.03).texture})()
export const envSky=(()=>{const env=new T.Scene(),g=new T.SphereGeometry(5,64,32),p=g.attributes.position,col=[]
 const top=new T.Color(0x3d7fd0),hor=new T.Color(0xd6e6f2),gnd=new T.Color(0x3b3935),c=new T.Color()
 for(let i=0;i<p.count;i++){const y=p.getY(i)/5;if(y>0)c.copy(hor).lerp(top,Math.pow(y,.6));else c.copy(hor).lerp(gnd,Math.min(1,-y*6));col.push(c.r,c.g,c.b)}
 g.setAttribute('color',new T.Float32BufferAttribute(col,3));env.add(new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.BackSide})))
 const sunD=new T.Mesh(new T.SphereGeometry(.35,16,8),new T.MeshBasicMaterial({color:new T.Color(30,27,22)}));sunD.position.set(2.2,3.4,-2.6);env.add(sunD)
 for(const [x,z,w] of [[-4.6,1,3],[4.6,-.5,2.5],[0,4.6,4]]){const b=new T.Mesh(new T.BoxGeometry(w,1.2,.2),new T.MeshBasicMaterial({color:0x8a8780}));b.position.set(x,.5,z);b.lookAt(0,.5,0);env.add(b)}
 return pmrem.fromScene(env,.02).texture})()
S.environment=envIn;S.environmentIntensity=.65
// ---------- canvas textures ----------
export const canvasTex=(w,h,draw,srgb=true)=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);if(srgb)t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.wrapS=t.wrapT=T.RepeatWrapping;return t}
export const speckle=(g,w,h,n,a,lo,hi)=>{for(let i=0;i<n;i++){const v=lo+rand()*(hi-lo)|0;g.fillStyle=`rgba(${v},${v},${v},${a*(.4+rand()*.6)})`;g.fillRect(rand()*w,rand()*h,1+rand()*1.6,1+rand()*1.6)}}
export const grainTex=canvasTex(512,512,(g,w,h)=>{g.fillStyle='#808080';g.fillRect(0,0,w,h);speckle(g,w,h,60000,.5,40,220)},false)
export const fabricTex=canvasTex(512,512,(g,w,h)=>{g.fillStyle='#2a2b2e';g.fillRect(0,0,w,h);speckle(g,w,h,50000,.35,10,90)
 g.strokeStyle='rgba(255,255,255,.05)';for(let y=0;y<h;y+=3){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke()}})
export function roundedBox(w,h,d,r,seg=8){const g=new T.BoxGeometry(w,h,d,seg,seg,seg),p=g.attributes.position,v=new T.Vector3(),c=new T.Vector3()
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);c.set(max(-w/2+r,min(w/2-r,v.x)),max(-h/2+r,min(h/2-r,v.y)),max(-d/2+r,min(d/2-r,v.z)));v.sub(c).normalize().multiplyScalar(r).add(c);p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();return g}
export const mesh=(g,m,p,parent,cast=true)=>{const o=new T.Mesh(g,m);if(p)o.position.set(...p);o.castShadow=cast;o.receiveShadow=true;if(parent)parent.add(o);return o}
export const cylZ=(r0,r1,h,seg=40)=>{const g=new T.CylinderGeometry(r0,r1,h,seg);g.rotateX(pi/2);return g}   // axis along Z
export const std=(o)=>new T.MeshStandardMaterial(o)
// ready-made materials. Bright emissive ones (blue, green, white, pink, yellow) are for parts in a cutaway
export const M={
 cover:new T.MeshPhysicalMaterial({color:0xc21a1c,roughness:.38,clearcoat:.5,clearcoatRoughness:.3,bumpMap:grainTex,bumpScale:.12}),
 blk:std({color:0x17181a,roughness:.6,bumpMap:grainTex,bumpScale:.4}),
 chrome:std({color:0xdfe3e8,metalness:1,roughness:.2}),steel:std({color:0xb9bec5,metalness:.9,roughness:.32}),
 cut:std({color:0xb4bac2,metalness:.35,roughness:.5,bumpMap:grainTex,bumpScale:.15}),
 lever:std({color:0x2b2e33,metalness:.5,roughness:.42}),
 valve:std({color:0x2a86ff,emissive:0x0a2f70,emissiveIntensity:.35,roughness:.35,metalness:.1}),
 latch:std({color:0x2fd07a,emissive:0x0a5a2c,emissiveIntensity:.35,roughness:.38,metalness:.1}),
 pin:std({color:0xf4f0ff,emissive:0x555066,emissiveIntensity:.3,roughness:.35,metalness:.2}),
 rubber:std({color:0xff3f5e,emissive:0x7a0a20,emissiveIntensity:.45,roughness:.55,side:T.DoubleSide}),
 air:new T.MeshPhysicalMaterial({color:0x62d8ff,emissive:0x1580a8,emissiveIntensity:.5,roughness:.25,transparent:true,opacity:.55,side:T.DoubleSide,depthWrite:false}),
 bub:std({color:0xffffff,emissive:0xbdefff,emissiveIntensity:.9,roughness:.2}),
 fuel:new T.MeshPhysicalMaterial({color:0xffa81c,emissive:0xe07800,emissiveIntensity:.55,roughness:.12,transparent:true,opacity:.62,side:T.DoubleSide,depthWrite:false}),
 streak:std({color:0xffe08a,emissive:0xffa31a,emissiveIntensity:.8,roughness:.3}),
 dark:std({color:0x0a0b0d,roughness:.8,side:T.DoubleSide}),
 neck:std({color:0x7d8794,roughness:.55,metalness:.3,side:T.DoubleSide}),
 paint:new T.MeshPhysicalMaterial({color:0x3f8fd0,metalness:.15,roughness:.36,clearcoat:1,clearcoatRoughness:.06}),
}
export const shape=(p,holes=[])=>{const s=new T.Shape(p.map(a=>new T.Vector2(...a)));holes.forEach(h=>s.holes.push(new T.Path(h.map(a=>new T.Vector2(...a)))));return s}
// sweep a circular arc section along an in-plane path
export function sweep(path,r0,a0,a1,seg=24){const pos=[],idx=[],n=path.length,nor=[];for(let i=0;i<n;i++){const p=path[i],q=path[min(n-1,i+1)],o=path[max(0,i-1)],tx=q.x-o.x,ty=q.y-o.y,L=hypot(tx,ty),nx=-ty/L,ny=tx/L,r=typeof r0=='function'?r0(i/(n-1)):r0
  for(let j=0;j<=seg;j++){const a=a0+(a1-a0)*j/seg;pos.push(p.x+nx*cos(a)*r,p.y+ny*cos(a)*r,p.z+sin(a)*r);nor.push(nx*cos(a),ny*cos(a),sin(a))}}
 for(let i=0;i<n-1;i++)for(let j=0;j<seg;j++){const a=i*(seg+1)+j,b=a+1,c=a+seg+1,d=c+1;idx.push(a,c,b,b,c,d)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setIndex(idx);g.userData.ring=seg*6;return g}
export const ribbon=(A,B,z=0)=>{const pos=[],idx=[];A.forEach((p,i)=>{pos.push(p.x,p.y,z,B[i].x,B[i].y,z);if(i){const k=i*2;idx.push(k-2,k-1,k,k,k-1,k+1)}});const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g}
export const dbl=m=>{const c=m.clone();c.side=T.DoubleSide;return c}
// ---------- quick shapes ----------
export const cyl=(r0,r1,h,seg=40)=>new T.CylinderGeometry(r0,r1,h,seg)            // axis along Y
export const cylX=(r0,r1,h,seg=40)=>{const g=cyl(r0,r1,h,seg);g.rotateZ(pi/2);return g}   // axis along X
export const tube=(pts,r,seg=80,rad=12,closed=false)=>new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>p.isVector3?p:V(...p)),closed,'centripetal'),seg,r,rad,closed)
// outline in x,y, thickness d centred on z=0, soft edges. back=true puts it behind z=0 (use for cutaways)
export const slab=(pts,d,bevel=.0015,holes=[],back=false)=>{const b=min(bevel,d/3),g=new T.ExtrudeGeometry(pts.isShape?pts:shape(pts,holes),{depth:max(.0001,d-2*b),bevelEnabled:b>0,bevelThickness:b,bevelSize:b*.6,bevelSegments:3,curveSegments:16});g.translate(0,0,back?-d+b:-d/2+b);return g}
export const spring=(r,len,turns,wire,k=1)=>{const p=[];for(let i=0;i<=turns*24;i++){const u=i/(turns*24),a=u*turns*2*pi;p.push(V(r*cos(a),u*len*k,r*sin(a)))}return new T.TubeGeometry(new T.CatmullRomCurve3(p),turns*32|0,wire,7)}   // coil along +Y from the origin
// round body whose top and bottom edge change with the angle: ratchets, cams, slotted rings. ri/ro = inner/outer radius (numbers or functions of the angle), top/bot = height at angle a (0..2pi), from/to = part of the circle
export function wheel({ri=0,ro,top,bot,seg=360,from=0,to=2*pi}){const f=v=>typeof v=='function'?v:()=>v,I=f(ri),O=f(ro),A=f(top),B=f(bot),pos=[],idx=[],q=(a,b,c,d)=>{const n=pos.length/3;pos.push(...a,...b,...c,...d);idx.push(n,n+1,n+2,n,n+2,n+3)}
 const P=(a,r,y)=>[r*sin(a),y,r*cos(a)];for(let i=0;i<seg;i++){const a=mix(from,to,i/seg),b=mix(from,to,(i+1)/seg),m=(a+b)/2,ra=O(a),rb=O(b),ia=I(a),ib=I(b),ta=A(a),tb=A(b),ya=B(a),yb=B(b);q(P(a,ra,ya),P(b,rb,yb),P(b,rb,tb),P(a,ra,ta));q(P(b,ib,yb),P(a,ia,ya),P(a,ia,ta),P(b,ib,tb));q(P(a,ra,ta),P(b,rb,tb),P(b,ib,tb),P(a,ia,ta));q(P(a,ia,ya),P(b,ib,yb),P(b,rb,yb),P(a,ra,ya))}
 if(to-from<2*pi-1e-3)for(const [a,k] of [[from,1],[to,-1]]){const c=[P(a,I(a),B(a)),P(a,O(a),B(a)),P(a,O(a),A(a)),P(a,I(a),A(a))];k>0?q(...c):q(...c.reverse())}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g}
// half shell of a pipe, open towards the camera: the back wall of a cutaway. Axis along Y
export const halfPipe=(ri,ro,y0,y1,seg=60)=>wheel({ri,ro,bot:y0,top:y1,seg,from:pi/2,to:1.5*pi})
// flat gear outline for slab(): r = pitch radius, n teeth, h = tooth height, hole = radius of the bore
export const gear=(r,n,h=r*.18,hole=r*.25)=>{const p=[],w=2*pi/n;for(let i=0;i<n;i++)for(const [k,x] of [[0,-h/2],[.18,-h/2],[.32,h/2],[.62,h/2],[.76,-h/2]])p.push([(r+x)*cos((i+k)*w),(r+x)*sin((i+k)*w)]);const o=[];if(hole)for(let i=32;i>0;i--)o.push([hole*cos(i*pi/16),hole*sin(i*pi/16)]);const s=shape(p,hole?[o]:[]);return s}
export const group=(parent,p)=>{const g=new T.Group();if(p)g.position.set(...p);(parent||S).add(g);return g}
export const glow=(c,k=.5)=>std({color:c,emissive:c,emissiveIntensity:k,roughness:.35})
export const sign=(text,w,h,{bg='#12805c',fg='#ffffff',size=.72,font='900 {}px "Inter Black","Inter",sans-serif'}={})=>new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({toneMapped:false,map:canvasTex(512,max(32,512*h/w|0),(g,a,b)=>{g.fillStyle=bg;g.fillRect(0,0,a,b);g.fillStyle=fg;let s=b*size;g.font=font.replace('{}',s|0);const m=g.measureText(text).width;if(m>a*.92){s*=a*.92/m;g.font=font.replace('{}',s|0)}g.textAlign='center';g.textBaseline='middle';g.fillText(text,a/2,b/2+s*.05)})}))
// ---------- two stages: world = the real place, studio = the dark set for cutaways ----------
export const world=group(),studio=group()
export const backdrop=mesh(new T.PlaneGeometry(3,3),new T.MeshBasicMaterial({map:canvasTex(512,512,(g,w,h)=>{const r=g.createRadialGradient(w/2,h/2,10,w/2,h/2,w*.5);r.addColorStop(0,'#3d5166');r.addColorStop(.35,'#1f2c3a');r.addColorStop(1,'#0b1016');g.fillStyle=r;g.fillRect(0,0,w,h)}),toneMapped:false}),[0,0,-.55],studio,false)
const hemi=new T.HemisphereLight(0xe6efff,0x8a8074,.95);S.add(hemi)
const mkL=(c,i,p,sz,near,far)=>{const l=new T.DirectionalLight(c,i);l.position.set(...p);l.castShadow=true;l.shadow.mapSize.set(2048,2048);const k=l.shadow.camera;k.left=k.bottom=-sz;k.right=k.top=sz;k.near=near;k.far=far;l.shadow.bias=-.0004;l.shadow.normalBias=.0006;l.shadow.radius=4;S.add(l,l.target);return l}
export const sun=mkL(0xffe9c8,3.0,[-1.6,2.3,2.4],1.7,.1,8),key=mkL(0xffffff,2.0,[-.25,.45,.7],.32,.05,2)
const rim=new T.DirectionalLight(0x9fc8ff,.8);rim.position.set(.6,.3,.4);S.add(rim)
const face=new T.DirectionalLight(0xfff4e6,.55);face.position.set(.4,.6,2);S.add(face)
R.localClippingEnabled=true;let sunSz=0
// sun shadow box: centre c, half size sz in metres. Small box = crisp shadow, so call it in every world shot
export function sunAt(c,sz,dir=[-1.6,2.3,2.4]){sun.target.position.copy(c);sun.position.copy(c).add(V(...dir));if(sz!==sunSz){sunSz=sz;const k=sun.shadow.camera;k.left=k.bottom=-sz;k.right=k.top=sz;k.updateProjectionMatrix();sun.shadow.normalBias=.0024*sz;sun.shadow.bias=-.0003*sz-.0001}}
// same for the studio key light: half size in metres (default .32 suits hand-size objects)
export function keyAt(c,sz=.32){key.target.position.copy(c);key.position.copy(c).add(V(-.25,.45,.7).multiplyScalar(max(1,sz/.32)));const k=key.shadow.camera;k.left=k.bottom=-sz;k.right=k.top=sz;k.far=2*max(1,sz/.32);k.updateProjectionMatrix();backdrop.scale.setScalar(max(1,sz/.32));backdrop.position.set(c.x,c.y,c.z-.55*max(1,sz/.32))}
const LOOKS={cut:{bg:0x0b1016,hemi:.45,rim:1.1,env:.55},day:{bg:0xbfd3e2,hemi:.95,rim:.25,env:.75,sun:3,sunC:0xffe9c8,face:.55},room:{bg:0xcfc6b8,hemi:.80,rim:.20,env:.60,sun:2.1,sunC:0xfff0d8,face:.75}}
let placeLook='day';export const setPlace=n=>{placeLook=n}
export function look(cut){const L=LOOKS[cut?'cut':placeLook];studio.visible=!!cut;world.visible=!cut;S.background=new T.Color(L.bg);hemi.intensity=L.hemi;rim.intensity=L.rim;S.environmentIntensity=L.env;sun.visible=face.visible=!cut;key.visible=!!cut;if(!cut){sun.intensity=L.sun;sun.color.set(L.sunC);face.intensity=L.face}}
// ---------- cameras: a view is [camera position, look-at point] ----------
export const Fc=24,Dc=w=>w/2/(tan(Fc*pi/360)*9/16)
// close view of point c, w metres wide. The subject sits in the upper third so the centre captions stay clear
export const hv=(c,w,yaw=.12,el=.05,k=.30)=>{const d=Dc(w),l=c.clone().add(V(0,-w*k,0));return [l.clone().add(V(-d*yaw,d*el,d)),l]}
export const mixV=(a,b,k)=>[a[0].clone().lerp(b[0],k),a[1].clone().lerp(b[1],k)]
export const outE=u=>1-(1-cl(u))**3,snap=(t,a,d=.28)=>outE((t-a)/d)
export const shake=(t,c,a=1)=>t>c?V(sin((t-c)*83),cos((t-c)*71),0).multiplyScalar(a*exp(-(t-c)*11)):V(0,0,0)
export const addV=(v,q)=>[v[0].clone().add(q),v[1].clone().add(q)]
// the house camera move: whip from A to B in d seconds, then keep drifting to D until the shot ends (never a still frame)
export const move=(q,A,B,D,d=.32)=>mixV(mixV(A,B,snap(q.s,0,d)),D||B,e(q.s,d*.9,q.len))
export const camAt=(p,l,f,roll=0)=>{const g=window.DBG;if(g){p=V(...g.p);l=V(...g.l);f=g.fov;roll=0}C.position.copy(p);C.up.set(sin(roll),cos(roll),0);C.fov=f;C.updateProjectionMatrix();C.lookAt(l);C.updateMatrixWorld(true)}
export const h01=(i,k)=>{const v=sin(i*127.1+k*311.7)*43758.5453;return v-floor(v)}   // repeatable "random" number per particle
