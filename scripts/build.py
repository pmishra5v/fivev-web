#!/usr/bin/env python3
"""Generate the secondary pages of fivev.io from content/insights.json.

Run after editing an article or adding one:  python3 scripts/build.py
Needs:  pip install markdown
The homepage (public/index.html) is edited by hand and is not touched.
"""
import html
import json
import pathlib
import re
from datetime import datetime

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
ARTICLES = json.loads((ROOT / "content" / "insights.json").read_text(encoding="utf-8"))
SITE = "https://fivev.io"

CSS = """:root{color-scheme:light dark;--bg:light-dark(#fff,#0f1720);--ink:light-dark(#121212,#eef2f6);--mute:light-dark(#4a535a,#a9b6c2);--rule:light-dark(#d4dde2,#283544);--panel:light-dark(#e8eefb,#162233);--acc:light-dark(#2563eb,#6d9cff)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 Inter,system-ui,sans-serif;overflow-x:clip}
nav{border-bottom:1px solid var(--rule);padding:12px max(5vw,16px)}
.navin{max-width:1240px;margin:0 auto;display:flex;align-items:center;gap:16px;flex-wrap:wrap}
.brand{display:inline-flex;align-items:center;gap:10px;font-weight:700;font-size:19px;text-decoration:none;color:var(--ink)}
.brand img{height:32px;width:auto}
.tab{display:inline-block;width:14px;height:22px;background:var(--acc)}
.navin .sp{margin-left:auto;display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.navin .sp a{color:var(--mute);text-decoration:none;font-size:15px}
.btn{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;background:var(--acc);color:#fff!important;text-decoration:none;font-weight:600;font-size:15px;border-radius:2px}
main{max-width:760px;margin:0 auto;padding:clamp(32px,6vw,72px) max(5vw,16px)}
main.wide{max-width:1240px}
h1,h2,h3{font-family:"Source Serif 4",Georgia,serif;letter-spacing:-.02em;line-height:1.12;text-wrap:balance}
h1{font-size:clamp(32px,5vw,48px);margin:0 0 12px}
h2{font-size:24px;margin:36px 0 8px}
h3{font-size:20px;margin:0 0 6px}
p,li{color:var(--mute)}
a{color:var(--ink)}
.meta{font-size:14px;color:var(--mute);margin-bottom:28px}
.tag{display:inline-block;font-size:13px;font-weight:600;color:var(--acc);margin-right:10px}
article strong{color:var(--ink)}
article blockquote{margin:24px 0;padding:4px 0 4px 18px;border-left:3px solid var(--acc)}
article code{font-size:15px;background:var(--panel);padding:1px 5px;border-radius:2px;overflow-wrap:anywhere}
article pre{overflow-x:auto;background:var(--panel);padding:14px}
.list{border-top:2px solid var(--ink);display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
.item{padding:24px 28px 26px 0;border-bottom:1px solid var(--rule);display:flex;flex-direction:column;gap:8px}
.item:nth-child(even){padding-left:28px;border-left:1px solid var(--rule)}
.item a{text-decoration:none}
.item a:hover h3{text-decoration:underline}
.item p{font-size:15px;margin:0}
.cta{margin-top:48px;padding:24px;border:1px solid var(--rule);display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}
.cta p{margin:0;color:var(--ink);font-weight:600}
footer{border-top:1px solid var(--rule);padding:24px max(5vw,16px);font-size:14px;color:var(--mute)}
footer div{max-width:1240px;margin:0 auto;display:flex;gap:18px;flex-wrap:wrap}
footer a{color:var(--mute)}
a:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
@media(max-width:700px){.list{grid-template-columns:minmax(0,1fr)}.item:nth-child(even){padding-left:0;border-left:0}.navin .sp a:not(.btn){display:none}}"""

LOGO = ('<img src="/brand/logo.png" alt="" '
        "onerror=\"this.replaceWith(Object.assign(document.createElement('span'),{className:'tab'}))\">")


