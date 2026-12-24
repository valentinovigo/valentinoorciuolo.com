"""Genera le pagine di Opposites Attract da catalogo.json.  Uso: python3 _oa/build.py
Per aggiungere un'uscita: copertina in images/oa/, una riga in catalogo.json, poi rilanciare."""
import json, html, pathlib, re
R=pathlib.Path(__file__).resolve().parent.parent
D=json.loads((R/'_oa/catalogo.json').read_text()); E=D['etichetta']; A=D['artisti']
B='https://valentinoorciuolo.com/'; UM='4b3b395d-b0a5-42c5-b5bf-38885ff62b72'
e=lambda s: html.escape(s,quote=True)
CSS='''
@font-face{font-family:Outfit;src:url(/images/oa/outfit.woff2) format('woff2');font-weight:100 900;font-display:swap}
:root{--bg:#0b0605;--ink:#fff6ee;--mute:#dcbfae;--line:#43241a;--amber:#f0a45e}
*{box-sizing:border-box;margin:0}html{background:var(--bg);color-scheme:dark}
body{color:var(--ink);font:400 17px/1.5 Outfit,'Helvetica Neue',Arial,sans-serif;background:var(--bg);overflow-x:hidden}
a{color:inherit;text-decoration:none}img{display:block;max-width:100%}
:focus-visible{outline:3px solid #fff;outline-offset:3px;border-radius:4px}
.w{max-width:1080px;margin:0 auto;padding:0 20px}
.bar{position:absolute;z-index:3;top:0;left:0;right:0;display:flex;justify-content:space-between;gap:16px;padding:14px 20px;font-size:15px}
.bar a{display:inline-flex;align-items:center;gap:9px;min-height:44px;text-shadow:0 1px 10px #0b0605,0 0 3px #0b0605}
.bar img{width:30px;height:30px;border-radius:50%}
h1{font-weight:400;letter-spacing:-.025em;line-height:1}
h2{font-weight:400;font-size:26px;letter-spacing:-.01em;margin:0 0 18px}
.b{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 24px;border:1px solid var(--ink);border-radius:3px}
.b.p{background:var(--ink);color:#1a0b07}.b:hover{background:var(--amber);border-color:var(--amber);color:#1a0b07}
.bs{display:flex;flex-wrap:wrap;gap:10px}
.g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 14px}
.g a img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:2px}
.g b{display:block;font-weight:500;line-height:1.25;margin-top:11px}.g span{color:var(--mute);font-size:15px}
.g a:hover b{color:var(--amber)}
section.w{padding-top:52px}iframe{border:0;width:100%;border-radius:12px;display:block;margin-bottom:14px}
footer{margin-top:64px;padding:0 0 36px;color:var(--mute);font-size:15px}
footer .bs{gap:4px 22px}footer a{min-height:44px;display:inline-flex;align-items:center}footer a:hover{color:var(--ink)}
footer .su{display:flex;align-items:center;gap:18px;color:var(--ink);padding:26px 0;margin-bottom:16px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.su img{width:84px;height:84px;border-radius:50%}.su b{display:block;font-weight:400;font-size:clamp(28px,7.4vw,44px);line-height:1.1;letter-spacing:-.02em}.su small{display:block;font-size:16px;color:var(--mute)}.su:hover b{color:var(--amber)}
footer .su.vo{justify-content:space-between;flex-wrap:wrap;background:linear-gradient(120deg,#F65058,#6a2a48);border:0;padding:24px 22px;clip-path:polygon(0 0,calc(100% - 14px) 0,100% 14px,100% 100%,14px 100%,0 calc(100% - 14px));color:#1a0f14}
.su.vo small{color:#1a0f14}.su.vo:hover b{color:#1a0f14}.su i{font-style:normal;font-size:17px;background:#1a0f14;color:#fbf1ea;padding:13px 22px;border-radius:3px}
@media(min-width:720px){.g{grid-template-columns:repeat(3,minmax(0,1fr));gap:36px 24px}.g.l{grid-template-columns:repeat(4,minmax(0,1fr))}h2{font-size:32px}}
'''
def page(path,title,desc,img,ld,css,body):
    u=B+path; out=R/path/'index.html'; out.parent.mkdir(exist_ok=True)
    out.write_text(f'''<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{u}">
<link rel="icon" href="/images/oa/icona.png">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{B+img}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
<link rel="preload" href="/images/oa/outfit.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}{css}</style>
<script defer src="https://cloud.umami.is/script.js" data-website-id="{UM}"></script>
</head>
<body>
{body}
<script>document.addEventListener('click',e=>{{const a=e.target.closest('a');if(a&&window.umami)umami.track('link',{{etichetta:a.getAttribute('href')}})}})</script>
</body>
</html>
''')
# Gerarchia: artista -> opposites attract -> valentinoorciuolo.com (ogni livello rimanda solo a quello sopra)
def foot(etichetta=False):
    if etichetta: su='<a class="su vo" href="/"><span><b>Valentino Orciuolo</b><small>Produttore audio e musicale</small></span><i>Vai al sito</i></a>'
    else: su='<a class="su" href="/oppositesattract/"><img src="/images/oa/luce0.jpg" alt="" width="84" height="84" loading="lazy"><span><b>opposites attract</b><small>Tutti gli artisti dell\'etichetta</small></span></a>'
    return f'''<footer><div class="w">{su}<div class="bs"><a href="{E['bandcamp']}">Bandcamp</a><a href="{E['instagram']}">Instagram</a></div></div></footer>'''
