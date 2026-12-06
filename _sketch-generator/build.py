#!/usr/bin/env python3
"""Builds the *Sketch tool sites into the hub repo. Usage: build.py OUTDIR"""
import glob, html, urllib.parse, importlib.util, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
BASE = "https://callumgbrown-png.github.io/"
GC = '<script data-goatcounter="https://callumbrown.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'

def load_sites():
    sites = []
    for p in sorted(glob.glob(os.path.join(HERE, "sites", "*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(p)[:-3], p)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        sites.append(m.SITE)
    sites.sort(key=lambda s: s.get("order", 99))
    return sites

def mix(hexc, other, t):
    a = [int(hexc[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join("%02x" % round(x + (y - x) * t) for x, y in zip(a, b))

OLD = [("beamsketch/", "BeamSketch", "beam & stress calculators"), ("labsketch/", "LabSketch", "lab report calculators"),
       ("invoicesketch/", "InvoiceSketch", "free invoice maker"), ("ogham-translator/", "Ogham Translator", "names in Ogham"),
       ("fulcrum/", "Fulcrum", "daily puzzle")]

def page(site, tool, sites):
    acc = site["accent"]
    vars_ = "--acc:%s;--acc-d:%s;--acc-l:%s;--acc-l2:%s" % (acc, mix(acc, "#000000", .38), mix(acc, "#ffffff", .55), mix(acc, "#ffffff", .87))
    url = BASE + site["slug"] + "/" + ("" if tool["file"] == "index.html" else tool["file"])
    nav = "".join('<a href="%s"%s>%s</a>' % (t["file"] if t["file"] != "index.html" else "./", ' class="on"' if t is tool else "", t["nav"]) for t in site["tools"])
    faq = tool.get("faq", [])
    ld = [{"@context": "https://schema.org", "@type": "WebApplication", "name": tool["h1"], "url": url,
           "applicationCategory": site.get("cat", "UtilitiesApplication"), "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
           "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
           "description": tool["desc"], "isPartOf": {"@type": "WebSite", "name": site["name"], "url": BASE + site["slug"] + "/"}}]
    if faq:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    more = "".join('<a href="%s"><b>%s</b><span>%s</span></a>' % (t["file"] if t["file"] != "index.html" else "./", t["h1"], html.escape(t["short"]))
                   for t in site["tools"] if t is not tool)
    fam = "".join('<a href="../%s/">%s</a>' % (s["slug"], s["name"]) for s in sites if s is not site)
    fam += "".join('<a href="../%s">%s</a>' % (p, n) for p, n, _ in OLD)
    faq_html = "".join("<details><summary>%s</summary><p>%s</p></details>" % (html.escape(q), a) for q, a in faq)
    grid_cls = "grid wide" if tool.get("wide") else "grid"
    body = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="{accd}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='{accenc}'/%3E%3Ctext x='16' y='22' font-size='18' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E{letterenc}%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="site.css">
<style>:root{{{vars}}}</style>
<script type="application/ld+json">{ld}</script>
{gc}
</head>
<body>
<header class="top"><div class="in"><a class="brand" href="./"><i>{letter}</i>{name}</a><nav>{nav}</nav><a class="kofi" href="#" target="_blank" rel="noopener">Support</a></div></header>
<main class="wrap">
<h1>{h1}</h1>
<p class="lede">{lede}</p>
<div class="{gridcls}">
<section class="card"><h2>{inlabel}</h2><div id="form"></div></section>
<section class="card"><h2>{outlabel}</h2><div id="out" class="out"></div></section>
</div>
<article class="guide">
{guide}
{faqblock}
<h2>More on {name}</h2>
<div class="more">{more}</div>
<h2>More free tools</h2>
<div class="fam">{fam}</div>
</article>
</main>
<footer><div class="in">{name} is free, with no sign-up. Everything runs in your browser and nothing you type is uploaded. Made by Callum Brown · <a href="../">All tools</a></div></footer>
<script>
{js}
</script>
<script src="core.js"></script>
</body>
</html>
""".format(title=html.escape(tool["title"]), desc=html.escape(tool["desc"]), url=url, accd=mix(acc, "#000000", .38),
           accenc=acc.replace("#", "%23"), letter=site["letter"], letterenc=urllib.parse.quote(site["letter"]), vars=vars_, ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
           gc=GC, name=site["name"], nav=nav, h1=tool["h1"], lede=tool["lede"], gridcls=grid_cls,
           inlabel=tool.get("inlabel", "Inputs"), outlabel=tool.get("outlabel", "Results"), guide=tool["guide"],
           faqblock=("<h2>Questions</h2>" + faq_html) if faq else "", more=more, fam=fam, js=tool["js"])
    return body

def main():
    sites = load_sites()
    urls = []
    for s in sites:
        d = os.path.join(OUT, s["slug"]); os.makedirs(d, exist_ok=True)
        shutil.copy(os.path.join(HERE, "core.css"), os.path.join(d, "site.css"))
        shutil.copy(os.path.join(HERE, "core.js"), os.path.join(d, "core.js"))
        for t in s["tools"]:
            with open(os.path.join(d, t["file"]), "w", encoding="utf-8") as f:
                f.write(page(s, t, sites))
            urls.append(BASE + s["slug"] + "/" + ("" if t["file"] == "index.html" else t["file"]))
    with open(os.path.join(HERE, "urls.txt"), "w") as f:
        f.write("\n".join(urls) + "\n")
    json.dump([{"slug": s["slug"], "name": s["name"], "tag": s["tag"], "blurb": s["blurb"], "accent": s["accent"], "letter": s["letter"], "n": len(s["tools"])} for s in sites],
              open(os.path.join(HERE, "sites.json"), "w"), indent=1)
    print(len(sites), "sites,", len(urls), "pages")

main()
