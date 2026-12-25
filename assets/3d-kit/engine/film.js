// Timeline runner: reads timeline.json (written by fast3d.py), plays the shots, adds motion blur on cuts, draws the red arrow, takes the cover shots
import {T,V,R,S,C,W,H,Fc,camAt,cl,look,min,sin,cos,pi} from 'kit'
import {arrowAt,drawArrow,arrowPicture} from 'arrow'
import {man} from 'character'
export const TL=await fetch('/timeline.json').then(r=>r.json()),CLICKS=TL.clicks
const norm=s=>s.toLowerCase().replace(/[’‘]/g,"'").replace(/[^\p{L}\p{M}\p{N}' ]+/gu,' ').split(/\s+/).filter(Boolean),WL=TL.words.flatMap(w=>norm(w.w).map(k=>({k,a:w.a,b:w.b})))
// at('tiny hole') = the second it is said. at('hole',2) = second time it is said. at('shut',1,true) = when the word ends
export function at(q,n=1,end=false){if(typeof q=='number')return q;const k=norm(q);for(let i=0;i+k.length<=WL.length;i++)if(k.every((x,j)=>WL[i+j].k===x)&&--n<=0)return end?WL[i+k.length-1].b:WL[i].a;throw Error(`the script never says "${q}"`)}
const acc=document.createElement('canvas');acc.width=W;acc.height=H;const ax=acc.getContext('2d')
export function film({shots,blur={},cover,close}){const SH=TL.shots,fn=n=>shots[n]||shots[n.replace(/\.\d+$/,'')]
 const miss=SH.filter(([,n])=>!fn(n)).map(a=>a[1]);if(miss.length)throw Error('film.js has no shot named: '+miss.join(', '))
 const no=t=>{let i=SH.length-1;while(i>0&&t<SH[i][0]-1e-6)i--;return i},info=t=>{const i=no(t),[a,name]=SH[i],b=i+1<SH.length?SH[i+1][0]:TL.end;return {name,t,s:t-a,len:b-a,u:cl((t-a)/(b-a)),a,b}}
 const px=w=>{const p=w.clone().project(C);return [(p.x*.5+.5)*1080,(.5-p.y*.5)*1920]}
 // the arrow stays inside the picture and out of the hook box: tries the wanted side, the other side, flat, then from below. Decided once per shot
 const AN={};function arrowFit(n){if(AN[n])return AN[n];const ta=TL.arrows[n],i=SH.findIndex(a=>a[1]===n),b=i+1<SH.length?SH[i+1][0]:TL.end,r=fn(n)(info(min(ta+.35,b-.04)));camAt(r.cam[0],r.cam[1],r.fov||Fc,r.roll||0);const [x,y]=px(r.tip),w=r.ang??.5,top=ta<(TL.hook_end||0)?500:0
  for(const z of [r.size??1.05,.85,.7])for(const a of top?[1.45*Math.sign(w||1),-1.45*Math.sign(w||1),w,-w]:[w,w*.55,-w,-w*.55,1.45*Math.sign(w||1),-1.45*Math.sign(w||1),pi-w,w-pi]){const L=430*z+(r.gap??26),m=100*z,X=x+sin(a)*L,Y=y-cos(a)*L;if(X>m&&X<1080-m&&Y>m+top&&Y<1920-m)return AN[n]=[a,z]}return AN[n]=[w,.7]}
 let job=null;function update(t){const q=info(t),ta=TL.arrows[q.name],[an,sz]=ta!=null&&t>=ta?arrowFit(q.name):[0,1];job=null;const r=fn(q.name)(q);camAt(r.cam[0],r.cam[1],r.fov||Fc,r.roll||0);if(r.tip&&ta!=null&&t>=ta)job=[r.tip,t,ta,an,sz,r.gap??26]}
 // motion blur only where it shows: the first frames of a shot, right after a click, and shots listed in `blur`
 const blurN=t=>{const q=info(t);if(blur[q.name])return blur[q.name];if(q.a>0&&q.s<.12)return 4;if(CLICKS.some(c=>t>c+.02&&t<c+.16))return 4;return 1}
 window.frame=(t,{fast}={})=>{const n=fast?1:blurN(t),i0=no(t);let src=R.domElement
  if(n<=1){update(t);R.render(S,C)}else{for(let i=0;i<n;i++){let ti=t+((i+.5)/n-.5)/60;if(no(ti)!==i0||ti<0)ti=t;update(ti);R.render(S,C);ax.globalAlpha=1/(i+1);ax.drawImage(R.domElement,0,0)}if(job||TL.arrows[SH[i0][1]]!=null)update(t);src=acc}
  if(job){arrowAt(...job);if(src===acc){R.setRenderTarget(null);R.setClearColor(0,0);R.clear();drawArrow();ax.globalAlpha=1;ax.drawImage(R.domElement,0,0)}else drawArrow()}
  return src}
 // cover pictures. hero = him with the object, framed so his face lands where the cover layout wants it; close = the key part alone
 window.cover=(kind,o={})=>{if(kind=='arrow')return [arrowPicture(o.ang||0,o.size||1),{}]
  const c=kind=='close'?close():cover(),hid=[];S.background=c.bg?new T.Color(c.bg):S.background
  if(c.only){const keep=new Set();for(const g of [].concat(c.only)){g.traverse(x=>keep.add(x));for(let q=g;q;q=q.parent)keep.add(q)}S.traverse(x=>{if((x.isMesh||x.isInstancedMesh)&&!keep.has(x)&&x.visible){hid.push(x);x.visible=false}})}
  C.clearViewOffset();camAt(c.cam[0],c.cam[1],c.fov||34,c.roll||0);let meta={}
  if(kind=='hero'){const f=Object.assign({x:372,y:800,h:330},o.face||{},c.face||{}),hb=man.wp(man.bones.Head),a=px(hb.clone().add(V(0,.215,0))),b=px(hb.clone().add(V(0,-.035,0))),z=f.h/Math.hypot(a[0]-b[0],a[1]-b[1]),mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,k=W/1080
   C.setViewOffset(W,H,(mx-f.x/z)*k,(my-f.y/z)*k,W/z,H/z);C.updateMatrixWorld(true);const m=px(hb.clone().add(V(0,.09,0)));meta={head:[m[0],m[1],f.h],zoom:z}}
  R.render(S,C);meta.tip=px(c.tip);C.clearViewOffset();hid.forEach(x=>x.visible=true);return [R.domElement,meta]}
 window.info=info;window.ready=true}
