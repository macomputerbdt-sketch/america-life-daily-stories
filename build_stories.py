#!/usr/bin/env python3
"""Stories generator (Version 9: Submit Story, separate Supabase; all languages) — separate Stories sitemap + language URLs
+ per-story indexable pages.

RERUN STEP (after adding a story to site/stories/data.js):
    python3 ~/workspace/america-life-daily/build_stories.py
then snapshot-push ONLY the changed stories/* files it lists.

Rules baked in: newspaper files are never touched; the frozen language
module (stories/ald-stories-translate.js/.css) is never edited — language
pages preset localStorage 'ald-stories-lang' with a tiny inline script
before the module loads, so translation happens inside Stories.
"""
import html, json, re, subprocess, sys, urllib.parse
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path.home() / "workspace/america-life-daily"
STORIES = BASE / "site/stories"
SITE = "https://americalifedaily.online"
TODAY = datetime.now(ZoneInfo("Asia/Riyadh")).strftime("%Y-%m-%d")
VERSION = "9.19"

# Hand-translated overrides for original languages. Full list parsed from
# stories/ald-stories-translate.js LANGS (single source of truth, no drift).
OVERRIDE_TUPLES = [
 ("bn","bn","বাংলা","গল্প ও বিশ্ব ইতিহাস — America Life Daily",
  "হৃদয় ছোঁয়া গল্প আর বিশ্ব ইতিহাসের মহান ঘটনা, এক শান্ত জায়গায় — খবর থেকে আলাদা। পড়ুন, খুঁজুন, শুনুন আর প্রিয় গল্প সেভ করুন।",False),
 ("ar","ar","العربية","قصص وتاريخ العالم — America Life Daily",
  "قصص مؤثرة وأحداث عظيمة من تاريخ العالم في مكان هادئ واحد، بعيدًا عن الأخبار. اقرأ وابحث واستمع واحفظ قصصك المفضلة.",True),
 ("hi","hi","हिन्दी","कहानियाँ और विश्व इतिहास — America Life Daily",
  "दिल छू लेने वाली कहानियाँ और विश्व इतिहास की महान घटनाएँ, एक शांत जगह पर — समाचारों से अलग। पढ़ें, खोजें, सुनें और अपनी पसंदीदा कहानियाँ सहेजें।",False),
 ("ur","ur","اردو","کہانیاں اور عالمی تاریخ — America Life Daily",
  "دل کو چھو لینے والی کہانیاں اور عالمی تاریخ کے عظیم واقعات، ایک پُرسکون جگہ پر — خبروں سے الگ۔ پڑھیں، تلاش کریں، سنیں اور اپنی پسندیدہ کہانیاں محفوظ کریں۔",True),
 ("es","es","Español","Cuentos e historia del mundo — America Life Daily",
  "Cuentos conmovedores y grandes acontecimientos de la historia del mundo, en un lugar tranquilo, separado de las noticias. Lee, busca, escucha y guarda tus favoritos.",False),
 ("fr","fr","Français","Histoires et histoire du monde — America Life Daily",
  "Des histoires touchantes et de grands événements de l'histoire du monde, dans un lieu calme, à l'écart des actualités. Lisez, recherchez, écoutez et gardez vos favoris.",False),
 ("de","de","Deutsch","Geschichten und Weltgeschichte — America Life Daily",
  "Herzergreifende Geschichten und große Ereignisse der Weltgeschichte an einem ruhigen Ort – getrennt von den Nachrichten. Lesen, suchen, hören und Favoriten speichern.",False),
 ("pt","pt","Português","Histórias e história do mundo — America Life Daily",
  "Histórias emocionantes e grandes acontecimentos da história do mundo, num lugar calmo, separado das notícias. Leia, pesquise, ouça e guarde os seus favoritos.",False),
 ("ru","ru","Русский","Рассказы и всемирная история — America Life Daily",
  "Трогательные рассказы и великие события всемирной истории в одном спокойном месте, отдельно от новостей. Читайте, ищите, слушайте и сохраняйте любимое.",False),
 ("ja","ja","日本語","物語と世界史 — America Life Daily",
  "心温まる物語と世界史の大きな出来事を、ニュースとは別の静かな場所で。読んで、探して、聞いて、お気に入りを保存できます。",False),
 ("ko","ko","한국어","이야기와 세계사 — America Life Daily",
  "마음을 울리는 이야기와 세계사의 위대한 사건들을 뉴스와 분리된 조용한 공간에서 만나세요. 읽고, 검색하고, 듣고, 즐겨찾기를 저장하세요.",False),
 ("tr","tr","Türkçe","Hikâyeler ve Dünya Tarihi — America Life Daily",
  "Yürek ısıtan hikâyeler ve dünya tarihinin büyük olayları, haberlerden ayrı sakin bir yerde. Okuyun, arayın, dinleyin ve favorilerinizi kaydedin.",False),
 ("id","id","Bahasa Indonesia","Cerita dan Sejarah Dunia — America Life Daily",
  "Cerita yang menyentuh hati dan peristiwa besar sejarah dunia, di satu tempat yang tenang — terpisah dari berita. Baca, cari, dengarkan, dan simpan favorit Anda.",False),
 ("zh-CN","zh-cn","中文","故事与世界历史 — America Life Daily",
  "感人的故事与世界历史上的重大事件，在一个宁静的地方，与新闻分开。阅读、搜索、聆听并保存您喜欢的故事。",False),
]

