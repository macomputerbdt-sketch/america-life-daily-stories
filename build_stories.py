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
VERSION = "9.91.24"

# 9.91.24 AUTO-REPAIR DUTY (decimal, Tanvir: robot auto-fix both sites): Stories Staff safely auto-fixes inside scope (minute review retry, duplicate, photo+credit+source or Hold, broken link/button/photo/share detection + safe re-check, site-light, hourly share skip/cooldown); never delete old stories, guess-approve, spam, reveal secrets, change code/Admin/language/newspaper; code breakage reported in Admin health for Mohammad. Shared learning both Staff, data/Admin separate.
# 9.91.23 SITE-LIGHT ROBOT (decimal, Tanvir: robot keep site light): merged into existing Stories Robot — daily run checks weight (photos <=100KB whole uncropped, core page/CSS/JS/data light, duplicate/unused heavy files, SW core small, lazy/cache-on-view images, no heavy libraries), compress/replace heavy photos keeping credit, NEVER delete old stories/history; storage_guard below reports core sizes + duplicate/unused images (warn only). Shared learning both robots; newspaper files untouched from Stories tab.
# 9.91.22 SUBMIT PHOTO BOX (decimal, Tanvir screenshot): photo field stacked — label own line, full-width dashed box (block, padding), helper BELOW box, no overlap; locked in submit.css + markup normalised below.
# 9.91.21 FULL PHOTO LIGHTBOX (decimal, Tanvir Al-Khwarizmi screenshot): stored photo = WHOLE uncropped original aspect (never crop to 800x450); card/reader 16:9 is CSS display crop only; lightbox contain full-screen shows whole photo. LOCKED for all/future robot stories; storage_guard warns on 800x450.
# 9.91.20 (other tab) preserved; generator version was lagging at 9.91.19.
# 9.91.19 SHARE COUNTERS (decimal, Tanvir): Admin Share Log counters shared today / this month / lifetime (Asia/Riyadh), server counts in ald_stories_share_list + client fallback from rows so counters work before SQL re-run.
# 9.91.18 ADMIN SHARE LOG (decimal, Tanvir): Admin owner-only Share Log folder shows where robot shared/skipped (Supabase stories_share_log, stories-share-log-setup.sql), one-click Delete all share data owner-only with confirm; hourly cron also inserts each run via ald_stories_share_add. Review admins cannot see/delete.
# 9.91.17 HOURLY SAFE SHARE (decimal, Tanvir: robot share site every hour): hourly job checks for ONE new safe legitimate place, max 1 share/hour, per-place cooldown/no repeats, skip+log if no safe place (never spam to fill the hour); robot.js+queue+cron stories-share-hourly.
# 9.91.16 SHARE ONE LINE (decimal, Tanvir screenshot Copy wrapped): EVERY .ald-share bar nowrap one line, overflow-x auto sideways scroll if needed, centred when fits, scrollbar hidden — LOCKED, never flex-wrap:wrap again.
# 9.91.15 SAVE RELIABLE (decimal, Tanvir: Save beside share sometimes did not save): NO full grid/featured re-render on tap (rebuilt tapped button + scroll jump + re-translate looked like failure), sync every Save in place, toast inside open reader dialog (was hidden behind modal), 40px tap + svg pointer-events none, unmistakable saved state (navy/gold/check), double-tap guard, verified localStorage write + cookie backup + memory fallback, storage-event sync; per-story page same + visible toast. LOCKED.
# 9.91.14 STORY PAGE TOP BAR = HOME (decimal, Tanvir screenshot Marie Curie): per-story pages show ALL home buttons (brightness/logo/News/Stories/Search/Saved/Categories/globe+bell) in ONE scrollable row, locked — never hide/wrap a button; ald-stories-topbar.js wires story pages.
# 9.91.13 ENLARGED PHOTO TRULY FULL SCREEN (decimal, Tanvir): lightbox photo width:100vw height:100dvh object-fit:contain, zero padding — biggest possible without crop.
# 9.91.12 MORE LIKE THIS PHOTOS (decimal, Tanvir screenshot): per-story page related rows now small photo left + title/date right (was text only); reader related already had photo.
# 9.91.11 SAVE+SHARE ALL (decimal): Save/share on featured/mini/small/card/reader-top/reader-end/story pages all show+work, state syncs everywhere + toast, native-share fallback copy.
# 9.91.10 SHARE BUTTONS BOTTOM (decimal): complete 7-button share bar (Share/WhatsApp/Facebook/X/Telegram/Save/Copy) at bottom of EVERY story — reader + all per-story pages; native share + copy fallback + save toggle wired, visible all modes.
# 9.91.9 CONTRAST LOCK + FULL PHOTO (decimal, Tanvir Ibn Sina screenshot): lightbox fully opaque (was translucent, reader text ghosted black-on-dark), enlarged photo contain-fit whole screen never cropped; final !important paired bg+text for dark/light/sepia/night reader+storypage — LOCKED, never remove.
# 9.91.8 SIGN-IN PERSIST STRONGER (decimal, Tanvir still asked each update): domain cookie (www/non-www), IndexedDB 4th store, full marker check before card, close rests 30d / timeout rests 7d persisted.
# 9.91.7 READER ICONS ONLY (decimal, Tanvir): Listen/A-/A+/Eye-Night/Save/Share icon-only one line, no text labels; aria-labels kept.
# 9.91.6 GLOBE ALIGNMENT (decimal, Tanvir): 🌐 top aligned same height as left brightness button; position-only override in stories.css (.top>.ald-lang specificity beats frozen translate.css loaded after), language module untouched.
# 9.91.5 FOOTER POPUPS IN PLACE (decimal): ALL footer buttons (Categories/Islamic/Saved/About panel, Search/Submit popup) open in place, no jump/scroll.
# 9.91.4 READER FULL PAGE (decimal): reader dialog full viewport width/height, smooth scroll up/down.
# 9.91.3 PHOTO ENLARGE (decimal): lightbox own modal dialog above reader; tap/scroll closes.
# 9.91.2 SIGN-IN REMEMBERED (Tanvir, decimal): Google sign-in flag in localStorage+cookie+preserved cache marker; SW update never asks again, shared both sites.
# 9.91.1 RENAME: Sepia button label -> Eye Comfort (decimal, small change).
# 9.91 CONTRAST: story/button text clear dark/light/sepia/night (comfort modes force own colours).
# 9.89 SMALL SUBMIT ICON (Tanvir correction): big home Submit removed; small \u270e icon like News fab, hides on scroll down, shows on scroll up. Footer/sidebar kept.
# 9.88 REMOVE HOME SUBMIT BUTTON (Tanvir): no Submit Your Story button on Stories home hero area; footer + sidebar submit kept, open dialog directly.
# 9.87 SAFE SHARING (Tanvir): Stories Robot shares the Stories site daily ONLY in safe legitimate story/history places where sharing is welcome — never spam, never personal info. Shared learning both robots.
# 9.86 STORAGE LIGHT (Tanvir): photos <=100KB, data light, ALL old history
# kept forever — never delete old stories to save space. Stories stay LONG;
# only the file is light (small photos, plain text data, gzip on Pages).
def storage_guard():
    imgs=list((STORIES/"images").glob("*.*"))
    over=[f.name for f in imgs if f.is_file() and f.stat().st_size>100*1024]
    total=sum(f.stat().st_size for f in imgs if f.is_file())
    data=(STORIES/"data.js").stat().st_size
    print(f"storage: {len(imgs)} photos {total//1024}KB, data.js {data//1024}KB, over100KB={over or 'none'}")
    if over: print("WARNING photos over 100KB, compress before publish:",over)
    # 9.91.23 SITE-LIGHT guard (warn only, NEVER auto-delete old stories/history):
    try:
        import hashlib as _hl
        core={n:(STORIES/n).stat().st_size//1024 for n in
              ("index.html","stories.css","stories.js","data.js","sw.js") if (STORIES/n).exists()}
        print("site-light core KB:",core,"total",sum(core.values()),"KB")
        if sum(core.values())>400: print("WARNING core files heavy (>400KB) — robot: trim, no heavy libraries")
        seen={}; dup=[]
        for f in imgs:
            if f.is_file():
                h=_hl.md5(f.read_bytes()).hexdigest()
                if h in seen: dup.append(f.name+"="+seen[h])
                else: seen[h]=f.name
        if dup: print("WARNING duplicate image files (robot: reuse one, remove only true duplicate file):",dup)
        refs=""
        for n in ("data.js","index.html","stories.js"):
            if (STORIES/n).exists(): refs+=(STORIES/n).read_text(errors="ignore")
        unused=[f.name for f in imgs if f.is_file() and f.name not in refs and f.name!="CREDITS.md"]
        if unused: print("site-light unused images (check before removing; never delete story/history):",unused)
    except Exception as e: print("site-light guard note:",e)
    # 9.91.21: warn if a stored photo was cropped to 800x450 (lightbox cannot restore cropped parts)
    try:
        import base64 as _b64
        cropped=[]
        for f in imgs:
            if f.suffix==".svg":
                m=re.search(r'width="(\d+)" height="(\d+)"',f.read_text(errors="ignore")[:300])
                if m and (m.group(1),m.group(2))==("800","450"): cropped.append(f.name)
        if cropped: print("WARNING cropped 800x450 photos (store WHOLE original instead):",cropped)
    except Exception: pass
