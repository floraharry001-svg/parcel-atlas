"""Generate hard-routed Parcel Atlas pages using only the Python standard library."""
from pathlib import Path
from html import escape as esc
from html.parser import HTMLParser
from urllib.parse import urlparse
import json, base64, re, csv, hashlib, shutil, os, sys, time

BASE="https://floraharry001-svg.github.io/parcel-atlas/"
LIT="https://litbuycn.com/"
VERIFY="google56fc916d9d6674d0.html"
INDEX="a1681afe117d4333b50cf830b1428359"
OUT=Path("dist")
DATA=json.loads(Path('atlas.json').read_text(encoding='utf-8'))
CATS=['Shoes','Hoodies/Sweaters','T-Shirts','Jackets','Pants/Shorts','Headwear','Sets','underwear/underpants','Jersey','Accessories']
LINKS=[LIT+'category-911-Shoes.html']+[f'{LIT}search-{n}/name/Shoes.html' for n in range(912,921)]
COLORS=['#ffb4ca','#c4b0ff','#9edbff','#ffce79','#c0eda6','#ffacca','#a2e6ff','#d8c3ff','#baf1da','#ffda61']
DRAW={
'bag':'M4 7H20L21 21H3ZM8 9V6a4 4 0 0 1 8 0v3',
'book':'M12 6Q8 2 2 4V19Q8 17 12 21Q16 17 22 19V4Q16 2 12 6V21',
'sheet':'M3 3h18v18H3z M3 9h18M3 15h18M9 9v12M15 9v12',
'search':'M11 3a8 8 0 1 0 .001 16A8 8 0 0 0 11 3ZM17 17l5 5',
'close':'M5 5L19 19M5 19L19 5','menu':'M3 6h18M3 12h18M3 18h18',
'home':'M2 11L12 3l10 8M5 9v12h5v-7h4v7h5V9',
'down':'M6 9l6 6 6-6',
'grid':'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3ZM14 14h7v7h-7Z',
'globe':'M12 2a10 10 0 1 0 .01 20A10 10 0 0 0 12 2ZM2 12h20M12 2C6 7 6 17 12 22C18 17 18 7 12 2Z',
'star':'M12 1v22M1 12h22M4 4l16 16M4 20L20 4',
'plus':'M12 4v16M4 12h16','check':'M4 12l5 5 11-11',
'pin':'M20 10Q20 15 12 22Q4 15 4 10a8 8 0 0 1 16 0M15 10a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
'tag':'M2 3h10l10 10-9 9L2 11zM8 7a1 1 0 1 1-2 0a1 1 0 1 1 2 0'
}
def icon(n):
 return f'<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{DRAW[n]}"/></svg>'
MARK='<svg aria-hidden="true" viewBox="0 0 44 44" fill="none" xmlns="http://www.w3.org/2000/svg"><g transform="rotate(-20 22 22)" stroke="#101124" stroke-width="2.1"><circle cx="22" cy="22" r="18" fill="#e2ff4b"/><ellipse cx="22" cy="22" rx="8.5" ry="18"/><path d="M4 22H40M7 12Q22 18 37 12M7 32Q22 26 37 32"/></g><path d="M35 0Q36 8 44 9Q36 10 35 18Q34 10 26 9Q34 8 35 0" fill="#fff"/></svg>'
def external(url,body,cls=''):
 assert url.startswith('https://')
 return f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener nofollow">{body}</a>'
def path(d,s=False):
 return d['name'].lower()+('-spreadsheet' if s else '')+'/'
def logo():
 return f'<a class="brand" href="{ROOT}">{MARK}<span>Parcel<b>Atlas</b></span></a>'
def cats(tile=False):
 items=[]
 for i,(c,url) in enumerate(zip(CATS,LINKS)):
  label=esc(c).replace('/','/<wbr>')
  pic=f'<span class="pic" style="background-position:{i%5*25}% {i//5*100}%"></span>'
  items.append(external(url,f'<span class="art" style="--paint:{COLORS[i]}">{pic}</span><span>{label}</span>','cat' if tile else 'choice'))
 return ''.join(items)
def categories():
 return f'<section class="wide category" id="categories"><div class="line"><h2>{icon("tag")}Shop by category</h2><span class="hint">{icon("globe")} Opens on Litbuy</span></div><div class="catlist">{cats(True)}</div></section>'
def dialog(key,title,content):
 return f'<dialog id="{key}" aria-labelledby="{key}-title"><div class="modal"><div class="handle"></div><div class="line"><h2 id="{key}-title">{title}</h2><button class="close" aria-label="Close">{icon("close")}</button></div>{content}</div></dialog>'
def menu():
 return f"""<header><div class="wide nav">{logo()}<nav aria-label="Main"><a href="{ROOT}">Home</a><a href="{ROOT}#platforms">Platforms</a>
 <details class="drop"><summary>Categories {icon('down')}</summary><div class="dropbox"><strong>Categories on Litbuy</strong><div>{cats()}</div></div></details>
 <a href="{ROOT}#reading">Articles</a></nav><button class="find" data-open="finder" aria-label="Find a platform">{icon('search')}<span>Find a platform</span><kbd>/</kbd></button><button class="menuicon" aria-label="Open navigation" data-open="menu">{icon('menu')}</button></div></header>"""
