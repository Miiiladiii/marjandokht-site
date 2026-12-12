#!/usr/bin/env python3
"""Build SEO parts (JSON-LD, og:image, noscript list, sitemap, robots) from site.json + products.json."""
import json,re,html
S=json.load(open('site.json'));P=json.load(open('products.json'));U=S['url'].rstrip('/')
def ab(i): i=i.split('?')[0]; return i if i.startswith('http') else U+'/'+i
ld={"@context":"https://schema.org","@type":"Store","name":S['name'],"url":U+"/","description":S['tagline']+" — "+S['about'][:160],"sameAs":["https://instagram.com/"+S['instagram']],"inLanguage":"fa",
 "hasOfferCatalog":{"@type":"OfferCatalog","name":"کارهای دست‌ساز","itemListElement":[
  {"@type":"Offer","itemOffered":{"@type":"Product","name":p['title'],"description":p['desc'].replace('\n',' '),"image":ab(p['images'][0]) if p['images'] else None,"category":p['category']},**({"price":p['price'],"priceCurrency":"IRR"} if False else {})} for p in P]}}
seo=f'''<!--SEO-START-->
<meta name="description" content="{html.escape(S['tagline'])} — دیوارکوب، پتینهٔ هنری و گوشوارهٔ دست‌ساز. سفارش اختصاصی.">
<link rel="canonical" href="{U}/"><meta property="og:type" content="website"><meta property="og:locale" content="fa_IR">
<meta property="og:image" content="{ab(P[0]['images'][0]) if P and P[0]['images'] else ''}">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace("<","\\u003c")}</script>
<!--SEO-END-->'''
ns='<!--NS-START--><h1>'+html.escape(S['name'])+'</h1><p>'+html.escape(S['about'])+'</p><ul>'+''.join(f"<li>{html.escape(p['title'])} — {html.escape(p['category'])}</li>" for p in P)+'</ul><!--NS-END-->'
h=open('index.html').read()
h=re.sub(r'<!--SEO-START-->.*?<!--SEO-END-->',lambda m:seo,h,flags=re.S)
h=re.sub(r'<!--NS-START-->.*?<!--NS-END-->',lambda m:ns,h,flags=re.S)
css=open('style.css').read()
css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
css=re.sub(r'\s+',' ',css).replace('; ',';').replace(': ',':').replace(', ',',').replace(' {','{').replace('{ ','{').replace(' }','}')
h=re.sub(r'<!--CSS-START-->.*?<!--CSS-END-->',lambda m:'<!--CSS-START--><style>'+css+'</style><!--CSS-END-->',h,flags=re.S)
data=json.dumps({'s':S,'p':P},ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
h=re.sub(r'<!--DATA-START-->.*?<!--DATA-END-->',lambda m:'<!--DATA-START--><script>window.__D='+data+'</script><!--DATA-END-->',h,flags=re.S)
open('index.html','w').write(h)
open('robots.txt','w').write(f"User-agent: *\nAllow: /\nDisallow: /admin\nSitemap: {U}/sitemap.xml\n")
open('sitemap.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{U}/</loc></url></urlset>')
print("built",len(P),"products")