storage_guard()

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
      '      <li><a class="rowlink" href="/stories/%s.html">%s<span class="rowtext"><b>%s</b><span>%s</span></span></a></li>'
      %(it["slug"],
        ('<img class="rowphoto" src="/stories/%s" alt="" loading="lazy">'%esc(it["image"])) if it.get("image") else '',
        esc(it["title"]),esc(it["when"])) for it in items)
    return ("""<!--ALD-ALL-STORIES-START-->
  <section class="allstories" aria-label="All stories">
    <h2>All Stories &amp; History</h2>
    <ul>
%s
    </ul>
  </section>
<!--ALD-ALL-STORIES-END-->"""%lis)

def langlinks_block():
    # 9.35: translate/language options at very bottom of footer,
    # below Donate/Privacy/Contact/Support and the version line.
    by_seg={seg:(code,name) for code,seg,name,*_ in LANGS}
    langs=" · ".join('<a href="/stories/%s/" hreflang="%s">%s</a>'%(seg,by_seg[seg][0],esc(by_seg[seg][1]))
                      for seg in POPULAR_SEGS)
    return '<p class="langlinks">🌐 %s</p>'%langs

def footlinks_block():
    # 9.40: useful small footer links (Tanvir), above version; langlinks stay very bottom, small.
    return ('<nav class="footlinks" aria-label="Stories links">'
      '<button type="button" data-foot="categories">☰ Categories</button>'
      '<button type="button" data-foot="islamic">🕌 Islamic Corner</button>'
      '<button type="button" data-foot="submit">✍️ Submit Story</button>'
      '<button type="button" data-foot="saved">🔖 Saved</button>'
      '<button type="button" data-foot="search">🔍 Search</button>'
      '<a href="#about">ℹ️ About</a></nav>')