def ending():
 hits=''.join(f"""<div data-key="{esc((d['name']+' '+d['topic']).lower())}"><a href="{ROOT+path(d)}">{esc(d['name'])}</a><a href="{ROOT+path(d,True)}">{icon('sheet')} Spreadsheet</a></div>""" for d in DATA)
 info=f'<div class="quick"><a href="{ROOT}">Home</a><a href="{ROOT}#platforms">Platforms</a><a href="{ROOT}#reading">Articles</a></div>'
 search=dialog('finder','Find a platform',f'<label class="query">{icon("search")}<input type="search" aria-label="Platform name or topic" placeholder="Search by platform or topic" autocomplete="off"></label><div id="results">{hits}</div><p id="noresults" hidden>No matches. Try a shorter name or topic.</p>')
 nav=dialog('menu','Explore',info+'<h3>Categories on Litbuy</h3><div class="twocol">'+cats()+'</div>')
 dock=f'<nav class="dock" aria-label="Mobile"><a href="{ROOT}">{icon("home")}Home</a><button data-open="finder">{icon("search")}Platforms</button><button data-open="menu">{icon("grid")}Categories</button><a href="{ROOT}#reading">{icon("book")}Articles</a></nav>'
 return f"""<footer><div class="wide">{logo()}<p>Independent editorial guides and practice worksheets. Parcel Atlas is unaffiliated with the platforms covered. Category and shopping links open Litbuy in a new tab.</p><a href="{ROOT}#about">About</a></div></footer>{dock}{search}{nav}"""
def hero(d=None,s=False):
 a,b=(d['name'],('Spreadsheet' if s else 'Buying guide')) if d else ('Shopping agent','Guides & sheets')
 desc=d['sheet' if s else 'guide'] if d else 'Compare 33 platforms, check your next order and build a spreadsheet you can take with you.'
 label=d['topic'] if d else 'Independent shopping guides'
 city='Paris, France' if s else 'New York, USA'
 main=external(LIT,icon('bag')+'buy spreadsheet','btn lime')+external(LIT,icon('sheet')+'View spreadsheet','btn white')
 return f"""<section class="hero {'paris' if s else ''}"><div class="wide hero-inner"><div class="copy"><span class="kicker">{icon('star')}{esc(label)}</span>
 <h1><span>{esc(a)}</span> <em>{esc(b)}</em></h1><p>{esc(desc)}</p><div class="actions">{main}</div><small>Both links open Litbuy in a new tab</small></div><span class="city">{icon('pin')}{city}</span></div></section>"""
def reading(records):
 links=[]
 for i,(d,j) in enumerate(records):
  a=d['articles'][j]
  link=ROOT+path(d,j>=2)+a['slug']+'.html'
  links.append(f"""<a class="read" href="{link}" style="--paint:{['#fc94bb','#a997ff','#6cded6','#ffd457'][i%4]}"><div><span>{icon('sheet' if j>=2 else 'book')}{esc(d['name'])} · {'Spreadsheet' if j>=2 else 'Guide'}</span><small>2 min read</small></div><h3>{esc(a['title'])}</h3><p>{esc(a['parts'][0][1].split('. ')[0].rstrip('.'))}.</p></a>""")
 return '<div class="reads">'+''.join(links)+'</div>'
def about():
 return """<section class="wide notes" id="about"><h2>About Parcel Atlas</h2><details open><summary>How do I use the guides?</summary><p>Choose a platform and start with the example that best matches your order. Each guide pairs two articles with a worksheet. Replace the sample values with your measurements or current quotes, then download a CSV copy.</p></details><details><summary>Where do the numbers come from?</summary><p>Worksheet entries are practice examples. Platform notes link to the relevant public guidance where available. Confirm costs, return windows and available services directly with the platform before ordering.</p></details><details><summary>Where do the shopping buttons go?</summary><p>Both shopping buttons and all ten product categories lead to Litbuy. The independent practice spreadsheets open on Parcel Atlas and can be used without visiting the store.</p></details></section>"""
def directory():
 cards=[]
 for i,d in enumerate(DATA):
  name=esc(d['name'])
  color=['#ffd12e','#b8a0fc','#ff9764','#7ee1ce','#ff9fc5','#b2e8ff'][i%6]
  cards.append(f"""<div class="card" data-index="{i}" data-key="{esc((d['name']+' '+d['topic']).lower())}" style="--paint:{color}"><div class="cardtop"><span class="letter">{name[:2].upper()}</span><div><h3>{name}</h3><p>{esc(d['topic'])}</p></div></div><div class="pair"><a href="{path(d)}" aria-label="{name} guide">{icon('book')}Guide</a><a href="{path(d,True)}" aria-label="{name} spreadsheet">{icon('sheet')}Spreadsheet</a></div></div>""")
 return f"""<section id="platforms" class="wide platforms"><div class="line"><h2>{icon('grid')}Platforms <span id="count" aria-live="polite">33</span></h2>
 <div class="controls"><label class="query">{icon('search')}<input id="filter" type="search" placeholder="Find a platform" aria-label="Search platforms or topics"></label>
 <label class="sort"><select aria-label="Sort platforms" id="order"><option value="default">Featured</option><option value="az">A to Z</option></select>{icon('down')}</label></div></div>
 <div id="cards">{''.join(cards)}</div><div id="empty" hidden>No matching platform. <button id="clear">Clear search</button></div></section>"""
def home():
 return hero()+categories()+directory()+f'<section id="reading" class="wide"><h2>{icon("book")}Featured articles</h2>'+reading([(DATA[0],0),(DATA[1],2),(DATA[4],0),(DATA[15],3)])+'</section>'+about()
def reference(d):
 link=external(d['source'],'Platform reference','source') if d['source'] else ''
 return f'<aside class="ref"><h3>{icon("pin")}{esc(d["name"])} notes</h3><p>{esc(d["note"])}</p>{link}</aside>'
def table(d,edit):
 head=''.join('<th scope="col">'+esc(h)+'</th>' for h in d['columns'])
 body=''
 for idx,row in enumerate(d['rows']):
  body+='<tr>'
  for j,v in enumerate(row):
   body+='<td>'+(f'<input aria-label="{esc(d["columns"][j])} row {idx+1}" maxlength="256" value="{esc(str(v))}">' if edit else esc(str(v)))+'</td>'
  body+='</tr>'
 return f'<div class="scroller" tabindex="0" role="region" aria-label="Example rows"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'
