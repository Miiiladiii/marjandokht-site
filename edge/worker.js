// Static site on the custom domain: www -> apex 301, everything else from assets.
export default{async fetch(req,env){
 const u=new URL(req.url);
 if(u.hostname.startsWith('www.')){u.hostname=u.hostname.slice(4);return Response.redirect(u.toString(),301)}
 if(u.pathname.startsWith('/api/')||u.pathname.startsWith('/img/'))return env.API.fetch(req); // same-origin API (no workers.dev for customers)
 return env.ASSETS.fetch(req)}};
