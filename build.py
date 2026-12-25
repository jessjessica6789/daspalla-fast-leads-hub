#!/usr/bin/env python3
"""Daspalla Leads Hub static generator. Usage: python build.py  (needs data.csv beside it)."""
import csv, json, os, html, re, hashlib, random, math, urllib.request, datetime

BASE = "https://daspalla-fast-leads-hub.onrender.com"
SITE = "Daspalla Verified Services & Instant WhatsApp Quotes Hub (NH-57, Nuagaon & Banigochha)"
KEY = "7eb957f3545445daae0adcbab99f28df"
WA = "919827060887"
COUPON = "VIP150DASPALLA"
# Estimate multipliers applied to each row's price_range. EDIT to match real rates.
SIZES = [["Small / single item", 1.0], ["Medium job", 1.35], ["Large / multiple", 1.8]]
URGENCY = [["Immediate NH-57 Emergency", 1.25], ["Today", 1.1], ["This Week", 1.0]]

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
TODAY = datetime.datetime.now(IST).date().isoformat()
TODAY_DISPLAY = datetime.datetime.now(IST).strftime("%d %B %Y").lstrip("0")
COLS = "slug category service locality town pincode landmark price_range turnaround phone whatsapp faq_q faq_a".split()
RESERVED = {"area", "pincode", "category", "index"}

def E(s):
    return html.escape(str(s), quote=True)

def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return s[:90] or "x-" + hashlib.md5(str(s).encode()).hexdigest()[:8]

def unique(slug, used):
    out, n = slug, 2
    while out in used:
        out, n = f"{slug}-{n}", n + 1
    used.add(out)
    return out

def write(path, text):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)

def phone(s):
    d = re.sub(r"\D", "", s or "")
    if len(d) == 10:
        d = "91" + d
    return "+" + (d if len(d) >= 11 else WA)

def ld(obj):
    return '<script type="application/ld+json">%s</script>' % json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")

CSS = """:root{--bg:#f6f7f9;--card:#fff;--fg:#17202a;--mut:#5d6b7a;--line:#dde2e8;--acc:#0b7a43}
[data-theme=dark]{--bg:#0f141a;--card:#19212b;--fg:#e8edf2;--mut:#9aa8b6;--line:#2c3947;--acc:#25b96b}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,sans-serif;background:var(--bg);color:var(--fg);padding-bottom:80px}
main,header,footer{max-width:880px;margin:auto;padding:12px}a{color:var(--acc)}h1{font-size:1.5rem;line-height:1.25}
header{display:flex;justify-content:space-between;gap:8px;align-items:center}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:8px}
.grid a{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px;text-decoration:none}
small,.mut{color:var(--mut)}input,select,textarea,button{font:inherit;width:100%;padding:10px;margin:4px 0;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--fg)}
.btn,button.btn{display:block;text-align:center;background:var(--acc);color:#fff;border:0;border-radius:8px;padding:12px;margin:6px 0;text-decoration:none;font-weight:700}
header button{width:auto}.quote{font-size:1.4rem;font-weight:800}
.bar{position:fixed;left:0;right:0;bottom:0;display:flex;gap:8px;padding:8px;background:var(--card);border-top:1px solid var(--line)}
.bar a{flex:1;margin:0}@media(min-width:700px){.bar{display:none}}[hidden]{display:none!important}"""

