// Runs inside Chrome: loads the episode, asks render.py for the next picture, sends it back as a JPEG
const post=(p,b)=>fetch(p,{method:'POST',body:b}),K=new URLSearchParams(location.search).get('k')||0,err=m=>post('/log','ERR '+m)
addEventListener('error',e=>err(e.message+' '+(e.filename||'').replace(location.origin,'')+':'+e.lineno));addEventListener('unhandledrejection',e=>err(e.reason?.stack||e.reason))
await document.fonts.load('20px "Inter Black"').catch(()=>0)
try{await import('/film.js');if(!window.ready)throw Error('film.js never called film({shots})')}catch(e){await err((e.stack||e)+'');await post('/dead','');throw e}
const blob=(c,png)=>new Promise(r=>c.toBlob(r,png?'image/png':'image/jpeg',.954))
for(;;){const it=await fetch('/next?k='+K).then(r=>r.json());if(it.stop)break
 try{window.DBG=it.dbg||null;let c,meta;if(it.cover)[c,meta]=window.cover(it.cover,it);else c=window.frame(it.t,it)
  await post('/save/'+it.id+(meta?'?meta='+encodeURIComponent(JSON.stringify(meta)):''),await blob(c,it.id.endsWith('.png')))}
 catch(e){await err((e.stack||e)+' at '+(it.cover||it.t+' s'));await post('/fail/'+it.id,'')}}
