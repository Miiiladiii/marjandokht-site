// Static site on the custom domain: www -> apex 301, everything else from assets.
export default{async fetch(req,env){
 const u=new URL(req.url);
 if(u.hostname.startsWith('www.')){u.hostname=u.hostname.slice(4);return Response.redirect(u.toString(),301)}
 // one address for search engines: old workers.dev pages -> domain (panel and API stay reachable)
 if(u.hostname.endsWith('.workers.dev')&&(req.method==='GET'||req.method==='HEAD')&&!/^\/(admin|send|api|img|images|_arvan|sw\.js)/.test(u.pathname))return Response.redirect('https://marjandokht.ir'+u.pathname+u.search,301);
 if(u.pathname==='/b101f3cae3a1ef1f7ae81744122cce39.txt')return new Response('b101f3cae3a1ef1f7ae81744122cce39',{headers:{'content-type':'text/plain'}}); // IndexNow (public key)
 if(u.pathname==='/google97e51954dcc796eb.html')return new Response('google-site-verification: google97e51954dcc796eb.html',{headers:{'content-type':'text/html'}}); // Search Console, keep
 if(u.pathname.startsWith('/api/')||u.pathname.startsWith('/img/'))return env.API.fetch(req); // same-origin API (no workers.dev for customers)
 return env.ASSETS.fetch(req)}};