def work(d):
 return f"""<section class="wide work" data-filename="{path(d,True)[:-1]}"><div class="line"><h2>{icon("sheet")}{esc(d["topic"])} worksheet</h2><a class="source" href="{ROOT+path(d)}">Buying guide</a></div><p>Edit the sample cells, then download a copy. Changes stay on this page until you leave.</p>
 {table(d,True)}<div class="tools"><button id="add">{icon("plus")} Add row</button><button id="reset">Reset</button><button id="download">{icon('sheet')}Download CSV</button></div><div role="status"></div>
 <noscript><a href="example.csv" download>Download the original CSV</a></noscript></section>"""
def launch(d,s):
 key=d['name']
 main=f'<section class="wide feature" id="reading"><div><h2>{icon("book")}{esc(d["topic"])} articles</h2>'+reading([(d,j) for j in ([2,3] if s else [0,1])])+'</div>'+reference(d)+'</section>'
 if s:
  main=work(d)+main
 else:
  main+=f"""<section class="wide sample"><div class="line"><h2>{icon("sheet")}{esc(key)} spreadsheet</h2><a class="local" href="{ROOT+path(d,True)}">Open worksheet</a></div><p>{esc(d["sheet"])} Sample data below.</p>{table(d,False)}</section>"""
 return hero(d,s)+main+categories()
def article(d,j):
 a=d['articles'][j]
 s=j>1
 homepath=ROOT+path(d,s)
 parent=esc(d['name'])+(' Spreadsheet' if s else ' Buying Guide')
 body=''.join(f'<h2>{esc(h)}</h2><p>{esc(p)}</p>' for h,p in a['parts'])
 return f"""<div class="wide articlebox"><div><nav class="crumb" aria-label="Breadcrumb"><a href="{ROOT}">Home</a> / <a href="{homepath}">{parent}</a></nav><article><div class="kicker">{icon("star")}{esc(d['topic'])} · 2 min read</div>
 <h1>{esc(a['title'])}</h1>{body}<div class="articlelinks"><a class="local" href="{ROOT+path(d,True)}">Open worksheet</a><a class="source" href="{homepath}">{parent} home</a></div></article></div>
 <div class="sidebar">{reference(d)}<h2>Related reading</h2>{reading([(d,n) for n in [j^1,j^2,j^3]])}</div></div>"""
def shorten(t,n=154):
 return t if len(t)<=n else t[:n-1].rsplit(' ',1)[0].rstrip(',.')+'…'
PAGES={}
def page(p,title,desc,body,kind='WebPage',parent='',photo='nyc',topic=''):
 url=BASE+p
 dest=OUT/(p+'index.html' if p.endswith('/') or not p else p)
 dest.parent.mkdir(parents=True,exist_ok=True)
 img=BASE+'assets/'+photo+'.webp'
 desc=shorten(desc)
 assert p not in PAGES
 PAGES[p]=(title,desc)
 graph=[{'@type':'WebSite','@id':BASE+'#site','url':BASE,'name':'Parcel Atlas','inLanguage':'en'},
 {'@type':kind,'@id':url+'#page','url':url,'name':title,'description':desc,'isPartOf':{'@id':BASE+'#site'},'inLanguage':'en','image':img}]
 if kind=='Article':
  graph[1].update(headline=topic,mainEntityOfPage=url,author={'@type':'Organization','name':'Parcel Atlas','url':BASE})
 if p:
  trail=[('Parcel Atlas',BASE)]
  if parent:trail.append((parent,BASE+p.split('/')[0]+'/'))
  trail.append((topic or title,url))
  graph.append({'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':u} for i,(n,u) in enumerate(trail)]})
 schema=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('</','<\\/')
 pagehtml=f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#111125">