RTL_CODES = {"ar","ur","fa","ps","sd","ug","iw","yi","dv","ckb"}
POPULAR_SEGS = ["bn","ar","hi","ur","es","fr","de","ru","ja","ko","tr","id","zh-cn"]
OVERRIDES = {t[0]:(t[2],t[3],t[4]) for t in OVERRIDE_TUPLES}

def module_langs():
    js=(STORIES/"ald-stories-translate.js").read_text(encoding="utf-8")
    block=re.search(r"var LANGS=\[(.*?)\];",js,re.S).group(1)
    return re.findall(r"\['([^']+)','([^']+)'\]",block)

def native_names(codes):
    js=("const codes=JSON.parse(process.argv[1]);const out={};"
        "for(const c of codes){try{const n=new Intl.DisplayNames([c],{type:'language'}).of(c);"
        "out[c]=(n&&n.toLowerCase()!==c.toLowerCase())?n:null;}catch(e){out[c]=null;}}"
        "console.log(JSON.stringify(out))")
    out=subprocess.run(["node","-e",js,json.dumps(codes)],
                       capture_output=True,text=True,check=True)
    return json.loads(out.stdout)

def build_langs():
    pairs=module_langs()
    natives=native_names([c for c,_ in pairs])
    langs=[]
    for code,english in pairs:
        if code=="en": continue
        seg=code.lower()
        native=natives.get(code) or english
        if code in OVERRIDES:
            name,title,desc=OVERRIDES[code]
        else:
            name=native
            title="%s \u2014 Stories & World History | America Life Daily"%native
            desc=("Heart-touching stories and great events from world history "
                  "in %s (%s), in one calm place \u2014 separate from the news. "
                  "Read, search, listen and save your favourites."%(english,native))
        langs.append((code,seg,name,title,desc,code in RTL_CODES))
    return langs

LANGS = build_langs()

def load_items():
    js = ("global.window={};require('fs').readFileSync(process.argv[1],'utf8');"
          "eval(require('fs').readFileSync(process.argv[1],'utf8'));"
          "console.log(JSON.stringify(window.ALD_STORIES))")
    out = subprocess.run(["node","-e",js,str(STORIES/"data.js")],
                         capture_output=True,text=True,check=True)
    return json.loads(out.stdout)

def esc(s): return html.escape(s,quote=True)

