#!/usr/bin/env python3
"""Build SEO parts (JSON-LD, og:image, noscript list, sitemap, robots) from site.json + products.json."""
import json,re,html
S=json.load(open('site.json'));P=json.load(open('products.json'));U=S['url'].rstrip('/')
def ab(i): i=i.split('?')[0]; return i if i.startswith('http') else U+'/'+i
ld={"@context":"https://schema.org","@type":"Store","name":S['name'],"url":U+"/","description":S['tagline']+" — "+S['about'][:160],"sameAs":["https://instagram.com/"+S['instagram']],"inLanguage":"fa",
 "image":ab(P[0]['images'][0]) if P and P[0]['images'] else None}
ld=[ld,{"@context":"https://schema.org","@type":"ItemList","name":"کارهای دست‌ساز","itemListElement":[{"@type":"ListItem","position":n,"name":p['title'],"url":f"{U}/p/{p['id']}"} for n,p in enumerate(P,1)]}]
seo=f'''<!--SEO-START-->
<meta name="description" content="خرید دیوارکوب دست‌ساز (گربه، گل و مرغ، سرو، پتینه)، گوشواره هنری و تابلو نقاشی، مستقیم از هنرمند. سفارش طرح اختصاصی در واتساپ.">
<link rel="canonical" href="{U}/"><meta property="og:type" content="website"><meta property="og:locale" content="fa_IR">
<meta property="og:image" content="{ab(P[0]['images'][0]) if P and P[0]['images'] else ''}">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False).replace("<","\\u003c")}</script>
<!--SEO-END-->'''
ns='<!--NS-START--><h2>'+html.escape(S['name'])+'</h2><p>'+html.escape(S['about'])+'</p><ul>'+''.join(f"<li>{html.escape(p['title'])} — {html.escape(p['category'])}</li>" for p in P)+'</ul><!--NS-END-->'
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
X=json.load(open('seo.json'));_ids={p['id'] for p in P if p['images']}
C={c:v for c,v in X['cats'].items() if any(p['category']==c for p in P)}
C.update({c:v for c,v in X['topics'].items() if c not in C and _ids&set(v['works'])})  # buyer-search pages
os.makedirs('c',exist_ok=True)
E=lambda t:html.escape(t,quote=True)
W=[p for p in P if re.fullmatch(r'[\w-]+',p['id'],re.A)]
def dim(i):  # width/height so the page does not jump while the photo loads
 f=i.split('?')[0]
 if not os.path.exists(f): return ''
 import subprocess
 n=re.findall(r'pixel(?:Width|Height): (\d+)',subprocess.run(['sips','-g','pixelWidth','-g','pixelHeight',f],capture_output=True,text=True).stdout)
 return f' width="{n[0]}" height="{n[1]}"' if len(n)==2 else ''
def pic(i,t=''):
 i=i.split('?')[0];w=re.sub(r'\.jpg$','.webp',i)
 if i.startswith('images/') and os.path.exists(w): i=w
 if t and os.path.exists(i.replace('images/','images/t/')): i=i.replace('images/','images/t/')
 return i if i.startswith('http') else '/'+i.lstrip('/')
