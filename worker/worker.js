// Free Cloudflare Worker + KV: submissions from Marjan, live product list, product images.
const CORS={'access-control-allow-origin':'*','access-control-allow-headers':'content-type,x-key','access-control-allow-methods':'GET,POST,PUT,DELETE,OPTIONS'};
const J=(o,s=200,h={})=>new Response(JSON.stringify(o),{status:s,headers:{...CORS,'content-type':'application/json',...h}});
async function notify(env,text){ // Bale bot message to Marjan (silent no-op until BALE_TOKEN / BALE_CHAT are set)
 if(!env.BALE_TOKEN||!env.BALE_CHAT)return;
 try{await fetch('https://tapi.bale.ai/bot'+env.BALE_TOKEN+'/sendMessage',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({chat_id:env.BALE_CHAT,text})})}catch{}}

// Instagram -> site: posts with #سایت in the caption (Behold JSON feed; feed URL saved from the panel as KV 'igfeed')
const UA={'user-agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124 Safari/537.36'};
async function igSync(env){
 const feed=await env.KV.get('igfeed');if(!feed)return{ok:false,why:'no feed'};
 const r=await fetch(feed,{headers:UA});if(!r.ok)return{ok:false,why:'feed '+r.status};
 const j=await r.json();const posts=Array.isArray(j)?j:(j.posts||[]);if(!posts.length)return{ok:true,added:0};
 const seen=new Set(JSON.parse(await env.KV.get('igseen')||'[]'));
 const P=JSON.parse(await env.KV.get('products')||'[]');const site=JSON.parse(await env.KV.get('site')||'{}');
 const cats=site.categories||['دیوارکوب','پتینه هنری','گوشواره','نقاشی'];let added=0;
 for(const p of posts.slice().reverse()){
  const cap=String(p.caption||'');if(!cap.includes('#سایت')||seen.has(p.id))continue;
  const media=(p.children&&p.children.length?p.children:[p]).filter(m=>m.mediaType!=='VIDEO'||m.thumbnailUrl).slice(0,5);
  const imgs=[];
  for(const [k,m] of media.entries()){
   const src=(m.sizes&&m.sizes.large&&m.sizes.large.mediaUrl)||(m.mediaType==='VIDEO'?m.thumbnailUrl:m.mediaUrl);if(!src)continue;
   try{const ir=await fetch(src,{headers:UA});if(!ir.ok)continue;const b=await ir.arrayBuffer();if(b.byteLength<3000||b.byteLength>5_000_000)continue;
    const n='igf-'+String(p.id).replace(/\W/g,'')+'-'+k+'.jpg';await env.KV.put('img:'+n,b,{metadata:{type:ir.headers.get('content-type')||'image/jpeg'}});imgs.push('/img/'+n)}catch{}}
  if(!imgs.length)continue;
  const clean=cap.replace(/#\S+/g,'').trim();const lines=clean.split('\n').map(s=>s.trim()).filter(Boolean);
  const cat=cats.find(c=>cap.includes(c))||cats[0];
  P.unshift({id:'igf'+p.id,title:(lines[0]||'کار تازه').slice(0,80),category:cat,price:'',desc:lines.slice(1).join('\n').slice(0,1500),images:imgs,sold:false,ig:p.permalink||''});
  seen.add(p.id);added++}
 if(added){await env.KV.put('products',JSON.stringify(P));await env.KV.put('igseen',JSON.stringify([...seen]))}
 await env.KV.put('iglast',JSON.stringify({ts:Date.now(),added}));return{ok:true,added}}
export default{async scheduled(ev,env,ctx){ctx.waitUntil(igSync(env))},
async fetch(req,env,ctx){
 const u=new URL(req.url);
 if(req.method==='OPTIONS')return new Response(null,{headers:CORS});
 // ---- public ----
 if(u.pathname==='/api/submit'&&req.method==='POST'){
  const t=await req.text(); if(t.length>12_000_000)return J({error:'big'},413);
  let d;try{d=JSON.parse(t)}catch{return J({error:'bad'},400)}
  if(d.hp)return J({ok:true}); // spam trap
  const rec={ts:Date.now(),type:['feedback','message'].includes(d.type)?d.type:'product',name:String(d.name||'').slice(0,100),contact:String(d.contact||'').slice(0,60),product:String(d.product||'').slice(0,200),title:String(d.title||'').slice(0,200),category:String(d.category||'').slice(0,50),price:String(d.price||'').slice(0,30),desc:String(d.desc||'').slice(0,3000),images:(Array.isArray(d.images)?d.images:[]).slice(0,10).filter(x=>typeof x==='string'&&x.startsWith('data:image/'))};
  await env.KV.put('sub:'+String(rec.ts).padStart(15,'0'),JSON.stringify(rec));
  const label={message:'پیام جدید از مشتری',feedback:'نظر جدید دربارهٔ سایت',product:'کار جدید ارسال شد'}[rec.type];
  ctx.waitUntil(notify(env,'🔔 '+label+(rec.name?'\n'+rec.name:'')+(rec.contact?' '+rec.contact:'')+(rec.desc?'\n'+rec.desc.slice(0,200):'')+'\n\nپنل: https://marjandokht.atremandegar.workers.dev/admin'));
  return J({ok:true});}
 if(u.pathname==='/api/products'&&req.method==='GET'){
  const v=await env.KV.get('products');return v?new Response(v,{headers:{...CORS,'content-type':'application/json','cache-control':'public,max-age=30'}}):J({error:'none'},404);}
 if(u.pathname==='/api/site'&&req.method==='GET'){
  const v=await env.KV.get('site')||'{}';return new Response(v,{headers:{...CORS,'content-type':'application/json','cache-control':'public,max-age=30'}});}
 if(u.pathname.startsWith('/img/')&&req.method==='GET'){
  const {value,metadata}=await env.KV.getWithMetadata('img:'+u.pathname.slice(5),'arrayBuffer');
  return value?new Response(value,{headers:{...CORS,'content-type':(metadata&&metadata.type)||'image/jpeg','cache-control':'public,max-age=86400'}}):J({error:'nf'},404);}
 // ---- admin ----
 if(req.headers.get('x-key')!==env.ADMIN_KEY)return J({error:'no'},401);
 if(u.pathname==='/api/check')return J({ok:true});
 if(u.pathname==='/api/products'&&req.method==='PUT'){const t=await req.text();JSON.parse(t);await env.KV.put('products',t);return J({ok:true});}
 if(u.pathname==='/api/site'&&req.method==='PUT'){const t=await req.text();JSON.parse(t);await env.KV.put('site',t);return J({ok:true});}
 if(u.pathname==='/api/igfeed'&&req.method==='PUT'){const f=(await req.text()).trim();if(f&&!/^https:\/\/feeds\.behold\.so\/\w+$/.test(f))return J({error:'url'},400);if(f)await env.KV.put('igfeed',f);else await env.KV.delete('igfeed');return J({ok:true});}
 if(u.pathname==='/api/igfeed'&&req.method==='GET')return J({feed:await env.KV.get('igfeed')||'',last:JSON.parse(await env.KV.get('iglast')||'null')});
 if(u.pathname==='/api/igsync'&&req.method==='POST')return J(await igSync(env));
 if(u.pathname==='/api/img'&&req.method==='POST'){
  const n=(u.searchParams.get('name')||'').replace(/[^\w.-]/g,'');if(!n)return J({error:'name'},400);
  const b=await req.arrayBuffer();if(b.byteLength>5_000_000)return J({error:'big'},413);
  await env.KV.put('img:'+n,b,{metadata:{type:req.headers.get('content-type')||'image/jpeg'}});return J({ok:true,url:'/img/'+n});}
 if(u.pathname==='/api/list'){const l=await env.KV.list({prefix:'sub:'});const out=[];for(const k of l.keys){const v=await env.KV.get(k.name);if(v)out.push({key:k.name,...JSON.parse(v)})}return J(out);}
 if(u.pathname==='/api/del'&&req.method==='DELETE'){await env.KV.delete(u.searchParams.get('key'));return J({ok:true});}
 return J({error:'nf'},404);}};