def page(title, desc, path, body, wide=False, extra_head="", noindex=False):
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}{path}">{robots}
<link rel="icon" href="/brand/logo.png" type="image/png"><link rel="apple-touch-icon" href="/brand/logo.png">
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}"><meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{SITE}/og.png"><meta name="twitter:card" content="summary_large_image">
{extra_head}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Source+Serif+4:opsz,wght@8..60,600&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<nav><div class="navin"><a class="brand" href="/">{LOGO}FiveV</a>
<div class="sp"><a href="/#workshop">Services</a><a href="/#results">Results</a><a href="/insights">Insights</a><a href="/#scorecard" style="color:var(--acc);font-weight:600">Free AI scorecard</a><a class="btn" href="/#contact">Book a briefing</a></div></div></nav>
<main{' class="wide"' if wide else ''}>
{body}
</main>
<footer><div><span>© {datetime.now().year} FiveV</span><a href="/">Home</a><a href="/insights">Insights</a><a href="/civicreport/sms">CivicReport SMS</a><a href="/privacy">Privacy</a><span>support@fivev.io</span></div></footer>
</body></html>
"""


def tags(a):
    return "".join(f'<span class="tag">{html.escape(t)}</span>' for t in a["tags"])


def normalise(md):
    """Turn bold-only lines into headings and give lists the blank line Markdown needs."""
    out = []
    for line in md.splitlines():
        s = line.strip()
        if re.fullmatch(r"\*\*[^*]+\*\*", s):
            out += ["", "## " + s.strip("*").strip(), ""]
            continue
        if re.match(r"^(\*|-|\d+\.)\s+", s) and out and out[-1].strip() and not re.match(r"^(\*|-|\d+\.)\s+", out[-1].strip()):
            out.append("")
        out.append(re.sub(r"^(\d+\.)\s{2,}", r"\1 ", re.sub(r"^\*\s{2,}", "* ", s)) if re.match(r"^(\*|\d+\.)\s", s) else line)
    return "\n".join(out)


def build_articles():
    (PUB / "insights").mkdir(exist_ok=True)
    for a in ARTICLES:
        content = markdown.markdown(normalise(a["content"]), extensions=["sane_lists"])
        iso = datetime.strptime(a["date"], "%b %d, %Y").date().isoformat()
        ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": a["title"],
                         "datePublished": iso, "author": {"@type": "Organization", "name": "FiveV"},
                         "publisher": {"@type": "Organization", "name": "FiveV"},
                         "mainEntityOfPage": f"{SITE}/insights/{a['slug']}"})
        body = f"""<article>
<div>{tags(a)}</div>
<h1>{html.escape(a['title'])}</h1>
<p class="meta">{html.escape(a['date'])} · {html.escape(a['readTime'])}</p>
{content}
</article>
<div class="cta"><p>Want to know which AI bets are worth funding in your business?</p><a class="btn" href="/#scorecard">Take the 5-minute AI scorecard</a></div>"""
        out = page(f"{a['title']} | FiveV", a["summary"], f"/insights/{a['slug']}", body,
                   extra_head=f'<script type="application/ld+json">{ld}</script>')
        (PUB / "insights" / f"{a['slug']}.html").write_text(out, encoding="utf-8")

    items = "".join(f"""<div class="item"><div>{tags(a)}</div><a href="/insights/{a['slug']}"><h3>{html.escape(a['title'])}</h3></a>
<p>{html.escape(a['summary'])}</p><p class="meta" style="margin:0">{html.escape(a['date'])} · {html.escape(a['readTime'])}</p></div>"""
                    for a in ARTICLES)
    body = f"""<h1>Insights</h1>
<p style="max-width:62ch;margin-bottom:32px">Practical notes on AI strategy, agentic systems and AI governance, from building them in real enterprises.</p>
<div class="list">{items}</div>"""
    (PUB / "insights.html").write_text(
        page("Insights | FiveV", "Practical notes on AI strategy, agentic systems and AI governance.", "/insights", body, wide=True),
        encoding="utf-8")


def build_static():
    privacy = """<h1>Privacy</h1><p class="meta">Last updated: November 28, 2026</p>
<p>This policy covers the FiveV website at fivev.io. The Civic Report SMS service has its own <a href="https://civic-report-afcfa.web.app/privacy">privacy policy</a>.</p>
<h2>What we collect</h2><p>When you send the contact form, we receive the name, work email, company, practice of interest and message you enter. The AI readiness scorecard runs entirely in your browser; your answers are not sent to us unless you choose to include them in a message.</p>
<h2>How we use it</h2><p>Only to reply to your request and, if you engage FiveV, to run that engagement. We do not sell your information, and we do not add you to marketing lists without asking.</p>
<h2>Service providers</h2><p>The site is hosted on Google Firebase. Form messages are delivered by email through our mail provider, Hostinger. Fonts are served by Google Fonts.</p>
<h2>Retention and your choices</h2><p>We keep enquiry emails for as long as they are needed to respond and for ordinary business records. To ask what we hold about you, or to have it deleted, email support@fivev.io.</p>
<h2>Cookies</h2><p>The site sets no cookies of its own and uses no advertising or tracking scripts.</p>
<h2>Contact</h2><p>support@fivev.io</p>"""
    (PUB / "privacy.html").write_text(page("Privacy | FiveV", "How FiveV handles information sent through fivev.io.", "/privacy", privacy), encoding="utf-8")
    nf = """<h1>That page has moved</h1><p>The FiveV site has been rebuilt, and this address is no longer in use.</p><p><a class="btn" href="/">Go to the home page</a></p>"""
    (PUB / "404.html").write_text(page("Page not found | FiveV", "Page not found.", "/404", nf, noindex=True), encoding="utf-8")


def build_sitemap():
    urls = ["/", "/insights", "/privacy"] + [f"/insights/{a['slug']}" for a in ARTICLES]
    body = "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls)
    (PUB / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n',
        encoding="utf-8")


if __name__ == "__main__":
    build_articles()
    build_static()
    build_sitemap()
    print(f"Built {len(ARTICLES)} articles, insights index, privacy, 404 and sitemap.")
