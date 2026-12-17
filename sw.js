// Fast + offline: everything cache-first, refreshed in the background (stale-while-revalidate).
const V='v5',CORE=['./','index.html','sw.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).catch(()=>{}).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin||u.pathname.startsWith('/admin')||u.pathname.startsWith('/api'))return;
 if(r.mode==='navigate'){ // pages: network first, 4s cap, then cache
  e.respondWith(new Promise(res=>{let done=0;const fb=()=>caches.match(r).then(m=>m||caches.match('index.html'));
   const t=setTimeout(()=>fb().then(m=>{if(m&&!done){done=1;res(m)}}),4000);
   fetch(r).then(x=>{if(x.ok){const c=x.clone();caches.open(V).then(y=>y.put(r,c))}if(!done){done=1;clearTimeout(t);res(x)}}).catch(()=>fb().then(m=>{if(!done){done=1;clearTimeout(t);m?res(m):res(Response.error())}}))}));return}
 // assets: cache first, refresh in background
 e.respondWith(caches.match(r).then(m=>{const net=fetch(r).then(x=>{if(x.ok){const c=x.clone();caches.open(V).then(y=>y.put(r,c))}return x}).catch(()=>m);return m||net}))});
