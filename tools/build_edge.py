#!/usr/bin/env python3
"""Arvan edge function for marjandokht: whole static site embedded, /api and /img relayed to the Worker.
Usage: python3 tools/build_edge.py OUT.js  (after build.py; then paste into the Arvan function editor and publish)"""
import sys,json,base64,pathlib,glob
T={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.xml':'application/xml; charset=utf-8','.txt':'text/plain; charset=utf-8','.json':'application/json; charset=utf-8','.webp':'image/webp'}
A={}
for f in ['index.html','admin.html','send.html','sw.js','style.css','robots.txt','sitemap.xml','site.json','products.json',*glob.glob('p/*.html'),*glob.glob('c/*.html'),*glob.glob('images/*.webp'),*glob.glob('images/t/*.webp')]:
 b=pathlib.Path(f).read_bytes();s=pathlib.Path(f).suffix
 k='/' if f=='index.html' else '/'+(f[:-5] if s=='.html' else f)
 A[k]=[T[s],base64.b64encode(b).decode() if s=='.webp' else b.decode()]
js='''const API='https://marjandokht.atremandegar.workers.dev', SITE='https://marjandokht.ir'
const A=__A__
addEventListener('fetch',e=>{e.respondWith(handle(e.request).catch(x=>new Response('edge error: '+x,{status:502})))})
async function handle(req){
 const u=new URL(req.url),get=req.method==='GET'||req.method==='HEAD',main=/^(www\\.)?marjandokht\\.ir$/.test(u.hostname)
 if(u.hostname==='www.marjandokht.ir')return new Response(null,{status:301,headers:{location:SITE+u.pathname+u.search}})
 if(u.pathname==='/google97e51954dcc796eb.html')return new Response('google-site-verification: google97e51954dcc796eb.html',{headers:{'content-type':'text/html'}})
 if(main&&get&&/^\\/[cp]\\/[\\w-]+(\\/|\\.html)$/.test(u.pathname))return new Response(null,{status:301,headers:{location:SITE+u.pathname.replace(/(\\/|\\.html)$/,'')+u.search}})
 let p=u.pathname.replace(/\\/index\\.html$/,'/');if(p.endsWith('.html'))p=p.slice(0,-5)
 const a=get&&Object.prototype.hasOwnProperty.call(A,p)&&A[p]
 if(a){
  let body=a[1];const img=a[0].startsWith('image/')
  if(img){const s=atob(a[1]);body=new Uint8Array(s.length);for(let i=0;i<s.length;i++)body[i]=s.charCodeAt(i)}
  const h={'content-type':a[0],'cache-control':img?'public, max-age=2592000':'no-cache'};if(!main||p==='/admin')h['x-robots-tag']='noindex'
  return new Response(body,{headers:h})}
 const api=/^\\/(api|img|images)\\//.test(u.pathname)
 if(!api&&(main||!get))return new Response('not found',{status:404})
 const h=new Headers();for(const k of ['content-type','x-key','accept','user-agent']){const v=req.headers.get(k);if(v)h.set(k,v)}
 const init={method:req.method,headers:h,redirect:'manual'};if(!get)init.body=await req.arrayBuffer()
 // the relay sometimes hangs: start another try every 2.5 s, first answer wins (repeating is safe except for customer messages)
 const one=async b=>{const r=await fetch(b+u.pathname+u.search,init);const t=await r.arrayBuffer(),o={'cache-control':'no-store'},ct=r.headers.get('content-type');if(r.status>=500)throw r.status;if(ct)o['content-type']=ct;if(/^\\/(img|images)\\//.test(u.pathname)&&r.status===200)o['cache-control']='public, max-age=2592000';return new Response(t,{status:r.status,headers:o})}
 const hosts=!api?[SITE]:main?[API]:[API,SITE],n=u.pathname==='/api/submit'?1:6
 const wait=ms=>new Promise(r=>setTimeout(r,ms)),run=[];let last='relay timeout'
 for(let k=0;k<n;k++){run.push(one(hosts[k%hosts.length]).catch(e=>{last=e;return null}))   // fetch only from here, never inside a timer callback (Arvan refuses it)
  const got=await Promise.race([...run.map(p=>p.then(r=>r||new Promise(()=>{}))),wait(n===1?20000:2500)]);if(got)return got}
 throw last}
'''.replace('__A__',json.dumps(A),1)
pathlib.Path(sys.argv[1]).write_text(js);print(len(A),'files',len(js)//1024,'KB')