def cover(u): return '/'+(u.get('img') or f"images/oa/{u['c']}.jpg")
def tiles(L,cls=''): return f'<div class="g{cls}">'+''.join(L)+'</div>'
SPU='https://open.spotify.com/'
for a in A:
    foto=a['foto'] or 'images/oa/hero.jpg'; bc=a['bandcamp']; sp=a['spotify'] and SPU+'artist/'+a['spotify'] or (a['uscite'] and SPU+a['uscite'][0]['s'])
    bt=[('Bandcamp',bc)] if bc else []
    bt+=[('Spotify',sp)]
    if a['instagram']: bt.append(('Instagram',a['instagram']))
    btn=''.join(f'<a class="b{" p" if i==0 else ""}" href="{h}">{t}</a>' for i,(t,h) in enumerate(bt))
    us=''
    if a['uscite']: us='<section class="w"><h2>Uscite</h2>'+tiles([f'<a href="{SPU+u["s"]}"><img src="{cover(u)}" alt="Copertina di {e(u["t"])}" width="700" height="700" loading="lazy"><b>{e(u["t"])}</b><span>{e(u["tipo"])}</span></a>' for u in a['uscite']])+'</section>'
    pl=a.get('player') or ([('artist/'+a['spotify'])] if a['spotify'] else [a['uscite'][0]['s']])
    us=f'<section class="w"><h2>Ascolta</h2>'+''.join(f'<iframe title="{e(a["nome"])} su Spotify" src="{SPU}embed/{p}?theme=0" height="352" loading="lazy" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"></iframe>' for p in pl)+'</section>'+us
    ld={'@context':'https://schema.org','@type':'MusicGroup','name':a['nome'],'url':B+a['slug']+'/','genre':a['genere'],'image':B+foto,'sameAs':[h for t,h in bt if h],
        'album':[{'@type':'MusicAlbum','name':u['t'],'image':B[:-1]+cover(u),'url':SPU+u['s'],'recordLabel':{'@type':'Organization','name':'Opposites Attract','url':B+'oppositesattract/'}} for u in a['uscite']]}
    css='''.h{position:relative;min-height:min(74vh,640px);display:flex;align-items:flex-end;overflow:hidden}
.h>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.h:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(11,6,5,.35),rgba(11,6,5,0) 26%,rgba(11,6,5,.55) 62%,#0b0605)}
.h .w{position:relative;z-index:2;width:100%;padding-bottom:10px}.h h1{font-size:clamp(50px,13vw,124px);overflow-wrap:anywhere}.h p{font-size:20px;color:var(--mute);margin:10px 0 22px}'''
    page(a['slug'],f"{a['nome']} · Opposites Attract",a['seo'],foto,ld,css,f'''<nav class="bar"><a href="/oppositesattract/" aria-label="Torna a opposites attract">← <img src="/images/oa/luce{a['luce']}.jpg" alt="">opposites attract</a></nav>
<header class="h"><img src="/{foto}" alt="" style="object-position:{a['pos'] or '50% 0'}"><div class="w"><h1>{e(a['nome'])}</h1><p>{e(a['tipo'])}</p><div class="bs">{btn}</div></div></header>
<main>{us}</main>
{foot()}''')
cards=[f'<a href="/{a["slug"]}/"><img src="/{a["scheda"] or "images/oa/luce%d.jpg"%a["luce"]}" alt="" width="700" height="700" loading="lazy"><b>{e(a["nome"])}</b><span>{e(a["tipo"])}</span></a>' for a in A]
ld={'@context':'https://schema.org','@type':'Organization','additionalType':'https://www.wikidata.org/wiki/Q18127','name':'Opposites Attract','url':B+'oppositesattract/','logo':B+'images/oa/luce0.jpg','description':E['seo'],'founder':{'@type':'Person','name':'Valentino Orciuolo','url':B},'location':'Roma','sameAs':[E['bandcamp'],E['instagram']]}
K=json.loads((R/'_oa/estratti.json').read_text())
brani=[{'a':a['nome'],'u':f"/{a['slug']}/",'g':a['angolo'],'k':[[x['t'],f"/audio/oa/{x['o']}",x['p']] for x in K if x['s']==a['slug']]} for a in A if any(x['s']==a['slug'] for x in K)]
page('oppositesattract','Opposites Attract, etichetta musicale di Roma',E['seo'],'images/oa/og.jpg',ld,'''.h{position:relative;overflow:hidden;text-align:center;height:min(92svh,820px);min-height:560px}.h>picture img,.h canvas{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 0}
.h canvas{opacity:0}.viva canvas{opacity:1}.h .w{position:absolute;left:0;right:0;bottom:26px;z-index:2;pointer-events:none}.h .w a,.h .w button{pointer-events:auto}
.h h1{font-size:clamp(min(44px,11.4vw),10.5vw,88px)}.h .d{color:var(--mute);margin:10px auto 0;max-width:26em}.h .bs{justify-content:center;margin-top:20px}
.lu{position:absolute;left:0;top:0;z-index:2;border:0;padding:0;background:none;border-radius:50%;cursor:pointer;-webkit-tap-highlight-color:transparent;will-change:transform}
#l1{touch-action:none;cursor:grab}#l1:active{cursor:grabbing}#l0 svg{width:30%;height:30%;fill:#1a0b07;display:block;margin:auto}.suona #l0 .pl,#l0 .pa{display:none}.suona #l0 .pa{display:block}
.on{position:relative;height:76px;margin-bottom:4px}.t{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;will-change:transform,opacity;text-shadow:0 0 12px #0b0605,0 0 4px #0b0605}.t a{font-size:25px;font-weight:600;line-height:1.2;padding:2px 8px}.t a:hover{color:var(--amber)}.t .s{font-size:19px;font-weight:400;line-height:1.25;padding:7px 10px;color:inherit}.t .s svg{width:.62em;height:.62em;margin-left:.4em;fill:none;stroke:var(--amber);stroke-width:1.3}
.h{touch-action:pan-y;user-select:none;-webkit-user-select:none}.tira{cursor:grabbing}
#ind,#avn{position:absolute;top:-6px;z-index:3;width:48px;height:48px;border:0;background:none;padding:0;cursor:pointer}#ind{left:max(0px,50% - 190px)}#avn{right:max(0px,50% - 190px)}#ind svg,#avn svg{display:block;width:28px;height:28px;margin:auto;fill:none;stroke:var(--amber);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.t .s:before{content:"";flex:none;display:none;width:15px;height:13px;margin-right:9px;background:linear-gradient(var(--amber) 0 0) 0 100%/3px 40% no-repeat,linear-gradient(var(--amber) 0 0) 6px 100%/3px 90% no-repeat,linear-gradient(var(--amber) 0 0) 12px 100%/3px 60% no-repeat}.suona .t .s:before{display:inline-block;animation:eq .9s ease-in-out infinite alternate}
@keyframes eq{0%{background-size:3px 35%,3px 95%,3px 55%}50%{background-size:3px 90%,3px 40%,3px 100%}100%{background-size:3px 55%,3px 75%,3px 30%}}
.r{display:flex;flex-direction:column;align-items:center;margin:4px 0 8px}
#aiuto{display:inline-flex;align-items:center;gap:9px;font:inherit;font-size:17px;white-space:nowrap;min-height:44px;padding:0 20px;border:0;border-radius:22px;background:var(--ink);color:#1a0b07;cursor:pointer;transition:color .4s}#aiuto svg{width:18px;height:18px}#aiuto .pp{fill:currentColor}#aiuto .fr{display:none;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.suona #aiuto{background:none;color:var(--mute);padding:0 8px}.suona #aiuto svg{width:24px;height:24px}.suona #aiuto .pp{display:none}.suona #aiuto .fr{display:block}.suona.demo #aiuto{color:var(--amber)}
#sp{display:flex;align-items:center;font-size:17px;min-height:40px;padding:0 12px;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:5px}
#ind,#avn{transition:opacity .25s}.demo #ind,.demo #avn,.tira #ind,.tira #avn{opacity:0}.h:not(.gia) #sp{visibility:hidden}
#dito{position:absolute;left:0;top:0;z-index:3;width:50px;height:62px;opacity:0;pointer-events:none;transform-origin:42% 15%;overflow:visible;filter:drop-shadow(0 3px 7px rgba(11,6,5,.75))}#dito path{fill:#fff6ee;stroke:#1a0b07;stroke-width:2;stroke-linejoin:round}#dito circle{fill:none;stroke:#1a0b07;stroke-width:2.500;opacity:var(--g,0);transform-box:fill-box;transform-origin:center;transform:scale(calc(1 + var(--g,0)))}
@media (max-height:640px){.h .d{display:none}}@media (prefers-reduced-motion:reduce){.suona .t .s:before{animation:none}}''',f'''<header class="h"><picture><source media="(max-width:719px)" srcset="/images/oa/hero-m.jpg"><img src="/images/oa/hero.jpg" alt=""></picture><canvas aria-hidden="true"></canvas>
<button class="lu" id="l1" type="button" aria-label="Cambia artista"></button><button class="lu" id="l0" type="button" aria-label="Ascolta"><svg class="pl" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 .6v8.8L9.4 5z"/></svg><svg class="pa" viewBox="0 0 10 10" aria-hidden="true"><path d="M1.8 1h2.3v8H1.8zM5.9 1h2.3v8H5.9z"/></svg></button>
<svg id="dito" viewBox="0 0 48 60" aria-hidden="true"><circle cx="20" cy="9" r="8"/><path d="M15.500 10a4.500 4.500 0 0 1 9 0v16l2.200-.3a4 4 0 0 1 4.300 2.300l1.700-.2a4 4 0 0 1 4.200 2.500l.8-.1a4 4 0 0 1 4.500 4V42c0 9-6 15-14 15-7 0-10.500-3-14-9L7 38c-1.500-2.700-.6-5 1.400-6 1.900-.9 3.900-.2 5.100 1.500l2 2.700z"/></svg>
<div class="w"><div class="on"><button id="ind" type="button" aria-label="Brano precedente"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button id="avn" type="button" aria-label="Prossimo brano"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button><div class="t"><a href="/"></a><a class="s" href="https://open.spotify.com/" target="_blank" rel="noopener"><span></span><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.2 7.8 7.6 2.4M3.4 2.2h4.4v4.4"/></svg></a></div><div class="t"><a href="/"></a><a class="s" href="https://open.spotify.com/" target="_blank" rel="noopener"><span></span><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.2 7.8 7.6 2.4M3.4 2.2h4.4v4.4"/></svg></a></div><div class="t"><a href="/"></a><a class="s" href="https://open.spotify.com/" target="_blank" rel="noopener"><span></span><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.2 7.8 7.6 2.4M3.4 2.2h4.4v4.4"/></svg></a></div></div><div class="r"><button id="aiuto" type="button"><svg viewBox="0 0 24 24" aria-hidden="true"><path class="pp" d="M7 4v16l13-8z"/><path class="fr" d="M7 7l-5 5 5 5M17 7l5 5-5 5M2.5 12h19"/></svg><span>Ascolta la musica</span></button><a id="sp" href="https://open.spotify.com/" target="_blank" rel="noopener">Ascolta su Spotify</a></div><h1>opposites attract</h1><p class="d">{e(E['descrizione'])}</p><div class="bs"><a class="b p" href="{E['bandcamp']}">Bandcamp</a><a class="b" href="{E['instagram']}">Instagram</a></div></div></header>
<main><section class="w"><h2>Artisti</h2>{tiles(cards,' l')}</section></main>
{foot(True)}
<script type="application/json" id="brani">{json.dumps(brani,ensure_ascii=False)}</script><script src="/images/oa/luci.js"></script>''')
(R/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{B+p}</loc></url>' for p in ['','oppositesattract/']+[a['slug']+'/' for a in A])+'</urlset>\n')

# sezione in evidenza nella home, tra i segnaposto <!-- OA --> e <!-- /OA -->
sez="""<!-- OA -->
  <a class="oa" href="/oppositesattract/">
    <picture><source media="(max-width:759px)" srcset="images/oa/hero-m.jpg"><img class="oabg" src="images/oa/hero.jpg" alt="" loading="lazy"></picture>
    <span class="oat"><span class="oan">opposites attract</span><span class="oal">label</span><span class="btn light">Apri</span></span>
  </a>
  <!-- /OA -->"""
H=R/'index.html'; s=H.read_text(); H.write_text(re.sub(r'<!-- OA -->.*?<!-- /OA -->',lambda m:sez,s,flags=re.S))

# Versione autonoma dell'etichetta (etichetta alla radice, artisti sotto):  python3 _oa/build.py CARTELLA https://indirizzo/
import sys, shutil
if len(sys.argv)==3:
    O=pathlib.Path(sys.argv[1]); N=sys.argv[2]; O.mkdir(parents=True,exist_ok=True); usate=set()
    for p in ['oppositesattract']+[a['slug'] for a in A]:
        h=(R/p/'index.html').read_text()
        h=h.replace('href="/"','href="@@"').replace('href="/oppositesattract/"','href="/"').replace('"founder": {"@type": "Person", "name": "Valentino Orciuolo", "url": "'+B+'"}','"founder": {"@type": "Person", "name": "Valentino Orciuolo", "url": "@@"}')
        h=h.replace(B+'oppositesattract/',N).replace(B+'oppositesattract',N).replace(B,N).replace('@@',B)
        usate|=set(re.findall(r'(?<=/)images/[\w./-]+',h))
        f=O/('' if p=='oppositesattract' else p)/'index.html'; f.parent.mkdir(exist_ok=True); f.write_text(h)
    for i in usate|{'images/oa/outfit.woff2'}:
        (O/i).parent.mkdir(parents=True,exist_ok=True); shutil.copy(R/i,O/i)
    (O/'.nojekyll').write_text('')
    (O/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {N}sitemap.xml\n')
    (O/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{N+p}</loc></url>' for p in ['']+[a['slug']+'/' for a in A])+'</urlset>\n')