def hreflang_block():
    lines=['<link rel="alternate" hreflang="en" href="%s/stories/">'%SITE]
    for code,seg,*_ in LANGS:
        lines.append('<link rel="alternate" hreflang="%s" href="%s/stories/%s/">'%(code,SITE,seg))
    lines.append('<link rel="alternate" hreflang="x-default" href="%s/stories/">'%SITE)
    lines.append('<link rel="sitemap" type="application/xml" href="/stories/sitemap.xml">')
    return "\n".join(lines)

def all_stories_section(items):
    lis="\n".join(
      '      <li><a href="/stories/%s.html">%s</a> <span>%s</span></li>'
      %(it["slug"],esc(it["title"]),esc(it["when"])) for it in items)
    by_seg={seg:(code,name) for code,seg,name,*_ in LANGS}
    langs=" · ".join('<a href="/stories/%s/" hreflang="%s">%s</a>'%(seg,by_seg[seg][0],esc(by_seg[seg][1]))
                      for seg in POPULAR_SEGS)
    return ("""<!--ALD-ALL-STORIES-START-->
  <section class="allstories" aria-label="All stories">
    <h2>All Stories &amp; History</h2>
    <ul>
%s
    </ul>
    <p class="langlinks">🌐 %s</p>
  </section>
<!--ALD-ALL-STORIES-END-->"""%(lis,langs))

def prepare_shell(items):
    """Update main index.html to current Version + hreflang + all-stories list.
    Idempotent. Returns shell text (also the language-page template)."""
    p=STORIES/"index.html"; s=p.read_text(encoding="utf-8")
    s=re.sub(r"STORIES — VERSION [\d.]+","STORIES — VERSION %s"%VERSION,s)
    s=re.sub(r"Stories · Version [\d.]+","Stories · Version %s"%VERSION,s)
    s=re.sub(r'/stories/stories\.css\?v=[\d.]+','/stories/stories.css?v=%s'%VERSION,s)
    s=re.sub(r'/stories/stories\.js\?v=[\d.]+','/stories/stories.js?v=%s'%VERSION,s)
    s=re.sub(r'/stories/data\.js\?v=[\d.]+','/stories/data.js?v=%s'%VERSION,s)
    s=re.sub(r'/stories/ald-stories-translate\.css\?v=[\d.]+','/stories/ald-stories-translate.css?v=%s'%VERSION,s)
    s=re.sub(r'/stories/ald-stories-translate\.js\?v=[\d.]+','/stories/ald-stories-translate.js?v=%s'%VERSION,s)
    # hreflang + sitemap link: replace previous block or insert before </head>
    s=re.sub(r'(<link rel="alternate" hreflang=.*?\n)+<link rel="sitemap"[^>]*>\n?','',s,flags=re.S)
    s=s.replace("</head>",hreflang_block()+"\n</head>",1)
    s=re.sub(r"\?v=9\.16","?v=%s"%VERSION,s)
    section=all_stories_section(items)
    if "<!--ALD-ALL-STORIES-START-->" in s:
        s=re.sub(r"<!--ALD-ALL-STORIES-START-->.*?<!--ALD-ALL-STORIES-END-->",
                 lambda m:section,s,flags=re.S)
    else:
        s=s.replace("</main>",section+"\n</main>",1)
    p.write_text(s,encoding="utf-8")
    return s

