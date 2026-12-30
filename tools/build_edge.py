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
const A=%s
addEventListener('fetch',e=>{e.respondWith(handle(e.request).catch(x=>new Response('edge error: '+x,{status:502})))})
async function handle(req){
 const u=new URL(req.url),get=req.method==='GET'||req.method==='HEAD',main=/^(www\\.)?marjandokht\\.ir$/.test(u.hostname)
 if(u.hostname==='www.marjandokht.ir')return new Response(null,{status:301,headers:{location:SITE+u.pathname+u.search}})
 if(u.pathname==='/google97e51954dcc796eb.html')return new Response('google-site-verification: google97e51954dcc796eb.html',{headers:{'content-type':'text/html'}})
 let p=u.pathname.replace(/\\/index\\.html$/,'/');if(p.endsWith('.html'))p=p.slice(0,-5)
 const a=get&&Object.prototype.hasOwnProperty.call(A,p)&&A[p]
 if(a){
  let body=a[1];const img=a[0].startsWith('image/')
  if(img){const s=atob(a[1]);body=new Uint8Array(s.length);for(let i=0;i<s.length;i++)body[i]=s.charCodeAt(i)}
  const h={'content-type':a[0],'cache-control':img?'public, max-age=2592000':'no-cache'};if(!main||p==='/admin')h['x-robots-tag']='noindex'
  return new Response(body,{headers:h})}
 const api=/^\\/(api|img)\\//.test(u.pathname)
 if(!api&&(main||!get))return new Response('not found',{status:404})
 const h=new Headers();for(const k of ['content-type','x-key','accept','user-agent']){const v=req.headers.get(k);if(v)h.set(k,v)}
 const init={method:req.method,headers:h,redirect:'manual'};if(!get)init.body=await req.arrayBuffer()
 return fetch((api?API:SITE)+u.pathname+u.search,init)}
'''%json.dumps(A)
pathlib.Path(sys.argv[1]).write_text(js);print(len(A),'files',len(js)//1024,'KB')
