// The red arrow: drawn on top of the picture, bounces in, then keeps poking at the key part
import {T,R,S,C,V,cl,ease,mix,sin,cos,abs} from 'kit'
const AS=new T.Scene(),AC=new T.OrthographicCamera(0,1080,1920,0,-500,500)
AS.add(new T.HemisphereLight(0xffffff,0xff9a9a,1.5));{const l=new T.DirectionalLight(0xffffff,2.6);l.position.set(-.5,.9,1.2);AS.add(l)}
const arrowG=new T.Group();AS.add(arrowG);const arrowIn=new T.Group();arrowG.add(arrowIn)
{const pts=[[0,0],[118,128],[58,128],[50,400],[-50,400],[-58,128],[-118,128]],mkA=(gr)=>{const s=new T.Shape();const P2=pts.map(p=>new T.Vector2(...p));const n=P2.length;for(let i=0;i<n;i++){const a=P2[(i+n-1)%n],b=P2[i],c=P2[(i+1)%n],r=i==0?10:16,u=a.clone().sub(b).normalize().multiplyScalar(r).add(b),v=c.clone().sub(b).normalize().multiplyScalar(r).add(b);i?s.lineTo(u.x,u.y):s.moveTo(u.x,u.y);s.quadraticCurveTo(b.x,b.y,v.x,v.y)}s.closePath();return s}
 const g=new T.ExtrudeGeometry(mkA(),{depth:30,bevelEnabled:true,bevelThickness:16,bevelSize:12,bevelSegments:8,curveSegments:10});g.translate(0,12,0);arrowIn.add(new T.Mesh(g,new T.MeshPhysicalMaterial({color:0xf0101c,emissive:0x8a0008,emissiveIntensity:.35,roughness:.28,clearcoat:1,clearcoatRoughness:.15})))
 const o=new T.ExtrudeGeometry(mkA(),{depth:2,bevelEnabled:true,bevelThickness:1,bevelSize:26,bevelSegments:4,curveSegments:10});o.translate(0,12,-60);arrowIn.add(new T.Mesh(o,new T.MeshBasicMaterial({color:0xffffff,toneMapped:false})))
 const d=o.clone();d.translate(14,-18,-40);arrowIn.add(new T.Mesh(d,new T.MeshBasicMaterial({color:0x000000,transparent:true,opacity:.30,depthWrite:false})))}
// w = world point, t0 = pop time, ang = direction the arrow comes from (radians, 0 = from above), gap in px
let AR=null
export function arrowAt(w,t,t0,ang,sc=1,gap=26){const u=t-t0;if(u<0){AR=null;return}const p=w.clone().project(C),x=(p.x*.5+.5)*1080,y=(p.y*.5+.5)*1920
 const s=u<.10?1.22*ease(u/.10):u<.19?mix(1.22,.92,ease((u-.10)/.09)):u<.28?mix(.92,1.03,ease((u-.19)/.09)):mix(1.03,1,cl((u-.28)/.08));const poke=u>.3?16*abs(sin((u-.3)*7.5)):0
 AR={x:x+sin(ang)*(gap+poke),y:y+cos(ang)*(gap+poke),r:-ang,s:s*sc}}
export function drawArrow(){if(!AR)return;arrowG.position.set(AR.x,AR.y,0);arrowG.rotation.z=AR.r;arrowG.scale.setScalar(AR.s);arrowIn.rotation.y=.25;const ac=R.autoClear;R.autoClear=false;R.clearDepth();R.render(AS,AC);R.autoClear=ac}

export function arrowPicture(ang=0,sc=1){AR={x:540,y:960,r:-ang,s:sc};R.setRenderTarget(null);R.setClearColor(0,0);R.clear();drawArrow();return R.domElement}   // transparent still for covers