TL=lambda i:(lambda k:'<p>بیشتر ببینید: '+' · '.join(map(CL,k))+'</p>' if k else '')([c for c,v in C.items() if i in v.get('works',[])])
CL=lambda c:f'<a href="/c/{C[c]["slug"]}">{E(c)}</a>' if c in C else E(c)
for p in W:
 t,c,u=p['title'],p['category'],f"{U}/p/{p['id']}"
 v=X['works'].get(p['id'],'')
 d=f"{t}، {c} دست‌ساز کار {S['name']}. "+(v or p['desc'].replace('\n','، '))
 im=ab(p['images'][0]) if p['images'] else ''
 j={"@context":"https://schema.org","@type":"VisualArtwork","name":t,"url":u,"image":im,"description":d,"artform":c,"inLanguage":"fa","creator":{"@type":"Person","name":S['name'],"url":U+"/"}}
 j=[j,{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":n,"name":a,"item":b} for n,(a,b) in enumerate([(S['name'],U+'/')]+([(c,U+'/c/'+C[c]['slug'])] if c in C else [])+[(t,u)],1)]}]
 wa='https://wa.me/'+S['whatsapp']+'?text='+urllib.parse.quote(f'سلام، دربارهٔ «{t}» سؤال دارم')
 price='فروخته شد' if p['sold'] else (f"{int(p['price']):,} تومان" if str(p['price']).isdigit() else 'قیمت: پیام بدهید')
 rel=sorted((q for q in W if q is not p and q['images']),key=lambda q:q['category']!=c)[:4]
 open(f"p/{p['id']}.html",'w').write(f'''<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="max-image-preview:large"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(X['titles'].get(p['id'],t+' | '+c+' دست‌ساز'))} | {E(S['name'])}</title><meta name="description" content="{E(d[:155])}"><link rel="canonical" href="{u}">
<meta property="og:type" content="article"><meta property="og:locale" content="fa_IR"><meta property="og:url" content="{u}"><meta property="og:title" content="{E(t)} | {E(S['name'])}"><meta property="og:description" content="{E(d[:155])}"><meta property="og:image" content="{E(im)}">
<script type="application/ld+json">{json.dumps(j,ensure_ascii=False).replace("<",chr(92)+"u003c")}</script>
<style>*{{box-sizing:border-box;margin:0}}body{{font-family:Vazirmatn,Tahoma,"Segoe UI",sans-serif;background:#fbf1e4;color:#3a1a22;line-height:2}}a{{color:#8c3b4a}}main{{max-width:680px;margin:auto;padding:18px}}img{{display:block;width:100%;height:auto;border-radius:18px;margin:12px 0}}h1{{font-size:1.5rem}}.btn{{display:inline-block;background:#8c3b4a;color:#fff;padding:9px 24px;border-radius:99px;text-decoration:none;margin:12px 0}}.r{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:8px}}.r img{{aspect-ratio:1;object-fit:cover;margin:0}}h2{{font-size:1.1rem;margin-top:26px}}</style></head><body><main>
<nav><a href="/">{E(S['name'])}</a> › {CL(c)}</nav><h1>{E(t)}</h1>
{''.join(f'<img src="{E(pic(i))}" alt="{E(t)}، {E(c)} دست‌ساز {E(S["name"])}"{dim(i)}{' loading="lazy"' if k else ' fetchpriority="high"'}>' for k,i in enumerate(p['images']))}
{f'<p>{E(v)}</p>' if v else ''}<p>{E(p['desc']).replace(chr(10),'<br>')}</p><p><b>{price}</b></p>
{'' if p['sold'] else f'<a class="btn" href="{E(wa)}" rel="noopener">سفارش در واتساپ</a>'}
{TL(p['id'])}<h2>کارهای دیگر</h2><div class="r">{''.join(f'<a href="/p/{q["id"]}"><img src="{E(pic(q["images"][0],1))}" alt="{E(q["title"])}" loading="lazy">{E(q["title"])}</a>' for q in rel)}</div>
<p style="margin-top:22px"><a href="/">همهٔ کارهای {E(S['name'])}</a></p></main></body></html>''')
CSS='<style>*{box-sizing:border-box;margin:0}body{font-family:Vazirmatn,Tahoma,"Segoe UI",sans-serif;background:#fbf1e4;color:#3a1a22;line-height:2}a{color:#8c3b4a}main{max-width:680px;margin:auto;padding:18px}img{display:block;width:100%;height:auto;border-radius:18px;margin:12px 0}h1{font-size:1.5rem}.btn{display:inline-block;background:#8c3b4a;color:#fff;padding:9px 24px;border-radius:99px;text-decoration:none;margin:12px 0}.r{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:12px;margin-top:8px}.r img{aspect-ratio:1;object-fit:cover;margin:0}h2{font-size:1.1rem;margin-top:26px}</style>'
for c,v in C.items():
 u=f"{U}/c/{v['slug']}";L=[p for p in W if p['images'] and (p['id'] in v['works'] if 'works' in v else p['category']==c)]
 if not L: continue
 j=[{"@context":"https://schema.org","@type":"CollectionPage","name":v['h1'],"url":u,"inLanguage":"fa","mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":n,"name":p['title'],"url":f"{U}/p/{p['id']}"} for n,p in enumerate(L,1)]}},
  {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":S['name'],"item":U+"/"},{"@type":"ListItem","position":2,"name":c,"item":u}]}]
 wa='https://wa.me/'+S['whatsapp']+'?text='+urllib.parse.quote(f'سلام، دربارهٔ «{c}» سؤال دارم')
 open(f"c/{v['slug']}.html",'w').write('<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="max-image-preview:large"><meta name="viewport" content="width=device-width,initial-scale=1">'
 f'<title>{E(v["title"])} | {E(S["name"])}</title><meta name="description" content="{E(v["text"][0][:155])}"><link rel="canonical" href="{u}"><meta property="og:type" content="website"><meta property="og:locale" content="fa_IR"><meta property="og:url" content="{u}"><meta property="og:title" content="{E(v["title"])}"><meta property="og:description" content="{E(v["text"][0][:155])}"><meta property="og:image" content="{E(ab(L[0]["images"][0]))}">'
 f'<script type="application/ld+json">{json.dumps(j,ensure_ascii=False).replace("<",chr(92)+"u003c")}</script>{CSS}</head><body><main><nav><a href="/">{E(S["name"])}</a> › {E(c)}</nav><h1>{E(v["h1"])}</h1><p>{E(v["text"][0])}</p><div class="r">'
 +''.join(f'<a href="/p/{p["id"]}"><img src="{E(pic(p["images"][0],1))}" alt="{E(p["title"])}، {E(c)} دست‌ساز" loading="lazy">{E(p["title"])}</a>' for p in L)
 +'</div><div style="margin-top:20px">'+''.join(f'<h2>{E(t[3:])}</h2>' if t.startswith('## ') else f'<p>{E(t)}</p>' for t in v['text'][1:])+f'</div><a class="btn" href="{E(wa)}" rel="noopener">پیام در واتساپ</a><h2>دسته‌های دیگر</h2><p>'
 +' · '.join(CL(k) for k in C if k!=c)+f' · <a href="/">همهٔ کارها</a></p></main></body></html>')
for f in os.listdir('c'):
 if f[:-5] not in [v['slug'] for v in C.values()]: os.remove('c/'+f)
h=open('index.html').read()
# static cards: crawlers (and slow phones) see the works before JS runs; draw() replaces them
def card(p):
 pr='فروخته شد' if p['sold'] else (f"{int(p['price']):,} تومان" if str(p['price']).isdigit() else 'قیمت: پیام بدهید')
 im=f'<img src="{E(pic(p["images"][0],1).lstrip("/"))}" alt="{E(p["title"])}" loading="lazy" decoding="async" width="400" height="400">' if p['images'] else '✦'
 return f'<a class="card" href="p/{p["id"]}" style="color:inherit;text-decoration:none"><div class="ph">{im}</div><div class="in"><h3>{E(p["title"])}</h3><div class="{"sold" if p["sold"] else "price"}">{pr}</div></div></a>'
h=re.sub(r'<!--GR-START-->.*?<!--GR-END-->',lambda m:'<!--GR-START-->'+''.join(map(card,W))+'<!--GR-END-->',h,flags=re.S)
h=re.sub(r'<!--CL-START-->.*?<!--CL-END-->',lambda m:'<!--CL-START-->'+' · '.join(f'<a href="c/{v["slug"]}" style="color:inherit">{E(v["h1"])}</a>' for v in C.values())+'<!--CL-END-->',h,flags=re.S)
open('index.html','w').write(h)
import subprocess,datetime
def lm(u):  # real last change of the page, from git
 f=(u[len(U)+1:]+'.html') if u!=U+'/' else 'index.html'
 g=lambda *a:subprocess.run(['git',*a,'--',f],capture_output=True,text=True).stdout.strip()
 d=g('log','-1','--format=%cs')
 return datetime.date.today().isoformat() if not d or g('status','--porcelain') else d
sm=lambda u,ims=():f'<url><loc>{u}</loc><lastmod>{lm(u)}</lastmod>'+''.join(f'<image:image><image:loc>{E(ab(i))}</image:loc></image:image>' for i in ims)+'</url>'
open('sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'+sm(U+'/')+''.join(sm(f"{U}/c/{v['slug']}") for v in C.values())+''.join(sm(f"{U}/p/{p['id']}",p['images']) for p in W)+'</urlset>')
print("built",len(P),"products")
