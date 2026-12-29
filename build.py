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
# one crawlable page per work: /p/<id>
import os,shutil,urllib.parse
shutil.rmtree('p',ignore_errors=True);os.makedirs('p')
E=lambda t:html.escape(t,quote=True)
W=[p for p in P if re.fullmatch(r'[\w-]+',p['id'],re.A)]
def pic(i,t=''):
 i=i.split('?')[0];w=re.sub(r'\.jpg$','.webp',i)
 if i.startswith('images/') and os.path.exists(w): i=w
 if t and os.path.exists(i.replace('images/','images/t/')): i=i.replace('images/','images/t/')
 return i if i.startswith('http') else '/'+i.lstrip('/')
for p in W:
 t,c,u=p['title'],p['category'],f"{U}/p/{p['id']}"
 d=f"{t}؛ {c} دست‌ساز، کار {S['name']}. "+p['desc'].replace('\n','، ')
 im=ab(p['images'][0]) if p['images'] else ''
 j={"@context":"https://schema.org","@type":"VisualArtwork","name":t,"url":u,"image":im,"description":d,"artform":c,"inLanguage":"fa","creator":{"@type":"Person","name":S['name'],"url":U+"/"}}
 wa='https://wa.me/'+S['whatsapp']+'?text='+urllib.parse.quote(f'سلام، دربارهٔ «{t}» سؤال دارم')
 price='فروخته شد' if p['sold'] else (f"{int(p['price']):,} تومان" if str(p['price']).isdigit() else 'قیمت: پیام بدهید')
 rel=sorted((q for q in W if q is not p and q['images']),key=lambda q:q['category']!=c)[:4]
 open(f"p/{p['id']}.html",'w').write(f'''<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(t)} | {E(c)} دست‌ساز | {E(S['name'])}</title><meta name="description" content="{E(d[:155])}"><link rel="canonical" href="{u}">
<meta property="og:type" content="article"><meta property="og:locale" content="fa_IR"><meta property="og:url" content="{u}"><meta property="og:title" content="{E(t)} | {E(S['name'])}"><meta property="og:description" content="{E(d[:155])}"><meta property="og:image" content="{E(im)}">
<script type="application/ld+json">{json.dumps(j,ensure_ascii=False).replace("<",chr(92)+"u003c")}</script>
<style>*{{box-sizing:border-box;margin:0}}body{{font-family:Vazirmatn,Tahoma,"Segoe UI",sans-serif;background:#fbf1e4;color:#3a1a22;line-height:2}}a{{color:#8c3b4a}}main{{max-width:680px;margin:auto;padding:18px}}img{{display:block;width:100%;height:auto;border-radius:18px;margin:12px 0}}h1{{font-size:1.5rem}}.btn{{display:inline-block;background:#8c3b4a;color:#fff;padding:9px 24px;border-radius:99px;text-decoration:none;margin:12px 0}}.r{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:8px}}.r img{{aspect-ratio:1;object-fit:cover;margin:0}}h2{{font-size:1.1rem;margin-top:26px}}</style></head><body><main>
<nav><a href="/">{E(S['name'])}</a> › {E(c)}</nav><h1>{E(t)}</h1>
{''.join(f'<img src="{E(pic(i))}" alt="{E(t)}، {E(c)} دست‌ساز {E(S["name"])}">' for i in p['images'])}
<p>{E(p['desc']).replace(chr(10),'<br>')}</p><p><b>{price}</b></p>
{'' if p['sold'] else f'<a class="btn" href="{E(wa)}" rel="noopener">سفارش در واتساپ</a>'}
<h2>کارهای دیگر</h2><div class="r">{''.join(f'<a href="/p/{q["id"]}"><img src="{E(pic(q["images"][0],1))}" alt="{E(q["title"])}" loading="lazy">{E(q["title"])}</a>' for q in rel)}</div>
<p style="margin-top:22px"><a href="/">همهٔ کارهای {E(S['name'])}</a></p></main></body></html>''')
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{x}</loc></url>' for x in [U+'/']+[f"{U}/p/{p['id']}" for p in W])+'</urlset>')
print("built",len(P),"products")