def language_page(shell,lang):
    code,seg,name,title,desc,rtl=lang
    url="%s/stories/%s/"%(SITE,seg)
    s=shell
    s=s.replace('<html lang="en">','<html lang="%s"%s>'%(code,' dir="rtl"' if rtl else ''),1)
    s=re.sub(r"<title>.*?</title>","<title>%s</title>"%esc(title),s,count=1)
    s=re.sub(r'(<meta name="description" content=")[^"]*(")',
             lambda m:m.group(1)+esc(desc)+m.group(2),s,count=1)
    s=re.sub(r'(<link rel="canonical" href=")[^"]*(")',
             lambda m:m.group(1)+url+m.group(2),s,count=1)
    s=re.sub(r'(<meta property="og:title" content=")[^"]*(")',
             lambda m:m.group(1)+esc(title)+m.group(2),s,count=1)
    s=re.sub(r'(<meta property="og:description" content=")[^"]*(")',
             lambda m:m.group(1)+esc(desc)+m.group(2),s,count=1)
    s=re.sub(r'(<meta property="og:url" content=")[^"]*(")',
             lambda m:m.group(1)+url+m.group(2),s,count=1)
    ld={"@context":"https://schema.org","@type":"CollectionPage","name":title,
        "url":url,"description":desc,"inLanguage":code,
        "isPartOf":{"@type":"WebSite","name":"America Life Daily","url":SITE+"/"}}
    s=re.sub(r'<script type="application/ld\+json">.*?</script>',
             '<script type="application/ld+json">%s</script>'
             %json.dumps(ld,ensure_ascii=False),s,count=1,flags=re.S)
    # Preset the frozen module's saved language BEFORE it loads (module
    # itself is not edited). Inline in head, runs before deferred scripts.
    preset=("<script>try{localStorage.setItem('ald-stories-lang','%s');}"
            "catch(e){}</script>\n"%code)
    s=s.replace('<meta name="viewport"',preset+'<meta name="viewport"',1)
    d=STORIES/seg; d.mkdir(exist_ok=True)
    (d/"index.html").write_text(s,encoding="utf-8")
    return "stories/%s/index.html"%seg

THEME_SCRIPT=re.compile(r"<script>\(function\(\)\{try\{var pref=localStorage.*?</script>",re.S)

def story_page(shell,it,items):
    url="%s/stories/%s.html"%(SITE,it["slug"])
    title="%s — Stories, America Life Daily"%it["title"]
    def fig(src,alt,caption,credit):
        return ('    <figure class="ph"><img src="/stories/%s" alt="%s" width="800" height="450"'
                ' loading="lazy" decoding="async"><figcaption><span>%s</span>'
                '<small class="notranslate" translate="no">📷 %s</small></figcaption></figure>'
                %(esc(src),esc(alt or ""),esc(caption or ""),esc(credit or "")))
    main_fig=fig(it["image"],it.get("imageAlt"),it.get("imageCaption"),it.get("imageCredit")) if it.get("image") else ""
    parts=it["body"].split("\n\n"); blocks=[]
    for i,par in enumerate(parts):
        blocks.append("    <p>%s</p>"%esc(par))
        for e in it.get("extraImages") or []:
            if (e.get("after") or 1)==i+1:
                blocks.append(fig(e["image"],e.get("alt"),e.get("caption"),e.get("credit")))
    paras="\n".join(blocks)
    og_image=it.get("ogImage") or ""
    share_text=urllib.parse.quote(it["title"]+" — America Life Daily Stories")
    share_url=urllib.parse.quote(url)
    related=[x for x in items if x["slug"]!=it["slug"]
             and x["category"]==it["category"]][:4]
    if len(related)<4:
        related+= [x for x in items if x not in related and x["slug"]!=it["slug"]
                   and x["type"]==it["type"]][:4-len(related)]
    rel="\n".join('      <li><a href="/stories/%s.html">%s</a> <span>%s</span></li>'
                  %(x["slug"],esc(x["title"]),esc(x["when"])) for x in related)
    ld={"@context":"https://schema.org","@type":"Article",
        "headline":it["title"],"description":it["summary"],"url":url,
        "inLanguage":"en","articleSection":it["category"],
        "isPartOf":{"@type":"CollectionPage","name":"Stories — America Life Daily",
                    "url":SITE+"/stories/"},
        "author":{"@type":"Organization","name":it.get("author") or "America Life Daily Stories"},"publisher":{"@type":"Organization","name":"America Life Daily","url":SITE+"/"}}
    if it.get("md") and it.get("year",0)>0:
        m,d=it["md"].split("-")
        ld["datePublished"]="%04d-%02d-%02d"%(it["year"],int(m),int(d))
    theme=THEME_SCRIPT.search(shell)
    tag="🏛️ World History" if it["type"]=="history" else "📖 Story"
    page=f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="index,follow">