def prepare_shell(items):
    """Update main index.html to current Version + hreflang + all-stories list.
    Idempotent. Returns shell text (also the language-page template)."""
    p=STORIES/"index.html"; s=p.read_text(encoding="utf-8")
    # 9.39: version only in footer, never top hero badge (Tanvir)
    s=re.sub(r"\s*<span class=\"badge\">STORIES — VERSION [\d.]+</span>","",s)
    s=re.sub(r"Stories · Version [\d.]+","Stories · Version %s"%VERSION,s)
    # 9.88: remove home Submit Your Story button (footer/sidebar kept)
    s=re.sub(r'\s*<div class="submit-wrap">.*?</div>','',s,flags=re.S)
    # 9.49: consistent browser tab/title + PWA name (Tanvir)
    s=re.sub(r"<title>.*?</title>","<title>America Life Daily — Stories</title>",s,count=1)
    s=re.sub(r'(<meta property="og:title" content=")[^"]*(")',r"\g<1>America Life Daily — Stories\g<2>",s,count=1)
    s=s.replace('"name":"Stories — America Life Daily"','"name":"America Life Daily — Stories"')
    s=s.replace('<link rel="manifest" href="/manifest.webmanifest">','<link rel="manifest" href="/stories/manifest.webmanifest">')
    if 'name="application-name"' not in s:
        s=s.replace('<link rel="manifest" href="/stories/manifest.webmanifest">',
          '<meta name="application-name" content="America Life Daily — Stories">\n'
          '<meta name="apple-mobile-web-app-title" content="ALD Stories">\n'
          '<meta property="og:site_name" content="America Life Daily — Stories">\n'
          '<meta name="twitter:title" content="America Life Daily — Stories">\n'
          '<link rel="manifest" href="/stories/manifest.webmanifest">',1)
    s=re.sub(r'/stories/stories\.css\?v=[\d.]+','/stories/stories.css?v=%s'%VERSION,s)
    s=re.sub(r'/stories/submit\.css\?v=[\d.]+','/stories/submit.css?v=%s'%VERSION,s)
    # 9.91.22: helper text below dashed photo box, never inside/overlapping
    s=s.replace('<img id="ss-preview" alt="Your photo preview" hidden></span></label>',
                '<img id="ss-preview" alt="Your photo preview" hidden></span></label>')
    s=re.sub(r'/stories/stories\.js\?v=[\d.]+','/stories/stories.js?v=%s'%VERSION,s)
    s=re.sub(r'/stories/data\.js\?v=[\d.]+','/stories/data.js?v=%s'%VERSION,s)
    s=re.sub(r'/stories/ald-stories-translate\.css\?v=[\d.]+','/stories/ald-stories-translate.css?v=%s'%VERSION,s)
    s=re.sub(r'/stories/ald-stories-translate\.js\?v=[\d.]+','/stories/ald-stories-translate.js?v=%s'%VERSION,s)
    # 9.56: language sync with News (separate script, module frozen)
    s=re.sub(r'\s*<script src="/stories/ald-stories-lang-sync\.js[^>]*></script>','',s)
    s=s.replace('<script src="/stories/ald-stories-translate.js?v=%s" defer></script>'%VERSION,
      '<script src="/stories/ald-stories-lang-sync.js?v=%s" defer></script>\n'
      '<script src="/stories/ald-stories-translate.js?v=%s" defer></script>'%(VERSION,VERSION),1)
    # hreflang + sitemap link: replace previous block or insert before </head>
    s=re.sub(r'(<link rel="alternate" hreflang=.*?\n)+<link rel="sitemap"[^>]*>\n?','',s,flags=re.S)
    s=s.replace("</head>",hreflang_block()+"\n</head>",1)
    s=re.sub(r"\?v=9\.16","?v=%s"%VERSION,s)
    # 9.63: keep Stories SW cache version in sync every build (offline data)
    try:
        swp=STORIES/"sw.js"; sw=swp.read_text()
        sw=re.sub(r"ald-stories-v[\d.]+","ald-stories-v%s"%VERSION,sw)
        swp.write_text(sw)
    except Exception: pass
    s=re.sub(r'\s*<p class="langlinks">.*?</p>','',s,flags=re.S)
    s=re.sub(r'\s*<nav class="footlinks".*?</nav>','',s,flags=re.S)
    s=re.sub(r'\s*<p class="copyright">.*?</p>','',s,flags=re.S)
    s=re.sub(r'\s*<div class="footer-bottom">.*?</div>','',s,flags=re.S)
    # 9.77: copyright + small version beside it, exactly like News footer-bottom (Tanvir)
    if 'America Life Daily — Stories · Version' not in s:
        s=s.replace('</footer>','  <p>America Life Daily — Stories · Version %s</p>\n</footer>'%VERSION,1)
    s=s.replace('<footer>\n  <p>About this page:','<footer>\n  <p id="about">About this page:',1)
    # 9.73 neat aligned footer grid (Tanvir): legal links one tidy row
    s=re.sub(r'<p>(?:<a href="/stories/privacy\.html">Privacy</a>.*?</p>|<nav class="footlegal".*?</nav>)',
      '<nav class="footlegal" aria-label="Legal and support">'
      '<a href="/stories/privacy.html">Privacy</a>'
      '<a href="/stories/contact.html">Contact</a>'
      '<a class="foot-donate" href="/stories/support.html">❤️ Donate</a>'
      '<a href="/stories/support.html">Support</a></nav>',s,count=1,flags=re.S)
    s=re.sub(r'<p>America Life Daily — Stories · Version [\d.]+</p>',
             lambda m:"  "+footlinks_block()+"\n  "+langlinks_block()
               +"\n  <div class=\"footer-bottom\"><p class=\"copyright\">© "+TODAY[:4]
               +" America Life Daily — Stories. All rights reserved.</p>"
               +"<p class=\"foot-version\"><small>Version "+VERSION+"</small></p></div>",s,count=1)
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
    title="%s — America Life Daily — Stories"%it["title"]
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
    share_text=urllib.parse.quote(it["title"]+" — America Life Daily — Stories")
    share_url=urllib.parse.quote(url)
    related=[x for x in items if x["slug"]!=it["slug"]
             and x["category"]==it["category"]][:4]
    if len(related)<4:
        related+= [x for x in items if x not in related and x["slug"]!=it["slug"]
                   and x["type"]==it["type"]][:4-len(related)]
    # 9.91.12: More like this — small photo left, title/date right (Tanvir)
    def rel_row(x):
        img=('<img class="rowphoto" src="/stories/%s" alt="%s" width="96" height="54" '
             'loading="lazy" decoding="async">'%(esc(x["image"]),esc(x.get("imageAlt") or ""))
             ) if x.get("image") else ""
        return ('      <li><a class="rowlink" href="/stories/%s.html">%s'
                '<span class="rowtext"><b>%s</b><span>%s</span></span></a></li>'
                %(x["slug"],img,esc(x["title"]),esc(x["when"])))
    rel="\n".join(rel_row(x) for x in related)
    ld={"@context":"https://schema.org","@type":"Article",
        "headline":it["title"],"description":it["summary"],"url":url,
        "inLanguage":"en","articleSection":it["category"],
        "isPartOf":{"@type":"CollectionPage","name":"America Life Daily — Stories",
                    "url":SITE+"/stories/"},
        "author":{"@type":"Organization","name":it.get("author") or "America Life Daily — Stories"},"publisher":{"@type":"Organization","name":"America Life Daily","url":SITE+"/"}}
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
<meta name="application-name" content="America Life Daily — Stories">
<meta name="apple-mobile-web-app-title" content="ALD Stories">
<meta property="og:site_name" content="America Life Daily — Stories">
<link rel="manifest" href="/stories/manifest.webmanifest">
{theme.group(0) if theme else ''}
<script>(function(){{try{{if(localStorage.getItem('ald-stories-notif-on')==='1'||(window.Notification&&Notification.permission==='granted'))document.documentElement.classList.add('ald-notif-on');}}catch(e){{}}}})();</script>
<link rel="stylesheet" href="/stories/stories.css?v={VERSION}">
<link rel="stylesheet" href="/stories/ald-stories-translate.css?v={VERSION}">
<script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Stories","item":SITE+"/stories/"},{"@type":"ListItem","position":2,"name":it["title"],"item":url}]},ensure_ascii=False)}</script>
</head><body>
<header class="top">
  <button type="button" class="ald-theme-btn notranslate" translate="no" id="ald-theme-btn" aria-label="Theme: system. Tap to change"></button>
  <div class="ald-lang notranslate" translate="no" id="ald-lang-wrap">
    <button type="button" id="ald-bell" class="ald-lang-btn notranslate" translate="no" aria-label="Get news notifications" title="Get news notifications">🔔</button>
  </div>
  <nav class="bar" aria-label="Sections">
    <a class="logo" href="/stories/" aria-label="America Life Daily — Stories home"><span>A</span><span class="l">L</span><span>D</span></a>
    <a href="/" data-ald-news="1">📰 News</a>
    <a class="active" aria-current="page" href="/stories/">📖 Stories</a>
    <button type="button" id="top-search" aria-label="Search stories" title="Search stories">🔍 <span>Search</span></button>
    <button type="button" id="top-saved" aria-label="Saved stories">🔖 Saved</button>
    <span class="spacer"></span>
    <span class="catwrap"><button type="button" id="cat-btn" aria-haspopup="true" aria-expanded="false">☰ Categories ▾</button>
    <span class="catpanel" id="cat-panel" hidden>
      <button type="button" data-cat="Kindness">❤️ Kindness</button>
      <button type="button" data-cat="Courage &amp; Heroes">🦸 Courage &amp; Heroes</button>
      <button type="button" data-cat="Inventions &amp; Discovery">💡 Inventions &amp; Discovery</button>
      <button type="button" data-cat="Great Lives">🌟 Great Lives</button>
      <button type="button" data-cat="World Events">🌍 World Events</button>
      <button type="button" data-cat="Islamic Corner">🕌 Islamic Corner</button>
    </span></span>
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
    <div class="ald-share ald-share-end notranslate" translate="no" aria-label="Share this story" data-slug="{it['slug']}" data-title="{esc(it['title'])}" data-summary="{esc(it['summary'])}">
      <button type="button" class="ald-share-main" title="Share" aria-label="Share"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 10.6 6.8-4.2M8.6 13.4l6.8 4.2"/></svg></button>
      <a class="ald-share-wa" title="WhatsApp" aria-label="WhatsApp" target="_blank" rel="noopener" href="https://wa.me/?text={share_text}%20{share_url}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 1 1 8.38 4.63m0-21.79C5.5.0.16 5.34.16 11.9c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.9 11.9 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.9 0-3.18-1.24-6.16-3.48-8.41A11.82 11.82 0 0 0 12.04 0"/></svg></a>
      <a class="ald-share-fb" title="Facebook" aria-label="Facebook" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={share_url}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.09 10.13 24v-8.44H7.08v-3.49h3.04V9.41c0-3.02 1.8-4.7 4.54-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.51c-1.49 0-1.96.93-1.96 1.89v2.26h3.33l-.53 3.49h-2.8V24C19.61 23.09 24 18.1 24 12.07"/></svg></a>
      <a class="ald-share-x" title="X" aria-label="X" target="_blank" rel="noopener" href="https://twitter.com/intent/tweet?text={share_text}&amp;url={share_url}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.41l-5.8-7.58-6.64 7.58H.47l8.6-9.83L0 1.15h7.59l5.24 6.93zm-1.29 19.5h2.04L6.49 3.24H4.3z"/></svg></a>
      <a class="ald-share-tg" title="Telegram" aria-label="Telegram" target="_blank" rel="noopener" href="https://t.me/share/url?url={share_url}&amp;text={share_text}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M11.94 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20m4.9 6.93-1.64 7.72c-.12.55-.46.68-.93.42l-2.57-1.89-1.24 1.19c-.14.14-.25.25-.52.25l.19-2.66 4.84-4.37c.21-.19-.05-.29-.33-.1l-5.98 3.76-2.58-.8c-.56-.18-.57-.56.12-.83l10.07-3.88c.47-.17.87.1.72.83"/></svg></a>
      <button type="button" class="ald-save-btn" title="Save" aria-label="Save" aria-pressed="false"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h12v18l-6-4.5L6 21z"/></svg></button>
      <button type="button" class="ald-share-copy" title="Copy link" aria-label="Copy link"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg></button>
    </div>
    <div class="ad-slot" aria-label="Advertisement"><span class="ad-label">Advertisement</span>Advertisement space — reserved for future sponsors. <a href="/advertise.html">Advertise with us →</a></div>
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
  <p class="footback"><a class="backnews" href="/stories/">📖 All Stories</a><a class="backnews" href="/" data-ald-news="1">📰 Back to News</a></p>
  <div class="footer-bottom"><p class="copyright">© {TODAY[:4]} America Life Daily — Stories. All rights reserved.</p><p class="foot-version"><small>Version {VERSION}</small></p></div>