JS = r"""(function(){
var $=function(s){return document.querySelector(s)},E=window.EMPIRE||{},D=document.documentElement;
function get(k){try{return localStorage.getItem(k)}catch(e){return null}}
function set(k,v){try{localStorage.setItem(k,v)}catch(e){}}
var today=new Date(Date.now()+19800000).toISOString().slice(0,10);
var displayDate=new Intl.DateTimeFormat('en-IN',{day:'numeric',month:'long',year:'numeric',timeZone:'Asia/Kolkata'}).format(new Date());
document.querySelectorAll('.live-date').forEach(function(n){n.textContent=displayDate});
document.querySelectorAll('script[type="application/ld+json"]').forEach(function(s){
 try{var j=JSON.parse(s.textContent);if(j.dateModified){j.dateModified=today;s.textContent=JSON.stringify(j)}}catch(e){}});
D.dataset.theme=get('theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
$('#theme').onclick=function(){D.dataset.theme=D.dataset.theme=='dark'?'light':'dark';set('theme',D.dataset.theme)};
/* Real slot count: shown only when the owner set it for today */
var sl=$('#slots');if(sl&&E.slotsDate==today&&+E.slots>0){sl.textContent=(+E.slots)+' Technician/Booking Slots Open in Daspalla Today';sl.hidden=false}
/* Sponsor slot */
var sp=$('#empire-sponsor-slot');
if(sp&&E.sponsorName&&(!E.sponsorUntil||E.sponsorUntil>=today)){
 sp.textContent='';var add=function(t,x,h){var n=document.createElement(t);n.textContent=x;if(h){n.href=h;n.className='btn';n.rel='sponsored'}sp.appendChild(n)};
 add('small','Sponsored partner');add('h3',E.sponsorName);add('p',E.sponsorText||'');
 var p=String(E.sponsorPhone||'').replace(/\D/g,''),w=String(E.sponsorWhatsapp||'').replace(/\D/g,'');
 if(p)add('a','📞 Call '+E.sponsorName,'tel:+'+(p.length==10?'91':'')+p);
 if(w)add('a','💬 WhatsApp','https://wa.me/'+(w.length==10?'91':'')+w)}
/* Calculator + lead builder */
var c=$('#calc');
if(c){var q=JSON.parse(c.dataset.q),size=$('#size'),urg=$('#urg'),go=$('#lead');
 var run=function(){var m=+size.value*+urg.value,out='Price on WhatsApp';
  if(q.lo){var r=function(v){return '₹'+(Math.ceil(v*m/10)*10).toLocaleString('en-IN')};out=r(q.lo)+(q.hi>q.lo?' – '+r(q.hi):'')}
  $('#est').textContent=out;
  var msg='🔥 NEW DASPALLA PRIORITY ENQUIRY — '+q.s+' at '+q.l+' (PIN '+q.p+') — Coupon: VIP150DASPALLA\nSize: '+size.options[size.selectedIndex].text+'\nUrgency: '+urg.options[urg.selectedIndex].text+'\nEstimate: '+out;
  go.href='https://wa.me/919827060887?text='+encodeURIComponent(msg)};
 size.onchange=urg.onchange=run;run()}
/* Share-to-unlock coupon */
var sh=$('#share');
if(sh){var open=function(){$('#code').textContent='VIP150DASPALLA'};if(get('vip'))open();
 sh.href='https://wa.me/?text='+encodeURIComponent('Daspalla services ka rate yahan check karo: '+location.origin+location.pathname);
 sh.onclick=function(){set('vip','1');setTimeout(open,1500)}}
/* Home search */
var f=$('#search');
if(f){var idx=null,load=null,out=$('#results');
 var find=function(){var t=f.value.toLowerCase().trim().split(/\s+/);out.textContent='';if(!idx||!t[0])return;var n=0;
  for(var i=0;i<idx.length&&n<30;i++){var x=idx[i][0].toLowerCase();
   if(t.every(function(w){return x.indexOf(w)>-1})){var a=document.createElement('a');a.href='/'+idx[i][1]+'/';a.textContent=idx[i][0];out.appendChild(a);n++}}
  if(!n)out.textContent='No match. Try a service, locality or PIN.'};
 f.oninput=function(){if(!load)load=fetch('/search.json').then(function(r){return r.json()}).then(function(j){idx=j;find()}).catch(function(){load=null});find()}}
/* Owner Studio: edits a local draft; upload config.js to publish */
if(new URLSearchParams(location.search).get('admin')=='1'){
 var box=document.createElement('div');box.className='card';box.innerHTML='<h2>⚙ Owner Studio</h2><p class="mut">Download config.js, place it beside build.py, rebuild and redeploy.</p>';
 var fields={sponsorName:'Sponsor shop name',sponsorText:'Sponsor offer text',sponsorPhone:'Sponsor phone',sponsorWhatsapp:'Sponsor WhatsApp',sponsorUntil:'Sponsor ends (YYYY-MM-DD)',slots:'Real slots open today (number)'},inp={};
 Object.keys(fields).forEach(function(k){var i=document.createElement('input');i.placeholder=fields[k];i.value=E[k]||'';inp[k]=i;box.appendChild(i)});
 var b=document.createElement('button');b.className='btn';b.textContent='Download Ready config.js';
 b.onclick=function(){var o={};for(var k in inp)o[k]=inp[k].value.trim();o.slotsDate=today;
  var a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['window.EMPIRE='+JSON.stringify(o,null,1)+';\n'],{type:'text/javascript'}));a.download='config.js';a.click()};
 box.appendChild(b);$('main').prepend(box)}
})();"""