<title>{esc(title)}</title>
<meta name="description" content="{esc(it['summary'])}">
<link rel="canonical" href="{url}">
<link rel="sitemap" type="application/xml" href="/stories/sitemap.xml">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(it['title'])}">
<meta property="og:description" content="{esc(it['summary'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{esc(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="675">
<meta property="og:image:alt" content="{esc(it.get('imageAlt') or it['title'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(it['title'])}">
<meta name="twitter:description" content="{esc(it['summary'])}">
<meta name="twitter:image" content="{esc(og_image)}">
<link rel="manifest" href="/manifest.webmanifest">
{theme.group(0) if theme else ''}
<link rel="stylesheet" href="/stories/stories.css?v={VERSION}">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
</head><body>
<header class="top">
  <nav class="bar" aria-label="Sections">
    <span class="logo" aria-hidden="true"><span>A</span><span class="l">L</span><span>D</span></span>
    <a href="/" data-ald-news="1">📰 News</a>
    <a href="/stories/">📖 Stories</a>
  </nav>
</header>
<main>
  <article class="storypage">
    <span class="tag">{tag} · {esc(it['category'])}</span>
    <div class="when">{esc(it['when'])}{" · by "+esc(it["author"]) if it.get("author") else ""}</div>
    <h1>{esc(it['title'])}</h1>
    <p class="lede">{esc(it['summary'])}</p>
{main_fig}
    <div class="ornament" aria-hidden="true"><span></span>❦<span></span></div>
{paras}
    <div class="ald-share ald-share-end notranslate" translate="no" aria-label="Share this story">
      <a class="ald-share-wa" title="WhatsApp" aria-label="WhatsApp" target="_blank" rel="noopener" href="https://wa.me/?text={share_text}%20{share_url}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 1 1 8.38 4.63m0-21.79C5.5.0.16 5.34.16 11.9c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.9 11.9 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.9 0-3.18-1.24-6.16-3.48-8.41A11.82 11.82 0 0 0 12.04 0"/></svg></a>
      <a class="ald-share-fb" title="Facebook" aria-label="Facebook" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={share_url}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.09 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.51c-1.49 0-1.96.93-1.96 1.89v2.26h3.33l-.53 3.49h-2.8V24C19.61 23.09 24 18.1 24 12.07"/></svg></a>
      <a class="ald-share-x" title="X" aria-label="X" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text={share_text}&amp;url={share_url}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.41l-5.8-7.58-6.64 7.58H.47l8.6-9.83L0 1.15h7.59l5.24 6.93zm-1.29 19.5h2.04L6.49 3.24H4.3z"/></svg></a>
      <a class="ald-share-tg" title="Telegram" aria-label="Telegram" target="_blank" rel="noopener" href="https://t.me/share/url?url={share_url}&amp;text={share_text}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M11.94 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m4.9 6.93-1.64 7.72c-.12.55-.46.68-.93.42l-2.57-1.89-1.24 1.19c-.14.14-.25.25-.52.25l.19-2.66 4.84-4.37c.21-.19-.05-.29-.33-.1l-5.98 3.76-2.58-.8c-.56-.18-.57-.56.12-.83l10.07-3.88c.47-.17.87.1.72.83"/></svg></a>
      <button type="button" class="ald-share-copy" title="Copy link" aria-label="Copy link" onclick="navigator.clipboard&&navigator.clipboard.writeText(location.href)"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button>
    </div>
    <p class="appread"><a href="/stories/?story={it['slug']}">📖 Read in the Stories app</a></p>
  </article>
  <section class="allstories" aria-label="Related stories">
    <h2>More like this</h2>
    <ul>
{rel}
    </ul>
  </section>
</main>
<footer>
  <p><a class="backnews" href="/stories/">📖 All Stories</a> · <a class="backnews" href="/" data-ald-news="1">📰 Back to News</a></p>
  <p>America Life Daily — Stories · Version {VERSION}</p>