</footer>
<script>
(function(){{var bar=document.querySelector('.ald-share-end');if(!bar)return;
var url=location.href.split('?')[0],title=bar.dataset.title||document.title,summary=bar.dataset.summary||'';
function copied(b){{var old=b.innerHTML;b.textContent='\u2713';setTimeout(function(){{b.innerHTML=old;}},2000);}}
function copy(b){{if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(url).then(function(){{copied(b);}}).catch(function(){{fallback(b);}});}}else fallback(b);}}
function fallback(b){{var t=document.createElement('textarea');t.value=url;t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{{document.execCommand('copy');copied(b);}}catch(e){{}}t.remove();}}
var main=bar.querySelector('.ald-share-main');
if(main)main.addEventListener('click',function(){{if(navigator.share){{navigator.share({{title:title,text:summary,url:url}}).catch(function(e){{if(e&&e.name!=='AbortError')copy(main);}});}}else copy(main);}});
var cp=bar.querySelector('.ald-share-copy');if(cp)cp.addEventListener('click',function(){{copy(cp);}});
var sv=bar.querySelector('.ald-save-btn'),slug=bar.dataset.slug,mem=null,lastTap=0;
function cookieSaved(){{var m=document.cookie.match(/(?:^|; *)ald-stories-saved=([^;]*)/);if(!m)return null;try{{var v=decodeURIComponent(m[1]);return v?v.split(','):[];}}catch(e){{return null;}}}}
function saved(){{try{{var raw=localStorage.getItem('ald-stories-saved');if(raw!==null)return JSON.parse(raw)||[];}}catch(e){{}}if(mem)return mem.slice();return cookieSaved()||[];}}
function paint(){{var on=saved().indexOf(slug)>=0;if(sv){{sv.classList.toggle('saved',on);sv.title=on?'Saved':'Save';sv.setAttribute('aria-label',on?'Saved — tap to remove':'Save');sv.setAttribute('aria-pressed',on?'true':'false');}}}}
function toast(msg){{var old=document.getElementById('ald-stories-toast');if(old)old.remove();var t=document.createElement('div');t.id='ald-stories-toast';t.textContent=msg;t.style.cssText='position:fixed;left:50%;transform:translateX(-50%);bottom:calc(78px + env(safe-area-inset-bottom));z-index:1002;background:linear-gradient(135deg,#14213d,#1d3260);color:#fff;padding:11px 16px;border:1.5px solid #f2c14e;border-radius:16px;font:600 13.5px/1.4 system-ui,sans-serif;box-shadow:0 10px 28px rgba(0,0,0,.4);max-width:min(340px,92vw);text-align:center';document.body.appendChild(t);setTimeout(function(){{t.remove();}},3200);}}
paint();
addEventListener('storage',function(e){{if(e.key==='ald-stories-saved'){{mem=null;paint();}}}});
if(sv)sv.addEventListener('click',function(e){{e.preventDefault();e.stopPropagation();var now=Date.now();if(now-lastTap<400)return;lastTap=now;var a=saved(),i=a.indexOf(slug),on=i<0;if(on)a.push(slug);else a.splice(i,1);mem=a.slice();var ok=false;try{{localStorage.setItem('ald-stories-saved',JSON.stringify(a));ok=localStorage.getItem('ald-stories-saved')===JSON.stringify(a);}}catch(err){{}}try{{var v=encodeURIComponent(a.join(','));if(v.length<3500){{document.cookie='ald-stories-saved='+v+'; Path=/stories/; Max-Age=31536000; SameSite=Lax';if(cookieSaved()!==null)ok=true;}}}}catch(err){{}}paint();try{{if(navigator.vibrate)navigator.vibrate(12);}}catch(err){{}}toast(!ok?'Could not save on this device — storage is blocked.':on?'\u2713 Saved — find it in Saved / My Bookshelf.':'Removed from Saved.');}});
}})();
</script>
<script>
(function(){{var box=document.createElement('dialog');box.className='ald-stories-lightbox';
box.setAttribute('aria-label','Enlarged photo. Tap or scroll to close.');
box.innerHTML='<img alt=""><figcaption></figcaption>';document.body.appendChild(box);
var at=0,ty=null;function close(){{if(box.open){{try{{box.close();}}catch(e){{box.removeAttribute('open');}}}}}}
function sclose(){{if(box.open&&Date.now()-at>300)close();}}
box.addEventListener('click',function(e){{e.stopPropagation();if(Date.now()-at>300)close();}});
box.addEventListener('cancel',function(e){{e.preventDefault();close();}});
document.querySelectorAll('.storypage .ph img').forEach(function(img){{
  img.title='Tap to enlarge';
  img.addEventListener('click',function(e){{e.stopPropagation();var big=box.querySelector('img');
    big.src=img.currentSrc||img.src;big.alt=img.alt||'';
    var cap=img.closest('.ph').querySelector('figcaption');
    box.querySelector('figcaption').textContent=cap?cap.textContent.trim():(img.alt||'');
    at=Date.now();ty=null;if(!box.open){{try{{box.showModal();}}catch(err){{box.setAttribute('open','');}}}}}});}});
addEventListener('scroll',sclose,{{passive:true,capture:true}});
addEventListener('wheel',function(e){{if(e.deltaY||e.deltaX)sclose();}},{{passive:true,capture:true}});
addEventListener('touchstart',function(e){{if(box.open&&e.touches[0])ty=e.touches[0].clientY;}},{{passive:true,capture:true}});
addEventListener('touchmove',function(e){{if(!box.open||Date.now()-at<=300)return;
  var y=e.touches[0]?e.touches[0].clientY:null;
  if(ty===null||y===null||Math.abs(y-ty)>12)close();}},{{passive:true,capture:true}});
addEventListener('keydown',function(e){{if(e.key==='Escape')close();}});
}})();
</script>
<script src="/stories/data.js?v={VERSION}" defer></script>
<script src="/stories/ald-stories-bell-autohide.js?v={VERSION}" defer></script>
<script src="/stories/ald-stories-topbar.js?v={VERSION}" defer></script>
<script src="/stories/ald-stories-lang-sync.js?v={VERSION}" defer></script>
<script src="/stories/ald-stories-translate.js?v={VERSION}" defer></script>
</body></html>
"""
    (STORIES/("%s.html"%it["slug"])).write_text(page,encoding="utf-8")
    return "stories/%s.html"%it["slug"]

def hidden_slugs():
    # Admin-deleted built-in stories: excluded from sitemap automatically.
    # Fails open (empty) if delete setup SQL not run yet.
    try:
        import urllib.request,json
        cfg=(STORIES/"submit-config.js").read_text(encoding="utf-8")
        import re as _re
        url=_re.search(r'url:\s*"([^"]+)"',cfg).group(1)
        key=_re.search(r'publishableKey:\s*"([^"]+)"',cfg).group(1)
        req=urllib.request.Request(url+"/rest/v1/rpc/ald_stories_hidden",
            data=b"{}",headers={"apikey":key,"Authorization":"Bearer "+key,
            "Content-Type":"application/json"})
        return set(json.load(urllib.request.urlopen(req,timeout=10)) or [])
    except Exception:
        return set()

def sitemap(items):
    urls=[(SITE+"/stories/","daily","1.0")]
    urls+=[("%s/stories/%s/"%(SITE,seg),"daily","0.9") for _,seg,*_ in LANGS]
    hide=hidden_slugs()
    urls+=[("%s/stories/%s.html"%(SITE,it["slug"]),"monthly","0.8") for it in items if it["slug"] not in hide]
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
footer .langlinks{text-align:center;line-height:2}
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
