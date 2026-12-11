// Free Cloudflare Worker + KV: receives products/feedback from Marjan, stores them.
const CORS={'access-control-allow-origin':'*','access-control-allow-headers':'content-type,x-key','access-control-allow-methods':'GET,POST,DELETE,OPTIONS'};
const J=(o,s=200)=>new Response(JSON.stringify(o),{status:s,headers:{...CORS,'content-type':'application/json'}});
export default{async fetch(req,env){
 const u=new URL(req.url);
 if(req.method==='OPTIONS')return new Response(null,{headers:CORS});
 if(u.pathname==='/api/submit'&&req.method==='POST'){
  const t=await req.text(); if(t.length>12_000_000)return J({error:'big'},413);
  let d;try{d=JSON.parse(t)}catch{return J({error:'bad'},400)}
  const rec={ts:Date.now(),type:d.type==='feedback'?'feedback':'product',name:String(d.name||'').slice(0,100),title:String(d.title||'').slice(0,200),category:String(d.category||'').slice(0,50),price:String(d.price||'').slice(0,30),desc:String(d.desc||'').slice(0,3000),images:(Array.isArray(d.images)?d.images:[]).slice(0,10).filter(x=>typeof x==='string'&&x.startsWith('data:image/'))};
  await env.KV.put('sub:'+String(rec.ts).padStart(15,'0'),JSON.stringify(rec));
  return J({ok:true});}
 if(req.headers.get('x-key')!==env.ADMIN_KEY)return J({error:'no'},401);
 if(u.pathname==='/api/list'){const l=await env.KV.list({prefix:'sub:'});const out=[];for(const k of l.keys){const v=await env.KV.get(k.name);if(v)out.push({key:k.name,...JSON.parse(v)})}return J(out);}
 if(u.pathname==='/api/del'&&req.method==='DELETE'){await env.KV.delete(u.searchParams.get('key'));return J({ok:true});}
 return J({error:'nf'},404);}};