</footer>
<script>
(function(){{var box=document.createElement('div');box.className='ald-stories-lightbox';
box.setAttribute('role','dialog');box.setAttribute('aria-label','Enlarged photo. Tap or scroll to close.');
box.innerHTML='<img alt=""><figcaption></figcaption>';document.body.appendChild(box);
var at=0;function close(){{box.classList.remove('open');}}
box.addEventListener('click',function(){{if(Date.now()-at>250)close();}});
document.querySelectorAll('.storypage .ph img').forEach(function(img){{
  img.title='Tap to enlarge';
  img.addEventListener('click',function(){{var big=box.querySelector('img');
    big.src=img.currentSrc||img.src;big.alt=img.alt||'';
    var cap=img.closest('.ph').querySelector('figcaption');
    box.querySelector('figcaption').textContent=cap?cap.textContent.trim():(img.alt||'');
    at=Date.now();box.classList.add('open');}});}});
addEventListener('scroll',close,{{passive:true}});
addEventListener('wheel',function(e){{if(e.deltaY>0)close();}},{{passive:true}});
addEventListener('touchmove',close,{{passive:true}});
addEventListener('keydown',function(e){{if(e.key==='Escape')close();}});
}})();
</script>
</body></html>
"""
    (STORIES/("%s.html"%it["slug"])).write_text(page,encoding="utf-8")
    return "stories/%s.html"%it["slug"]

def sitemap(items):
    urls=[(SITE+"/stories/","daily","1.0")]
    urls+=[("%s/stories/%s/"%(SITE,seg),"daily","0.9") for _,seg,*_ in LANGS]
    urls+=[("%s/stories/%s.html"%(SITE,it["slug"]),"monthly","0.8") for it in items]
    urls+=[(SITE+"/stories/"+p,"monthly","0.5") for p in ("privacy.html","contact.html","support.html")]
    body="\n".join(
      "  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>%s</changefreq>"
      "<priority>%s</priority></url>"%(u,TODAY,cf,pr) for u,cf,pr in urls)
    xml=('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
         +body+"\n</urlset>\n")
    (STORIES/"sitemap.xml").write_text(xml,encoding="utf-8")
    return len(urls)

CSS_ADD="""
/* Stories Version 5: all-stories list + static story pages (SEO). */
.allstories{max-width:860px;margin:28px auto 8px;padding:0 16px}
.allstories h2{font-family:Georgia,serif;text-align:center}
.allstories ul{list-style:none;padding:0;display:grid;gap:8px}
@media(min-width:700px){.allstories ul{grid-template-columns:1fr 1fr}}
.allstories li{background:var(--card,#fff8ea);border:1px solid var(--line,#e3d3ae);border-radius:12px;padding:10px 14px}
.allstories li span{display:block;font-size:.82em;opacity:.75}
.allstories .langlinks{text-align:center;line-height:2}
.storypage{max-width:760px;margin:0 auto;padding:24px 18px 8px}
.storypage h1{font-family:Georgia,serif;line-height:1.15}
.storypage .lede{font-size:1.12em;line-height:1.6}
.storypage p{line-height:1.75}
.storypage .appread{text-align:center;margin:26px 0 6px}
.storypage .appread a{font-weight:700}
"""

def ensure_css():
    p=STORIES/"stories.css"; s=p.read_text(encoding="utf-8")
    if "Stories Version 5: all-stories" not in s:
        p.write_text(s.rstrip()+"\n"+CSS_ADD,encoding="utf-8")
        return True
    return False

def main():
    items=load_items()
    slugs=[it["slug"] for it in items]
    assert len(slugs)==len(set(slugs)), "duplicate slugs"
    shell=prepare_shell(items)
    changed=["stories/index.html"]
    if ensure_css(): changed.append("stories/stories.css")
    for lang in LANGS: changed.append(language_page(shell,lang))
    for it in items: changed.append(story_page(shell,it,items))
    n=sitemap(items); changed.append("stories/sitemap.xml")
    print("items=%d sitemap_urls=%d files=%d"%(len(items),n,len(changed)))
    for c in changed: print(c)

if __name__=="__main__":
    main()