def page(path, title, desc, h1, answer, body, crumbs, faq, tel, locality="Daspalla", pin="", ver=""):
    url = BASE + path
    crumbs = [("Home", "/")] + crumbs
    address = {"@type": "PostalAddress", "addressLocality": locality, "addressRegion": "Odisha", "addressCountry": "IN"}
    if pin:
        address["postalCode"] = pin
    schema = ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": BASE + u} for i, (n, u) in enumerate(crumbs, 1)]})
    schema += ld({"@context": "https://schema.org", "@type": "LocalBusiness", "name": SITE, "url": BASE + "/",
                  "telephone": tel, "areaServed": locality, "address": address})
    schema += ld({"@context": "https://schema.org", "@type": "FAQPage", "dateModified": TODAY, "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    nav = " › ".join(f'<a href="{E(u)}">{E(n)}</a>' for n, u in crumbs)
    faqs = "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in faq)
    wa = f"https://wa.me/{WA}"
    return f"""<!doctype html><html lang="en-IN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title>
<meta name="description" content="{E(desc)}"><link rel="canonical" href="{E(url)}">
<meta property="og:title" content="{E(title)}"><meta property="og:url" content="{E(url)}">
<link rel="stylesheet" href="/style.css?v={ver}">{schema}</head><body>
<header><a href="/"><b>Daspalla Services Hub</b></a><button id="theme" aria-label="Toggle theme">🌓</button></header>
<main><small>{nav}</small><h1>{E(h1)}</h1>
<div class="card"><b>Quick answer:</b> {E(answer)}<br><small>Page Updated Today: <span class="live-date">{TODAY_DISPLAY}</span></small><br><b id="slots" hidden></b></div>
{body}
<section class="card" id="empire-sponsor-slot"><b>⚠️ ONLY 1 EXCLUSIVE PARTNER SPOT LEFT FOR DASPALLA</b>
<p>Shop owners, mechanics and contractors: rent this top spot.</p>
<a class="btn" href="{wa}?text=I%20want%20the%20Daspalla%20partner%20spot">Rent this spot</a></section>
<section class="card"><h2>FAQ</h2>{faqs}</section></main>
<footer><small>{E(SITE)}. Prices are estimates; confirm the final quote before booking.</small></footer>
<div class="bar"><a class="btn" href="tel:{E(tel)}">📞 Call Now</a><a class="btn" href="{wa}">💬 WhatsApp</a></div>
<script src="/config.js?v={ver}"></script><script src="/app.js?v={ver}"></script></body></html>"""

def links(items):
    return '<div class="grid">%s</div>' % "".join(f'<a href="{E(u)}">{E(t)}</a>' for t, u in items)

def main():
    with open(os.path.join(ROOT, "data.csv"), encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLS if c not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit("data.csv is missing columns: " + ", ".join(missing))
        rows = [{c: (r.get(c) or "").strip() for c in COLS} for r in reader]
    if not rows:
        raise SystemExit("data.csv has no rows")

    used = set(RESERVED)
    areas, pins, cats, towns = {}, {}, {}, {}
    for r in rows:
        r["slug"] = unique(slugify(r["slug"] or f'{r["service"]}-{r["locality"]}'), used)
        r["title"] = f'{r["service"]} in {r["locality"]}, {r["town"]} {r["pincode"]}'
        areas.setdefault(r["locality"] or "Daspalla", []).append(r)
        pins.setdefault(r["pincode"] or "unknown", []).append(r)
        cats.setdefault(r["category"] or "General", []).append(r)
        towns.setdefault(r["town"] or "Daspalla", set()).add(r["locality"] or "Daspalla")

    def paths(kind, groups):
        seen = set()
        return {k: f"/{kind}/{unique(slugify(k), seen)}/" for k in sorted(groups)}
    ap, pp, cp = paths("area", areas), paths("pincode", pins), paths("category", cats)

    old_cfg = os.path.join(ROOT, "config.js")
    cfg = "window.EMPIRE={};\n"
    if os.path.exists(old_cfg):
        with open(old_cfg, encoding="utf-8") as f:
            cfg = f.read()
    ver = hashlib.md5((CSS + JS + cfg).encode()).hexdigest()[:8]
    write("style.css", CSS)
    write("app.js", JS)
    write("config.js", cfg)

    urls = ["/"]
    for r in rows:
        path = f'/{r["slug"]}/'
        loc, area = r["locality"] or "Daspalla", r["locality"] or "Daspalla"
        cat = r["category"] or "General"
        nums = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]*", r["price_range"])]
        q = {"s": r["service"], "l": loc, "p": r["pincode"],
             "lo": min(nums) if nums else 0, "hi": max(nums) if nums else 0}
        opts = lambda items: "".join(f'<option value="{m}">{E(n)}</option>' for n, m in items)
        answer = (f'{r["service"]} in {loc}, {r["town"]} (PIN {r["pincode"]}) typically costs {r["price_range"] or "a quoted rate"}, '
                  f'with turnaround of {r["turnaround"] or "a time confirmed on call"}. Near {r["landmark"] or "your location"}, '
                  f'send a WhatsApp enquiry with coupon {COUPON} for ₹150 off your first booking.')
        rng = random.Random(r["slug"])
        near = []
        for pool in (areas[area], cats[cat], rows):
            for x in rng.sample(pool, min(len(pool), 7)):
                if len(near) < (3 if pool is areas[area] else 6) and x is not r and x not in near:
                    near.append(x)
        body = f"""<section class="card" id="calc" data-q="{E(json.dumps(q, ensure_ascii=False))}"><h2>Instant cost estimate</h2>
<label>1. Service requirement / size<select id="size">{opts(SIZES)}</select></label>
<label>2. Urgency<select id="urg">{opts(URGENCY)}</select></label>
<div class="quote" id="est">{E(r["price_range"] or "Price on WhatsApp")}</div>
<a class="btn" id="lead" href="https://wa.me/{WA}">💬 Send my enquiry on WhatsApp</a></section>
<section class="card"><h2>🎁 VIP Coupon (Locked)</h2>
<p>WhatsApp pe share karo aur coupon unlock karo. WhatsApp re share karantu, ₹150 OFF + Free Inspection pan'tu (first booking).</p>
<div class="quote" id="code">🔒 VIP•••••••</div><a class="btn" id="share" target="_blank" rel="noopener" href="https://wa.me/">Share &amp; Unlock</a></section>
<section class="card"><p><b>Landmark:</b> {E(r["landmark"])}<br><b>Price range:</b> {E(r["price_range"])}<br><b>Turnaround:</b> {E(r["turnaround"])}</p>
<p><a href="{ap[area]}">All {E(loc)} services</a> · <a href="{pp[r["pincode"] or "unknown"]}">PIN {E(r["pincode"])}</a> · <a href="{cp[cat]}">{E(cat)}</a></p></section>
<h2>Related services</h2>{links((x["title"], f'/{x["slug"]}/') for x in near)}"""
        faq = [(r["faq_q"] or f'How do I book {r["service"]} in {loc}?',
                r["faq_a"] or "Send a WhatsApp enquiry or call us to confirm price and time.")]
        write(r["slug"] + "/index.html", page(
            path, f'{r["title"]} | Price & WhatsApp Quote', answer[:155], r["title"], answer, body,
            [(loc, ap[area]), (r["service"], path)], faq, phone(r["phone"]), loc, r["pincode"], ver))
        urls.append(path)

    hub_faq = [("How do I get a quote?", "Open a service guide, choose size and urgency, then send the pre-filled WhatsApp message.")]
    for label, groups, mapping in (("Area", areas, ap), ("Pincode", pins, pp), ("Category", cats, cp)):
        for name, items in groups.items():
            path = mapping[name]
            h1 = f"PIN {name} services" if label == "Pincode" else f"{name} services in Daspalla region"
            answer = (f"Browse {len(items)} local service guides for {name}. Compare listed price ranges and turnaround times, "
                      "choose your requirement and urgency, then send one pre-filled WhatsApp enquiry for a confirmed quote near Daspalla, Nuagaon and Banigochha.")
            body = links((x["title"], f'/{x["slug"]}/') for x in items)
            write(path.strip("/") + "/index.html", page(
                path, f"{h1} | Daspalla Hub", answer[:155], h1, answer, body, [(name, path)], hub_faq, "+" + WA, ver=ver))
            urls.append(path)

    answer = ("Find local services across Daspalla, Nuagaon, Banigochha and the NH-57 belt. Search by service, locality or PIN, "
              "check price ranges, estimate your cost, and send a WhatsApp enquiry with coupon VIP150DASPALLA for a confirmed quote.")
    count = lambda g, m, k: (f"{k} · {len(g[k])} guides", m[k])
    body = ('<input id="search" type="search" placeholder="Search service, locality or PIN" aria-label="Search"><div id="results" class="grid"></div>'
            "<h2>Towns &amp; Localities</h2>"
            + "".join(f"<h3>{E(t)}</h3>" + links(count(areas, ap, a) for a in sorted(ls)) for t, ls in sorted(towns.items()))
            + "<h2>Pincodes</h2>" + links(count(pins, pp, k) for k in sorted(pins))
            + "<h2>Categories</h2>" + links(count(cats, cp, k) for k in sorted(cats)))
    write("index.html", page("/", SITE, answer[:155], SITE, answer, body, [], hub_faq, "+" + WA, ver=ver))
    write("search.json", json.dumps([[r["title"], r["slug"]] for r in rows], ensure_ascii=False, separators=(",", ":")))

    size = math.ceil(len(urls) / 3)
    ns = 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"'
    for i in range(3):
        items = "".join(f"<url><loc>{E(BASE + u)}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls[i * size:(i + 1) * size])
        write(f"sitemap-{i+1}.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset {ns}>{items}</urlset>')
    idx = "".join(f"<sitemap><loc>{BASE}/sitemap-{i}.xml</loc><lastmod>{TODAY}</lastmod></sitemap>" for i in (1, 2, 3))
    write("sitemap-index.xml", f'<?xml version="1.0" encoding="UTF-8"?><sitemapindex {ns}>{idx}</sitemapindex>')
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap-index.xml\n")
    write("llms.txt", f"# {SITE}\n\n> Local service guides with price ranges and WhatsApp quotes.\n\n"
          + "".join(f"- [{k}]({BASE}{v})\n" for m in (cp, ap, pp) for k, v in m.items()))
    write(KEY + ".txt", KEY)
    print(f"Built {len(rows)} guides, {len(areas)} areas, {len(pins)} pincodes, {len(cats)} categories -> dist/")

    # IndexNow (max 10,000 URLs per request). Failures never break the build.
    if os.environ.get("INDEXNOW_PING", "1") == "1":
        try:
            urllib.request.urlopen(f"{BASE}/{KEY}.txt", timeout=8).close()  # key must be live first
            for i in range(0, len(urls), 10000):
                data = json.dumps({"host": BASE.split("//")[1], "key": KEY, "keyLocation": f"{BASE}/{KEY}.txt",
                                   "urlList": [BASE + u for u in urls[i:i + 10000]]}).encode()
                req = urllib.request.Request("https://api.indexnow.org/indexnow", data,
                                             {"Content-Type": "application/json; charset=utf-8"})
                print("IndexNow:", urllib.request.urlopen(req, timeout=10).status)
        except Exception as ex:
            print("IndexNow skipped (run again after the site is live):", ex)

if __name__ == "__main__":
    main()


# GSC_VERIFY_ALL_HTML
from pathlib import Path as _GSCPath
_GSC_TOKEN = "bNEd929pKWnv3eiyLRpK56n4W0SSEIggL_geAzB2jk4"
_GSC_TAG = '<meta name="google-site-verification" content="' + _GSC_TOKEN + '">'
_GSC_ROOT = _GSCPath("dist")
if _GSC_ROOT.exists():
    _GSC_COUNT = 0
    for _GSC_FILE in _GSC_ROOT.rglob("*.html"):
        _GSC_HTML = _GSC_FILE.read_text(encoding="utf-8")
        if _GSC_TOKEN not in _GSC_HTML:
            _GSC_HEAD = _GSC_HTML.lower().find("<head")
            if _GSC_HEAD >= 0:
                _GSC_END = _GSC_HTML.find(">", _GSC_HEAD)
                if _GSC_END >= 0:
                    _GSC_HTML = _GSC_HTML[:_GSC_END + 1] + _GSC_TAG + _GSC_HTML[_GSC_END + 1:]
                    _GSC_FILE.write_text(_GSC_HTML, encoding="utf-8")
        if _GSC_TOKEN in _GSC_HTML:
            _GSC_COUNT += 1
    print("[GSC] Verification tag present in", _GSC_COUNT, "HTML pages")