<link rel="canonical" href="{url}"><link rel="icon" href="{ROOT}assets/mark.svg"><link rel="stylesheet" href="{ROOT}assets/site.css"><link rel="preload" as="font" href="{ROOT}assets/display.woff" type="font/woff" crossorigin>
<meta property="og:type" content="{'article' if kind=='Article' else 'website'}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Parcel Atlas"><meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{schema}</script><script defer src="{ROOT}assets/app.js"></script></head>
<body><a class="skip" href="#main">Skip to content</a>{menu()}<main id="main">{body}</main>{ending()}</body></html>"""
 dest.write_text(pagehtml,encoding='utf-8')
CSS=r'''@font-face{font-family:Display;src:url(display.woff) format("woff");font-weight:700;font-style:italic;font-display:swap}
:root{--ink:#14132a;--acid:#dfff49;--violet:#6442ed;--paper:#faf9f4;--line:2px solid var(--ink);--shadow:3px 3px 0 var(--ink);--space:clamp(1.65rem,2.5vw,2.35rem);color:var(--ink);background:var(--paper);font-family:Arial,Helvetica,sans-serif;font-size:100%;scroll-padding-top:5rem}
*{box-sizing:border-box}
body,h1,h2,h3,p{margin:0}
a,button,summary,input,select{-webkit-tap-highlight-color:transparent;color:inherit;font:inherit}
a{text-decoration:none}
p{line-height:1.55}
button,summary,select{cursor:pointer}
button,input,select{border:0;background:none;padding:0}
button,a,summary{touch-action:manipulation}
svg{flex:none;display:block}
:focus-visible{outline:3px solid #1773ed;outline-offset:4px}
[hidden],.menuicon,.dock{display:none!important}
::selection{background:#ffe267;color:var(--ink)}
.wide{width:min(90%,1280px);margin-inline:auto}
.skip{position:fixed;top:-8rem;left:1rem;background:white;padding:1rem;color:var(--ink);z-index:60}
.skip:focus{top:.5rem}
header{background:rgba(13,12,34,.94);color:white;backdrop-filter:blur(22px) saturate(140%);-webkit-backdrop-filter:blur(22px) saturate(140%);position:sticky;top:0;z-index:25;border-bottom:1px solid #ffffff25}
.nav,.nav nav,.nav nav>a,.brand,.drop summary,.find,.hint,.kicker,.actions,.btn,.line,h2,.city,.query,.sort,.tools,.local,.tools button,.ref h3,.articlelinks,.controls{display:flex;align-items:center}
.nav{min-height:4.3rem;justify-content:space-between;gap:1.5rem}
.brand{font-weight:1000;letter-spacing:-1.35px;font-size:1.55rem;gap:.42rem;color:white;white-space:nowrap}
.brand b{color:var(--acid)}
.brand svg{width:2.55rem;height:2.55rem}
.nav nav{gap:clamp(1.15rem,2.7vw,2.9rem);font-size:.96rem;font-weight:700}
.nav nav>a,.drop summary{padding:.9rem 0;gap:.4rem}
.nav a:hover,summary:hover,.drop[open] summary{color:var(--acid)}
summary{list-style:none}
summary::-webkit-details-marker{display:none}
.drop summary svg,.hint svg,.city svg,.sort svg{width:1rem;height:1rem}
.drop[open] summary svg{transform:rotate(180deg)}
.drop{position:relative}
.dropbox{position:absolute;top:3.4rem;left:50%;transform:translateX(-50%);width:28rem;background:#18162c;color:white;box-shadow:0 16px 40px #0f062637;border:1px solid #ffffff38;border-radius:1rem;padding:1.15rem;max-height:75vh;overflow:auto}
.dropbox>div,.twocol{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px;padding-top:.8rem}
.dropbox strong{color:#e4e2fb;font-size:.92rem}
.choice{display:flex;align-items:center;gap:.5rem;min-width:0;font-size:.89rem;padding:.25rem 0}
.choice:hover{color:var(--acid)}
.choice .art{width:2.4rem;height:2.4rem;flex:none;border-radius:.5rem}
.find{gap:.6rem;border:1px solid #ffffff52;background:#ffffff0d;color:#fff;font-size:.9rem;border-radius:2rem;padding:.54rem .72rem .54rem .9rem}
.find:hover{background:#ffffff21}
kbd{font:inherit;min-width:1.4rem;border:1px solid #ffffff55;color:#fff;border-radius:5px;padding:1px;margin-left:.75rem}
.hero{color:white;position:relative;isolation:isolate;overflow:hidden;background:#27116c url(nyc.webp) no-repeat center 37%/cover;border-bottom:3px solid var(--ink)}
.paris{background-color:#025050;background-image:url(paris.webp)}
.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#1406467d 0%,#1a0b4d42 34%,transparent 61%),linear-gradient(55deg,#0f0d39a8 12%,transparent 44%);z-index:-1}
.paris:before{background:linear-gradient(90deg,#062834aa,transparent 60%)}
.hero-inner{position:relative;display:flex;align-items:center;min-height:clamp(23rem,29vw,28rem);padding-block:1.6rem}
.kicker,.city,.read span,.read small,.hint{font-weight:700;font-size:.8rem;line-height:1.3;gap:.45rem}
.kicker,.city{text-transform:uppercase;letter-spacing:.085em}
.kicker{color:var(--acid);gap:.56rem}
.kicker svg{stroke-width:3;width:1.2rem;height:1.2rem}
.copy{min-width:0;max-width:50%}
h1{text-wrap:balance}
.copy h1{font:italic 700 clamp(3.8rem,5.85vw,5.85rem)/.92 Display,Impact,sans-serif;letter-spacing:-.028em;margin:.52rem 0 1rem;text-transform:uppercase}
.copy h1>*{display:block;width:max-content;max-width:100%;padding:0 .13em .07em 0;margin-bottom:-.07em;filter:drop-shadow(1px 2px 0 #111026) drop-shadow(2px 3px 0 #120f2b)}
.copy h1 em{color:#ffdf45;background:linear-gradient(#ffff9e 4%,#ffe84d 43%,#ffb42c 87%);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;filter:drop-shadow(1px 2px #ef5a34) drop-shadow(1px 2px #f73870) drop-shadow(2px 3px #1b103e)}
.copy p{font-size:clamp(1rem,1.25vw,1.15rem);max-width:28rem;line-height:1.43;text-wrap:pretty;font-weight:500;text-shadow:0 1px 3px #13052c}
.actions,.tools,.articlelinks{gap:.85rem;flex-wrap:wrap;margin-top:1.15rem}
.btn,.local,.tools button{width:fit-content;gap:.5rem;font-weight:750;border:var(--line);background:#fff;color:var(--ink);padding:.84rem 1.15rem;border-radius:.72rem;box-shadow:var(--shadow);transition:transform .17s ease,box-shadow .17s ease;justify-content:center}
.lime,.local,.tools #download{background:var(--acid)}
.btn:hover,.tools button:hover,.local:hover,.cat:hover .art{transform:translate(-1px,-3px);box-shadow:4px 6px 0 var(--ink)}
.copy small{display:block;margin-top:.79rem;font-size:.8rem;color:#f3f0ff;text-shadow:0 1px 2px #171234}
.city{position:absolute;right:0;bottom:1.4rem;background:var(--ink);padding:.5rem .8rem;border:1px solid #ffffff78;border-radius:3rem;color:white;font-size:.75rem}
.city svg{color:var(--acid)}
.line{justify-content:space-between;gap:.9rem;flex-wrap:wrap}
main>section.wide{padding-block:var(--space)}
main>section.wide+section.wide{border-top:1.5px solid #d2d0d4}
h2{font-size:clamp(1.55rem,2.25vw,2.05rem);letter-spacing:-.048em;gap:.62rem;line-height:1.15;font-weight:850;text-wrap:balance}
h2 svg{width:1em;height:1em;stroke:var(--violet);stroke-width:2.4px}
.hint{color:#514f65;font-size:.9rem;font-weight:500}
.catlist{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:clamp(.55rem,1.04vw,1.05rem);margin-top:1.15rem}
.cat{display:flex;flex-direction:column;align-items:center;gap:.83rem;text-align:center;font-weight:700;font-size:clamp(.875rem,1vw,.96rem);line-height:1.12;letter-spacing:-.025em}
.art{display:grid;place-items:center;background:var(--paint);overflow:hidden}
.cat .art{width:100%;aspect-ratio:1.18;border:var(--line);border-radius:1rem;box-shadow:var(--shadow);transition:transform .17s ease,box-shadow .17s ease}
.pic{height:79%;aspect-ratio:1;background-image:url(icons.webp);background-repeat:no-repeat;background-size:500% 200%;filter:drop-shadow(1px 2px 0 #0002)}
.cat:hover,.pair a:hover,.crumb a:hover,.articlelinks .source:hover{color:var(--violet)}
.controls{gap:.7rem}
#count{font-size:.93rem;letter-spacing:0;display:inline-block;background:#e7e1ff;color:#4626b8;border-radius:2rem;padding:.27rem .63rem}
.query,.sort{border:1.5px solid #aaa8b7;background:white;border-radius:.72rem;position:relative}
.query{gap:.65rem;padding:.75rem .9rem;min-width:0}
.query input{width:100%;min-width:0;outline:0}
.query input::placeholder{color:#696677;opacity:1}
.query:focus-within{outline:2px solid var(--violet);outline-offset:1px}
.controls .query{width:min(22rem,33vw)}
.sort svg{position:absolute;right:.8rem;pointer-events:none}
.sort select{appearance:none;position:relative;padding:.78rem 2.3rem .78rem 1rem;font-weight:600;font-size:.94rem}
#cards,.reads{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1.18rem;margin-top:1.3rem}
.card,.read,.ref{border:var(--line);border-radius:1rem;box-shadow:var(--shadow);background:white;overflow:hidden;min-width:0}
.cardtop{display:flex;align-items:center;gap:.9rem;padding:1.05rem 1.1rem;background:radial-gradient(#15132925 .9px,transparent 1px) right/6px 6px,var(--paint);position:relative;isolation:isolate}
.cardtop:before{content:"";position:absolute;inset:0;background:linear-gradient(105deg,var(--paint) 60%,transparent);z-index:-1}
.letter{display:grid;place-items:center;height:3.4rem;aspect-ratio:1;background:#fffef8;border:var(--line);border-radius:50%;font:italic 700 1.62rem/1 Display,sans-serif;letter-spacing:-1px;box-shadow:2px 2px 0 var(--ink);transform:rotate(-8deg)}
.card h3{font-size:clamp(1.35rem,1.68vw,1.6rem);letter-spacing:-.055em}
.card p{font-size:.91rem;line-height:1.25;margin-top:4px}
.pair{display:grid;grid-template-columns:42fr 58fr;border-top:var(--line)}
.pair a,.quick a,.choice,.read span,#results a{display:flex;align-items:center;gap:.45rem;font-weight:700}
.pair a{justify-content:center;padding:.94rem .3rem;font-size:.93rem}
.pair a+a{border-left:var(--line)}
.pair svg,.read svg,#results svg{width:1.05rem;height:1.05rem}
.pair a:hover,.quick a:hover,#results a:hover{background:#f0ebff}
#empty{margin:1rem 0}
#clear,.source,.crumb a,footer a:not(.brand),noscript a{text-decoration:underline;text-underline-offset:.2em;font-weight:700}
.read{padding:1.25rem;position:relative;border-top:.52rem solid var(--paint)}
.read:hover{background:#f4f1ff}
.read>div{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:.45rem}
.read small{font-weight:500;color:#595269}
.read h3{font-size:1.3rem;line-height:1.12;letter-spacing:-.036em;margin:.87rem 0 .6rem}
.read p{font-size:1rem;color:#49465b;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.notes h2{margin-bottom:1rem}
.notes details{border-bottom:1px solid #bdbbcc}
.notes summary{font-size:1.1rem;font-weight:700;display:flex;justify-content:space-between;align-items:center;gap:1rem;padding:1.05rem 0}
.notes summary:hover{color:#5332cb}
.notes summary:after{content:"+";font-size:1.5rem}
.notes details[open] summary:after{content:"−"}
.notes p{padding-bottom:1rem;max-width:52rem;color:#454053}
footer{background:var(--ink);padding:2.6rem 0;color:#fff;margin-top:1.6rem}
footer .wide{display:flex;align-items:center;gap:2.35rem;justify-content:space-between}
footer p{max-width:46rem;color:#e0def0;font-size:.93rem}
body.locked{overflow:hidden}
dialog{border:var(--line);border-radius:1.4rem;background:white;color:var(--ink);padding:0;width:min(94%,35rem);max-width:100vw;max-height:86dvh;box-shadow:5px 5px var(--ink)}
dialog::backdrop{background:#080919a8;backdrop-filter:blur(5px)}
.modal{padding:1.5rem}
.handle{display:none}
.modal h2{font-size:1.7rem}
.modal h3{margin-top:1.4rem}
.close{padding:.5rem;border:1px solid #c2c0d0;border-radius:100%}
.modal .query,.quick{margin-top:1rem}
#results{max-height:54vh;overflow-y:auto;margin-top:.75rem}
#results>div{display:grid;grid-template-columns:1fr auto;align-items:center;border-top:1px solid #dedbe6}
#results a{padding:.95rem .45rem;min-width:0}
#results a+a{font-size:.9rem;color:#4b2ac0}
.quick{display:flex;gap:.6rem}
.quick a{border-radius:.65rem;background:#ece9ff;padding:.7rem;flex:1;justify-content:center;font-size:.95rem}
.twocol .choice:hover{color:var(--violet)}
.feature{display:grid;grid-template-columns:minmax(0,2fr) minmax(15rem,1fr);gap:1.5rem}
.feature .reads{grid-template-columns:repeat(2,minmax(0,1fr))}
.ref{background:#e6deff;align-self:start;padding:1.4rem}
.ref h3{font-size:1.25rem;gap:.5rem;letter-spacing:-.02em}
.ref p,.sample>p,.work>p{margin:.75rem 0 1rem;max-width:60rem}
.ref a{display:inline-block;font-size:.96rem}
.scroller{overflow-x:auto;border:var(--line);border-radius:.85rem;background:white}
table{border-collapse:collapse;width:100%;text-align:left}
td,th{border:1px solid #d1cddd;border-width:0 1px 1px 0;padding:1rem;min-width:8rem}
th{background:#272544;color:white;font-size:.96rem}
tr:last-child td{border-bottom:none}
tr :last-child{border-right:none}
.work td{padding:0}
td input{width:100%;min-width:10.5rem;display:block;padding:1rem}
td input:focus{outline:3px solid #7152ff;outline-offset:-3px;background:#f1edff}
.tools #download{margin-left:auto}
.work [role=status]{font-size:.95rem;padding-top:.95rem}
.articlebox{display:grid;grid-template-columns:minmax(0,2fr) minmax(17rem,1fr);gap:clamp(2rem,6vw,6rem);padding-block:3rem;max-width:1160px}
.crumb{margin-bottom:2.25rem;font-size:.95rem}
article .kicker{color:#5c39d2}
article h1{font:italic 700 clamp(2.6rem,4.7vw,4.6rem)/1 Display,sans-serif;letter-spacing:-.02em;margin:1rem 0 1.9rem}
article h2{font-size:1.52rem;margin:1.8rem 0 .65rem}
article p{font-size:1.14rem;line-height:1.75;color:#313043;overflow-wrap:anywhere}
.sidebar h2{margin-top:2.3rem;font-size:1.5rem}
.sidebar .reads{grid-template-columns:1fr}
@media(min-width:1680px){.hero{background-size:100% auto;background-position:center 35%}.hero-inner{min-height:29rem}}
@media(max-width:1130px){
 .wide{width:92%}.nav nav{gap:1.3rem}
 #cards,.reads{grid-template-columns:repeat(3,minmax(0,1fr))}
 #reading.wide:not(.feature) .reads{grid-template-columns:1fr 1fr}
 .catlist{gap:.58rem}.cat{font-size:.85rem}.cat .art{border-radius:.8rem}
 .copy{max-width:54%}.copy p{max-width:25rem}
 .hero:before{background:linear-gradient(90deg,#1007339e 5%,#17073e76 40%,transparent 68%)}
 .feature{grid-template-columns:1fr}.feature .ref{margin-top:.3rem}
}
@media(max-width:930px){
 .find span,.find kbd{display:none}.find{padding:.7rem}
 .hero-inner{min-height:22rem}.copy{max-width:62%}
 .catlist{grid-template-columns:repeat(5,minmax(0,1fr));gap:1rem}
 .cat .art{aspect-ratio:1.7}.cat{font-size:.91rem}
 .cardtop{padding:.9rem;gap:.6rem}.card h3{font-size:1.3rem}
 .letter{height:2.8rem;font-size:1.3rem}
 .pair a{font-size:.875rem;gap:.32rem}
 .articlebox{grid-template-columns:1fr}.sidebar .reads{grid-template-columns:repeat(2,minmax(0,1fr))}
 .hero{background-position:56% 50%}
}
@media(max-width:760px){
 :root{scroll-padding-top:4rem}
 .wide{width:91%}.brand{font-size:1.4rem}.brand svg{height:2.1rem;width:2.1rem}
 .nav{min-height:3.6rem;gap:.6rem}.nav nav{display:none}.find{margin-left:auto;border:0;background:transparent}
 .menuicon{display:block!important;padding:.6rem}
 .dock{display:flex!important;position:fixed;z-index:20;bottom:0;width:100%;padding:.44rem 4% calc(.44rem + env(safe-area-inset-bottom));background:rgba(14,13,35,.95);backdrop-filter:blur(20px);color:white;border-top:1px solid #ffffff38;box-shadow:0 -5px 20px #18112620}
 .dock>*{display:grid;place-items:center;gap:.25rem;flex:1;font-size:.78rem;font-weight:700;padding:.24rem}
 .dock svg{color:var(--acid);height:1.32rem;width:1.32rem}
 dialog{width:100%;margin:auto 0 0;border:0;border-radius:1.5rem 1.5rem 0 0;animation:slide .19s ease-out both}
 @keyframes slide{from{transform:translateY(50%)}to{transform:none}}
 .modal{padding:.15rem 5% calc(1.6rem + env(safe-area-inset-bottom))}
 .handle{display:grid;place-items:center;height:1.65rem;touch-action:none}
 .handle:after{content:"";width:3rem;height:5px;border-radius:1rem;background:#bab9c4}
 .city{display:none}.copy{max-width:80%}.copy h1{font-size:clamp(3rem,8vw,3.85rem)}
 .hero{background-position:64% center}.hero:before{background:linear-gradient(90deg,#19104ec4, #150d42a6 42%,transparent 81%),linear-gradient(0deg,#0f0d3be6 0%,transparent 66%)}
 .paris:before{background:linear-gradient(90deg,#032729ba, #0b3432b0 42%,transparent 85%),linear-gradient(0deg,#072c2fea,transparent 68%)}
 .copy p{max-width:22rem}.btn{padding:.78rem .9rem;font-size:.94rem;gap:.35rem}
 .hero-inner{min-height:21rem}
 .catlist{gap:1rem .6rem}.cat .art{aspect-ratio:1.22}.cat{font-size:.875rem;gap:.63rem}
 #cards{grid-template-columns:1fr 1fr;gap:1rem}
 .cardtop{padding:1rem}.pair a{padding:1rem .25rem}
 .controls{width:100%}.controls .query{flex:1}
 .feature .reads,.sidebar .reads{grid-template-columns:1fr}
 .line h2{font-size:1.52rem}
 footer{padding-bottom:calc(6.8rem + env(safe-area-inset-bottom))}
 footer .wide{display:grid;gap:1.2rem}
 .articlebox{padding-top:1.55rem}
 article p{font-size:1.05rem}
 .crumb{margin-bottom:1.55rem}
 .tools button,.local{font-size:.94rem;padding:.72rem}
}
@media(max-width:540px){
 .hero{background-position:76% top;background-size:auto 100%}
 .hero-inner{min-height:0;padding:1.35rem 0 1.2rem}
 .copy{max-width:100%;width:100%}
 .copy h1{font-size:clamp(2.38rem,9.45vw,3.23rem);margin:.74rem 0 1.2rem;line-height:.99}
 .copy p{max-width:79%;font-size:1rem;line-height:1.38}
 .copy small{font-size:.75rem}.kicker{font-size:.75rem;letter-spacing:.05em}
 .actions{display:grid;grid-template-columns:1fr 1fr;gap:.54rem;margin-top:1.1rem}
 .btn{border-radius:.65rem;font-size:clamp(.875rem,3.6vw,.97rem);padding:.85rem .15rem;width:100%;letter-spacing:-.025em}.btn svg{width:1.08rem}
 .line{gap:.85rem}.category .line{gap:.4rem}.category h2{font-size:1.37rem}
 .hint{font-size:.81rem;gap:.3rem}.hint svg{width:.95rem}
 .catlist{display:flex;margin:1rem -4.9% -.7rem;padding:0 4.9% .7rem;overflow-x:auto;scroll-snap-type:x proximity;scroll-padding-left:4.9%;scrollbar-width:thin;gap:.85rem}
 .cat{flex:none;width:5.84rem;scroll-snap-align:start}.cat .art{aspect-ratio:1.13}
 #cards,.reads,#reading.wide:not(.feature) .reads{grid-template-columns:1fr}
 #cards{gap:.95rem;margin-top:.95rem}
 .card{display:flex;justify-content:space-between;background:var(--paint)}
 .cardtop{flex:1;padding:.8rem;gap:.7rem}
 .pair{display:flex;flex-direction:column;border:0;border-left:var(--line);background:white}
 .pair a{justify-content:flex-start;padding:.85rem .69rem;min-height:44px;gap:.42rem}
 .pair a+a{border:0;border-top:var(--line)}
 .card h3{font-size:1.32rem}.card p{font-size:.9rem}
 .controls{gap:.52rem}.query{padding:.75rem .6rem;gap:.35rem}.sort select{padding-left:.6rem;padding-right:1.88rem}.sort svg{right:.5rem}
 .tools{gap:.53rem}.tools #download{margin:0}
 .articlelinks{align-items:flex-start;flex-direction:column;gap:1.25rem}
 .choice{font-size:.875rem;line-height:1.15;overflow-wrap:anywhere}
}
@media(max-width:370px){.letter,.hint svg,.btn svg{display:none}.cardtop{padding:.63rem}.hint{font-size:.78rem}.category h2{font-size:1.25rem}.twocol{gap:6px}.choice .art{width:2rem;height:2rem}.quick a{font-size:.88rem;padding:.64rem .42rem}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
'''
JS=r''''use strict';
const one=(s,p=document)=>p.querySelector(s),all=(s,p=document)=>Array.from(p.querySelectorAll(s));
const sheets=all('dialog');
function openSheet(id){
  const d=document.getElementById(id);
  if(!d)return;
  sheets.filter(o=>o.open).forEach(o=>o.close());
  d.showModal();
  document.body.classList.add('locked');
  if(id==='finder')one('input',d).focus();
}
all('[data-open]').forEach(b=>b.onclick=()=>openSheet(b.dataset.open));
sheets.forEach(d=>{
  one('.close',d).onclick=()=>d.close();
  d.addEventListener('click',e=>{if(e.target===d||e.target.closest('a'))d.close()});
  d.onclose=()=>{if(!one('dialog[open]'))document.body.classList.remove('locked')};
  let start;
  const handle=one('.handle',d);
  handle.ontouchstart=e=>start=e.touches[0].clientY;
  handle.ontouchend=e=>{if(e.changedTouches[0].clientY>start+54)d.close()};
});
const drop=one('.drop');
document.addEventListener('click',e=>{if(!drop.contains(e.target)||e.target.closest('a'))drop.open=false});
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&drop.open){drop.open=false;one('summary',drop).focus()}
  if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.target.closest('input,textarea,[contenteditable]')){e.preventDefault();openSheet('finder')}
});
function filterBox(field,list,empty){
  const value=field.value.toLowerCase().trim(),items=all('[data-key]',list);
  let count=0;
  items.forEach(el=>{el.hidden=!el.dataset.key.includes(value);if(!el.hidden)count++});
  empty.hidden=!!count;
  return count;
}
const finder=one('#finder input');
finder.oninput=()=>filterBox(finder,one('#results'),one('#noresults'));
finder.onkeydown=e=>{if(e.key==='Enter')one('#results [data-key]:not([hidden]) a')?.click()};
const field=one('#filter');
if(field){
 const cards=one('#cards');
 const update=()=>one('#count').textContent=filterBox(field,cards,one('#empty'));
 field.oninput=update;
 one('#clear').onclick=()=>{field.value='';update();field.focus()};
 one('#order').onchange=e=>{
   const byName=e.target.value==='az';
   all('[data-key]',cards).sort((a,b)=>byName?a.dataset.key.localeCompare(b.dataset.key):Number(a.dataset.index)-Number(b.dataset.index)).forEach(row=>cards.append(row))
 };
}
const work=one('.work');
if(work){
 const body=one('tbody',work), sample=body.innerHTML, cols=all('th',work).map(h=>h.textContent);
 const message=one('[role=status]',work);
 const labels=()=>all('tr',body).forEach((r,i)=>all('input',r).forEach((v,j)=>v.setAttribute('aria-label',cols[j]+' row '+(i+1))));
 labels();
 one('#add').onclick=()=>{
   const r=body.insertRow();
   cols.forEach(()=>{let input=document.createElement('input');input.maxLength=256;r.insertCell().append(input)});
   labels();one('input',r).focus();message.textContent='Row added.'
 };
 one('#reset').onclick=()=>{if(window.confirm('Restore the three sample rows? This clears your changes.')){body.innerHTML=sample;labels();message.textContent='Sample restored.'}};
 one('#download').onclick=()=>{
   const rows=all('tr',body).map(r=>all('input',r).map(i=>i.value));
   const quote=v=>'"'+(/^\s*[=+@-]/.test(v)?"'":"")+v.replace(/"/g,'""')+'"';
   const csv=[cols,...rows].map(r=>r.map(quote).join(',')).join('\r\n');
   const url=URL.createObjectURL(new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8;'}));
   let a=document.createElement('a');a.href=url;a.download=work.dataset.filename+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
   message.textContent=rows.length+' rows exported.'
 };
 work.oninput=()=>message.textContent='Download your changes before leaving this page.'
}
'''
def build():
 global ROOT
 if OUT.exists():shutil.rmtree(OUT)
 assets=OUT/'assets'
 assets.mkdir(parents=True)
 for n,parts in json.loads(Path('media.json').read_text()).items():
  assert n in ('nyc.webp','paris.webp','icons.webp','OFL.txt','display.woff')
  (assets/n).write_bytes(base64.b64decode(''.join(parts),validate=True))
 (assets/'mark.svg').write_text(MARK)
 (assets/'site.css').write_text(CSS)
 (assets/'app.js').write_text(JS)
 ROOT='./'
 page('','Shopping Agent Guides & Spreadsheets | Parcel Atlas','Browse 33 shopping agents, compare garment fit and shipping options, and edit downloadable worksheets with practical examples for each platform.',home(),'CollectionPage')
 ROOT='../'
 for d in DATA:
  name=d['name']
  for s in (False,True):
   label=name+(' Spreadsheet' if s else ' Buying Guide')
   route=path(d,s)
   photo='paris' if s else 'nyc'
   desc=d['sheet' if s else 'guide']+(' Edit the '+name+' worksheet and export it as CSV.' if s else ' Read two practical guides for '+name+'.')
   page(route,label+' – '+d['topic']+' | Parcel Atlas',desc,launch(d,s),'CollectionPage',photo=photo,topic=label)
   if s:
    with (OUT/route/'example.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows([d['columns']]+d['rows'])
   for j in ([2,3] if s else [0,1]):
    a=d['articles'][j]
    assert re.fullmatch('[a-z0-9-]+',a['slug'])
    page(route+a['slug']+'.html',a['title']+' | '+label,label+' — '+a['parts'][0][1],article(d,j),'Article',label,photo,a['title'])
 assert len(DATA)==33 and len(PAGES)==199
 assert all(len(set(t))==len(PAGES) for t in zip(*PAGES.values()))
 (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f' <url><loc>{BASE+p}</loc></url>\n' for p in PAGES)+'</urlset>\n')
 (OUT/'sitemap.txt').write_text(''.join(BASE+p+'\n' for p in PAGES))
 (OUT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
 (OUT/VERIFY).write_text('google-site-verification: '+VERIFY)
 (OUT/(INDEX+'.txt')).write_text(INDEX)
 (OUT/'404.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="robots" content="noindex"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page missing | Parcel Atlas</title><link rel="stylesheet" href="{BASE}assets/site.css"><main class="wide"><section class="hero"><div class="wide hero-inner"><div class="copy"><h1>Page missing</h1><a class="local" href="{BASE}">Parcel Atlas home</a></div></div></section></main></html>')
 print(f"Built {len(PAGES)} canonical URLs including {len(DATA)*4} articles.")
def submit():
 from urllib.request import urlopen,Request
 from xml.etree import ElementTree as ET
 from urllib.error import HTTPError
 keyurl=BASE+INDEX+'.txt'
 for n in range(9):
  try:
   if urlopen(keyurl,timeout=12).read().decode().strip()==INDEX:break
  except OSError:pass
  time.sleep(8)
 else:raise RuntimeError('Waiting for live key file. No submission sent.')
 urls=[loc.text for loc in ET.fromstring(urlopen(BASE+'sitemap.xml',timeout=25).read()).iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
 assert len(set(urls))==199 and all(u.startswith(BASE) for u in urls)
 payload=json.dumps(dict(host=urlparse(BASE).hostname,key=INDEX,keyLocation=keyurl,urlList=urls)).encode()
 req=Request("https://www.bing.com/indexnow",data=payload,headers={"Content-Type":"application/json; charset=utf-8"})
 try:
  with urlopen(req,timeout=40) as result:
   print(f'Bing IndexNow HTTP {result.status} for {len(urls)} URLs')
   assert result.status in (200,202)
   if 'GITHUB_STEP_SUMMARY' in os.environ:
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:f.write(f'### Bing IndexNow · HTTP {result.status} · {len(urls)} URLs\n')
 except HTTPError as e:
  print(e.code,e.read().decode()[:400])
  raise
if __name__=='__main__':
 if sys.argv[1:]==['--notify-bing']:submit()
 else:build()
