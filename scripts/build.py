#!/usr/bin/env python3
"""Build every page of fivev.io into public/.

    pip install markdown
    python3 scripts/build.py

Sources:
  src/partials/*.html     homepage sections and shared visuals (hand-edited HTML)
  content/insights.json   articles (Markdown in "content")
  this file               page copy for services, track record, scorecard, contact
Shared styles and scripts live in public/assets/.
"""
import hashlib
import html
import json
import pathlib
import re
from datetime import date, datetime

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / "public"
PART = ROOT / "src" / "partials"
SITE = "https://fivev.io"
TODAY = date.today().isoformat()
TAGLINE = "Pick it. Prove it. Govern it."
ARTICLES = json.loads((ROOT / "content" / "insights.json").read_text(encoding="utf-8"))
SITEMAP = []

ORG = {
    "@context": "https://schema.org",
    "@type": "ProfessionalService",
    "@id": f"{SITE}/#org",
    "name": "FiveV",
    "url": SITE + "/",
    "logo": f"{SITE}/brand/fivev-logo-512.png",
    "image": f"{SITE}/og.png",
    "slogan": TAGLINE,
    "description": ("FiveV is an independent, operator-led AI advisory practice offering AI strategy, implementation planning, partner selection and AI governance. "
                    "It helps leadership teams choose where AI pays off, build AI reasoning into the workflows that matter "
                    "and govern it from day one, with people in charge. Engagements are led by an operator who has held the Chief Data & AI Officer seat."),
    "email": "support@fivev.io",
    "areaServed": [{"@type": "Country", "name": "United States"}, "Worldwide (remote)"],
    "knowsAbout": ["AI strategy", "AI governance", "AI implementation planning", "AI vendor selection", "AI delivery assurance", "Agentic AI", "Generative AI", "AI readiness",
                   "Responsible AI", "NIST AI Risk Management Framework", "ISO/IEC 42001", "EU AI Act",
                   "Data platforms", "Fractional Chief AI Officer"],
}


def esc(s):
    return html.escape(s, quote=True)


def part(name):
    return (PART / f"{name}.html").read_text(encoding="utf-8")


# ---------------------------------------------------------------- services data
SERVICES = [
    dict(slug="ai-portfolio-workshop", desc="AI Portfolio Workshop: a half-day session where your leadership team tests every AI idea and leaves with the three projects worth funding.", stage="AI Strategy", name="AI Portfolio Workshop", short="Half day",
         title="AI Portfolio Workshop: thirty AI ideas in, three funded projects out",
         lede="Most companies should fund three AI projects, not thirty. In half a day, every AI idea, pilot and vendor pitch on your table faces four tests, and your leadership team leaves with the three worth funding and a clear reason for every no.",
         one="Your leadership team narrows every AI idea to the three worth funding.",
         who=["Leadership teams with more AI ideas and pilots than budget", "CEOs who need one agreed AI agenda across the executive team", "Companies about to sign a large AI platform contract"],
         get=["A ranked shortlist of the three AI projects to fund", "A one-page charter per project: problem, fix, owner, 90-day measure, risk tier and stop rule", "A parked list, with the reason each idea waits", "A clear next step for each funded project"],
         facts=[("Format", "Half day, on site or remote"), ("Who attends", "CEO and executive team, 6 to 12 people"), ("Preparation", "One list of current AI ideas, pilots and proposals"), ("Fee", "Fixed")],
         how=("Four tests, thirty ideas in, three out", "funnel")),
    dict(slug="ai-priorities-sprint", desc="AI Priorities Sprint: a fixed-fee, three-week engagement that delivers an AI opportunity map, ROI cases and a 12-month roadmap.", stage="AI Strategy", name="AI Priorities Sprint", short="3 weeks",
         title="AI Priorities Sprint: a funded AI roadmap in three weeks",
         lede="A fixed-fee, three-week engagement that ends with the decision most companies never make: which AI projects to fund, which to stop, and what controls each one needs.",
         one="Opportunity map, ROI cases, a 12-month roadmap and a risk tier for each funded project.",
         who=["Companies ready to commit budget to AI this year", "Leaders who need a board-ready AI plan", "Teams with pilots that never reached production"],
         get=["An opportunity map of every AI idea, scored on value, data readiness and risk", "ROI cases for the top three", "A 12-month roadmap with owners and success measures", "A governance tier for each funded project", "A board-ready readout"],
         facts=[("Duration", "3 weeks"), ("Fee", "Fixed, agreed before work starts"), ("Led by", "The principal, throughout"), ("You keep", "Map, ROI cases, roadmap and governance starter kit")],
         how=("Week by week", "weeks")),
    dict(slug="ai-for-the-board", desc="AI for the Board: a 90-minute briefing on AI value, risk and oversight for directors, built around your company's own AI portfolio.", stage="AI Strategy", name="AI for the Board", short="90 min",
         title="AI for the Board: AI value, risk and oversight for directors",
         lede="A 90-minute briefing that gives directors a plain-language view of AI value and risk, built around your company's own AI portfolio, and the questions to put to management.",
         one="Directors' briefing on AI value, risk and the questions to put to management.",
         who=["Boards and audit or risk committees", "Chairs preparing for an AI strategy discussion", "Companies whose regulators or investors are asking about AI"],
         get=["A plain-language view of where AI creates value and risk in your business", "The questions directors should ask management, and what good answers sound like", "A view of your current AI use and its risk tiers", "A one-page follow-up for the board pack"],
         facts=[("Duration", "90 minutes, plus a preparation call"), ("Audience", "Board or committee"), ("Preparation", "Short interview with the CEO or CIO"), ("Fee", "Fixed")],
         how=None),
    dict(slug="ai-strategy", desc="AI strategy consulting: portfolio reviews, data readiness and independent vendor choices that keep your AI agenda focused and defensible.", stage="AI Strategy", name="AI Strategy Advisory", short="Quarterly",
         title="AI Strategy Advisory: an AI agenda you can defend",
         lede="Keep your AI portfolio focused as new ideas, vendors and models arrive: regular reviews, data and platform readiness, and investment cases the executive committee can approve.",
         one="Portfolio reviews, data readiness and investment cases as ideas and vendors arrive.",
         who=["Executive teams who have finished an initial AI plan and need to keep it current", "CIOs and CDOs weighing platform and vendor choices", "PE operating partners standardising AI across a portfolio"],
         get=["Quarterly AI portfolio reviews: what to add, stop or scale", "Data and platform readiness assessment", "Investment cases for the executive committee", "Independent vendor and platform choices, with any partner fees disclosed up front"],
         facts=[("Duration", "4 to 6 weeks, or quarterly"), ("Led by", "The principal"), ("Works with", "CEO, CIO, CDO, CFO"), ("Fee", "Fixed per engagement or quarter")],
         how=None),
    dict(slug="ai-implementation-planning", stage="AI Implementation Advisory", name="AI Implementation Planning", short="4–6 weeks",
         desc="AI implementation planning: design where AI reasoning fits your workflows and get a build plan, budget and KPIs any partner can deliver.",
         title="AI Implementation Planning: a build plan any partner can deliver",
         lede="Today's AI can reason: read context, weigh options and decide the next step. FiveV designs where that reasoning fits your workflows, with people approving what matters, and turns it into a plan, budget and KPIs that your team or any partner can deliver.",
         one="Where AI reasoning fits your workflows, turned into a plan, budget and KPIs.",
         who=["Companies with a funded AI project and no clear build plan", "Teams whose pilots stalled before production", "Leaders about to brief vendors or an internal team"],
         get=["Target workflow design: where agents reason and act, and where people approve", "Solution architecture and data readiness review", "Build plan, budget, timeline and KPIs", "Work Before AI teardown: one day per process to remove waste before adding AI", "A requirements pack ready for partner selection"],
         facts=[("Duration", "4 to 6 weeks"), ("Output", "Plan, architecture, budget, KPIs"), ("Built by", "Your team or a vetted partner"), ("Fee", "Fixed")],
         how=None),
    dict(slug="ai-partner-selection", stage="AI Implementation Advisory", name="AI Partner and Platform Selection", short="3–6 weeks",
         desc="AI partner and platform selection: an independent shortlist, RFP and scored evaluation, with contract terms that tie payment to results.",
         title="AI Partner and Platform Selection: choose who builds it, on evidence",
         lede="Pick the platform and delivery partner on evidence, not demos. FiveV runs the shortlist, RFP and scored evaluation, and helps you set contract terms that tie payment to results.",
         one="Shortlist, RFP and scored evaluation of AI platforms and delivery partners.",
         who=["Companies choosing between AI platforms or vendors", "Teams with an RFP to run and little time", "Leaders who want an independent view before signing"],
         get=["Requirements and weighted evaluation criteria", "A shortlist from the market and FiveV's partner network", "RFP and structured demos using your own data", "A scored comparison and a clear recommendation", "Contract terms: milestones, KPIs, IP and data rights"],
         facts=[("Duration", "3 to 6 weeks"), ("Output", "Scored recommendation"), ("Independence", "Any partner fees disclosed up front"), ("Fee", "Fixed")],
         how=None),
    dict(slug="ai-governance", desc="AI governance consulting: AI policy, inventory, risk tiers and board reporting, aligned with NIST AI RMF, ISO/IEC 42001 and the EU AI Act.", stage="AI Governance & Leadership", name="AI Governance", short="4–6 weeks",
         title="AI Governance consulting: controls sized to the risk",
         lede="Most AI governance either blocks everything or controls nothing. FiveV tiers each AI system by what it can affect, then applies just enough control, so low-risk tools move fast and high-risk agents get human approval built in.",
         one="AI policy, inventory and risk tiers, approval points and board reporting.",
         who=["Boards and executives asking how AI is controlled", "Risk, compliance and legal leaders", "Companies in regulated industries such as banking, lending and healthcare"],
         get=["AI policy and acceptable-use standards people actually follow", "An inventory of AI systems and agents in use, including vendor AI", "Risk tiers with approval points, monitoring and incident response", "Board and audit-committee reporting", "Alignment with the NIST AI Risk Management Framework, ISO/IEC 42001 and the EU AI Act"],
         facts=[("Duration", "4 to 6 weeks"), ("Output", "Policy, inventory, tiers, reporting"), ("Frameworks", "NIST AI RMF, ISO/IEC 42001, EU AI Act"), ("Fee", "Fixed")],
         how=("Three risk tiers", "ladder")),
    dict(slug="ai-delivery-assurance", stage="AI Implementation Advisory", name="AI Delivery Assurance", short="During the build",
         desc="AI delivery assurance: independent senior oversight of your AI build, with checkpoint, quality and governance reviews through go-live.",
         title="AI Delivery Assurance: independent oversight while partners build",
         lede="An independent senior check on your AI build. FiveV reviews progress, quality and controls at each checkpoint, so problems surface early and go-live is earned.",
         one="Independent checkpoint, quality and governance reviews while your partner builds.",
         who=["Companies with an AI build underway", "Boards and sponsors who want independent assurance", "Teams managing more than one vendor"],
         get=["Checkpoint reviews against the plan and KPIs", "Architecture, quality and security reviews", "Governance checks before each release", "Go-live readiness assessment", "Plain reporting to sponsors and the board"],
         facts=[("Duration", "For the length of the build"), ("Cadence", "Agreed checkpoint reviews"), ("Reports to", "Sponsor or steering committee"), ("Fee", "Fixed monthly")],
         how=None),
    dict(slug="fractional-chief-ai-officer", desc="Fractional Chief AI Officer: senior AI leadership a set number of days a month to own the roadmap, steer delivery and brief the board.", stage="AI Governance & Leadership", name="Fractional Chief AI Officer", short="Monthly",
         title="Fractional Chief AI Officer: senior AI leadership without a full-time hire",
         lede="Senior AI leadership for a set number of days each month: own the AI roadmap, steer delivery, chair AI governance and brief the board.",
         one="Senior AI leadership a few days a month: roadmap, delivery, governance and the board.",
         who=["Mid-size companies not ready for a full-time Chief AI Officer", "Companies between AI leaders", "PE-backed businesses that need AI leadership quickly"],
         get=["Ownership of the AI roadmap and portfolio", "Oversight of delivery teams and vendors", "Chairing of the AI governance forum", "Regular board and executive briefings", "Coaching for the internal team that will take over"],
         facts=[("Model", "Monthly retainer"), ("Time", "A set number of days each month"), ("Reports to", "CEO or COO"), ("Fee", "Fixed monthly")],
         how=None),
]
SVC = {s["slug"]: s for s in SERVICES}

# ---------------------------------------------------------------- page shell
MARK = ('<svg class="logo" viewBox="0 0 88 74" width="34" height="29" aria-hidden="true" focusable="false">'
        + "".join(f'<rect x="{i*19}" y="{74-h}" width="12" height="{h}" rx="6" fill="{"#06B6D4" if i == 2 else "currentColor"}"/>'
                  for i, h in enumerate([74, 56, 38, 56, 74])) + "</svg>")


def nav():
    groups = []
    for stage, _ in STAGES:
        groups.append(f"<span>{esc(stage)}</span>" + "".join(
            f'<a href="/services/{s["slug"]}">{esc(s["name"])}</a>' for s in SERVICES if s["stage"] == stage))
    logo = MARK
    return f"""<nav><div class="navin">
<a class="brand" href="/" aria-label="FiveV home">{logo}FiveV</a>
<div class="links"><details class="dd"><summary>Services</summary><div class="ddm">
<a href="/services" class="all">All services</a>
{"".join(groups)}</div></details><a href="/track-record">Track record</a><a href="/insights">Insights</a><a href="/scorecard" class="free">Free AI scorecard</a></div>
<a class="btn" href="/contact">Book a briefing</a>
</div></nav>"""


def footer():
    svc = "".join(f'<a href="/services/{s["slug"]}">{esc(s["name"])}</a>' for s in SERVICES)
    return f"""<footer>
<div class="foot">
<div class="col"><a class="brand" href="/" style="color:var(--ink)">{MARK}FiveV</a><p class="tagline">{TAGLINE}</p><p>Independent, operator-led AI advisory. We advise, plan and oversee; your team or a vetted partner builds.</p></div>
<div class="col"><h4>Services</h4>{svc}</div>
<div class="col"><h4>Company</h4><a href="/track-record">Track record</a><a href="/insights">Insights</a><a href="/scorecard">AI readiness scorecard</a><a href="/contact">Contact</a><a href="/civicreport/sms">CivicReport SMS</a><a href="/privacy">Privacy</a><a href="#" id="fv-cookies">Cookie settings</a><p>support@fivev.io</p></div>
</div>
<p class="copy">© {date.today().year} FiveV. All rights reserved.</p>
</footer>"""


BUBBLE = ('<a class="bubble" href="/scorecard"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/></svg>'
          '<span>Free AI scorecard</span></a>')


def crumbs(trail):
    items = [("Home", "/")] + trail
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}
    links = " / ".join(f'<a href="{u}">{esc(n)}</a>' if i < len(items) - 1 else f"<span>{esc(n)}</span>"
                       for i, (n, u) in enumerate(items))
    return f'<p class="crumbs">{links}</p>', ld


def asset(name):
    """URL with a content hash, so browsers fetch new styles and scripts after every deploy."""
    f = PUB / "assets" / name
    return f"/assets/{name}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"


def page(path, title, desc, body, *, schema=(), scripts=(), bubble=True, noindex=False, priority="0.7"):
    lds = [ORG] + list(schema)
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    js = "".join(f'<script src="{asset(s + ".js")}" defer></script>' for s in ("site",) + tuple(scripts))
    robots = '<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index, follow, max-image-preview:large">'
    out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/brand/favicon.svg" type="image/svg+xml"><link rel="icon" href="/brand/icon-96.png" sizes="96x96" type="image/png"><link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#0f172a"><link rel="apple-touch-icon" href="/brand/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="FiveV">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{asset("site.css")}">
{ld}
<script src="{asset("analytics.js")}"></script>
{js}
</head>
<body>
{nav()}
<main>
{body}
</main>
{footer()}
{BUBBLE if bubble else ""}
</body>
</html>
"""
    target = PUB / ("index.html" if path == "/" else path.strip("/") + ".html")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding="utf-8")
    if not noindex:
        SITEMAP.append((path, priority))


def bands(sections, first_tint=True):
    """Alternate tinted and white bands."""
    out = []
    for k, sec in enumerate(sections):
        tint = (k % 2 == 0) == first_tint
        sec = re.sub(r'^<section class="band( tint)?"', '<section class="band' + (" tint" if tint else "") + '"', sec.strip())
        out.append(sec)
    return "\n\n".join(out)


def cta_band(text="Start with a 30-minute AI briefing", sub="Bring your AI ideas, stalled pilots or board questions. Leave knowing where to focus first.", service=None):
    q = f"?service={esc(service)}" if service else ""
    return f"""<section class="band ctaband"><div class="wrap ctain"><div><h2>{esc(text)}</h2><p>{esc(sub)}</p></div>
<div class="ctabtns"><a class="btn" href="/contact{q}">Book a briefing</a><a class="btn ghost" href="/scorecard">Take the AI scorecard</a></div></div></section>"""


# ---------------------------------------------------------------- pages
def faq_schema():
    f = part("faq")
    qa = re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", f, re.S)
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": html.unescape(q), "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub("<[^>]+>", "", a))}}
        for q, a in qa]}


STAGES = [("AI Strategy", "Decide where AI pays off"), ("AI Implementation Advisory", "Plan it, choose who builds it, oversee delivery"), ("AI Governance & Leadership", "Keep AI accountable and on course")]


def journey(title="Services", sub="We advise, plan and oversee. Your team or a vetted partner builds."):
    cols = []
    for k, (stage, d) in enumerate(STAGES):
        items = "".join(f'<a class="jit" href="/services/{s["slug"]}"><span>{esc(s["name"])}</span><em>{esc(s["short"])}</em></a>'
                        for s in SERVICES if s["stage"] == stage)
        note = '<p class="jnote">Most clients start with a workshop or sprint.</p>' if k == len(STAGES) - 1 else ""
        cols.append(f'<div class="jcol"><div class="jh"><i>{k + 1}</i><div><b>{esc(stage)}</b><span>{esc(d)}</span></div></div>{items}{note}</div>')
    return f'''<section class="band" id="services"><div class="wrap">
<div class="sechead"><h2>{esc(title)}</h2><p>{esc(sub)}</p></div>
<div class="journey">{"".join(cols)}</div>
</div></section>'''


def home():
    hero = part("hero").replace('href="#scorecard"', 'href="/scorecard"').replace('href="#contact"', 'href="/contact"')
    results = part("results").replace("<h2>Track record</h2>", '<h2><a class="hlink" href="/track-record">Track record</a></h2>')
    results = results.replace('<div class="seat">', '<p class="more"><a href="/track-record">Full track record and credentials →</a></p>\n<div class="seat">')
    body = hero + "\n" + bands([part("problems"), journey(), results, part("faq")]) + "\n" + cta_band()
    web = {"@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE}/#website", "url": SITE + "/", "name": "FiveV",
           "publisher": {"@id": f"{SITE}/#org"}}
    page("/", "FiveV | Independent AI strategy, planning and governance advisory",
         "Put AI reasoning to work in your business, with people in charge. Independent, operator-led AI strategy, planning and governance for leadership teams.",
         body, schema=[web, faq_schema()], priority="1.0")


def services_index():
    cr, ld = crumbs([("Services", "/services")])
    cards = "".join(f"""<a class="svcard" href="/services/{s['slug']}"><span class="stage">{esc(s['stage'])}</span><h3>{esc(s['name'])}</h3><p>{esc(s['one'])}</p><span class="chip">{esc(s['short'])}</span></a>"""
                    for s in SERVICES)
    body = f"""<section class="band pagehero"><div class="wrap">{cr}<h1>AI consulting services</h1>
<p class="lead">Independent AI advice, from a half-day workshop to an ongoing fractional role. FiveV advises, plans and oversees; your team or a vetted partner builds, and any partner fees are disclosed up front.</p></div></section>
{bands([journey("Three practices")])}
<section class="band"><div class="wrap"><div class="sechead"><h2>Every service</h2><p>Fixed scope and fee, agreed before work starts.</p></div><div class="svcgrid">{cards}</div></div></section>
{cta_band()}"""
    items = {"@context": "https://schema.org", "@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/services/{s['slug']}", "name": s["name"]} for i, s in enumerate(SERVICES)]}
    page("/services", "AI consulting services | FiveV",
         "Independent AI advisory services: AI strategy, implementation planning, partner and platform selection, AI governance, delivery assurance and fractional Chief AI Officer.",
         body, schema=[ld, items], priority="0.9")


def meta_desc(text, limit=158):
    """Whole sentences up to the limit, so search snippets never end mid-thought."""
    out = ""
    for sent in re.split(r"(?<=[.!?])\s+", text):
        if len(out) + len(sent) + 1 > limit:
            break
        out = (out + " " + sent).strip()
    return out or text[:limit - 1].rsplit(" ", 1)[0] + "…"


def service_page(s):
    cr, ld = crumbs([("Services", "/services"), (s["name"], f"/services/{s['slug']}")])
    who = "".join(f"<li>{esc(x)}</li>" for x in s["who"])
    get = "".join(f"<li>{esc(x)}</li>" for x in s["get"])
    facts = "".join(f"<div><span>{esc(k)}</span><b>{esc(v)}</b></div>" for k, v in s["facts"])
    secs = []
    if s["slug"] == "ai-portfolio-workshop":
        secs.append(f'<div class="wrap">{part("exhibit-map")}</div>')
    if s["how"]:
        h2, visual = s["how"]
        extra = ('<p class="note" style="margin-top:10px">Illustrative counts. Each funded project gets a one-page charter.</p>' if visual == "funnel" else
                 '<p class="std">Aligned with NIST AI RMF, ISO/IEC 42001 and the EU AI Act.</p>' if visual == "ladder" else "")
        secs.append(f'<div class="wrap"><div class="sechead"><h2>{esc(h2)}</h2><p></p></div>{part(visual)}{extra}</div>')
    how = "".join(f'<section class="band{" tint" if k % 2 else ""}">{x}</section>' for k, x in enumerate(secs))
    rel_tint = " tint" if len(secs) % 2 else ""
    related = [x for x in SERVICES if x["slug"] != s["slug"]][:0]
    same = [x for x in SERVICES if x["slug"] != s["slug"]]
    nxt = "".join(f'<a class="jit" href="/services/{x["slug"]}"><span>{esc(x["name"])}</span><em>{esc(x["short"])}</em></a>' for x in same[:4])
    body = f"""<section class="band pagehero"><div class="wrap">{cr}<p class="kicker">{esc(s['stage'])} · {esc(s['short'])}</p><h1>{esc(s['title'])}</h1>
<p class="lead">{esc(s['lede'])}</p>
<div class="cta"><a class="btn" href="/contact?service={esc(s['name'])}">Book a briefing about this</a><a class="btn ghost" href="/scorecard">Take the AI scorecard</a></div>
<div class="facts">{facts}</div></div></section>
<section class="band tint"><div class="wrap two">
<div><h2>Who it's for</h2><ul class="ticks">{who}</ul></div>
<div><h2>What you get</h2><ul class="ticks">{get}</ul></div>
</div></section>
{how}
<section class="band{rel_tint}"><div class="wrap"><div class="sechead"><h2>Related services</h2><p><a href="/services">All services →</a></p></div><div class="related">{nxt}</div></div></section>
{cta_band(f"Talk about {s['name']}", service=s['name'])}"""
    svc_ld = {"@context": "https://schema.org", "@type": "Service", "name": s["name"], "serviceType": s["name"],
              "description": s["lede"], "provider": {"@id": f"{SITE}/#org"}, "url": f"{SITE}/services/{s['slug']}",
              "areaServed": ORG["areaServed"], "audience": {"@type": "BusinessAudience", "name": "; ".join(s["who"])}}
    page(f"/services/{s['slug']}", f"{s['name']} | FiveV", s.get("desc") or meta_desc(s["lede"]), body, schema=[ld, svc_ld],
         scripts=("map",) if s["slug"] == "ai-portfolio-workshop" else (), priority="0.8")


def track_record():
    cr, ld = crumbs([("Track record", "/track-record")])
    r = part("results")
    r = r.replace("<details>", "<details open>").replace('<div class="sechead"><h2>Track record</h2>', '<div class="sechead" hidden><h2>Track record</h2>')
    body = f"""<section class="band pagehero"><div class="wrap">{cr}<h1>Track record</h1>
<p class="lead">More than 20 years of data, analytics and AI programmes, led as a data and AI executive. Clients are not named; details are shared under NDA on request.</p></div></section>
{r.replace('class="band tint"','class="band"')}
{cta_band()}"""
    page("/track-record", "Track record: data and AI results | FiveV",
         "20+ years of data and AI leadership: a $100M+ revenue opportunity enabled by data, 40% productivity from agentic workflows, and AI-native software delivery.",
         body, schema=[ld], priority="0.8")


def scorecard():
    cr, ld = crumbs([("AI readiness scorecard", "/scorecard")])
    sec = part("scorecard")
    inner = sec[sec.index('<div class="score">'):sec.rindex("</div></section>")]
    inner = inner.replace('<a class="btn" href="#contact" id="recBtn">Discuss your result</a>', "")
    lead = """<form id="leadForm" class="leadf" hidden novalidate>
<b>Get a written read-out</b><p>We'll send a short read-out of your result and the first step we'd take, within one business day.</p>
<label for="lnm">Name<input id="lnm" name="name" autocomplete="name" required></label>
<label for="lem">Work email<input id="lem" name="email" type="email" autocomplete="email" required></label>
<label for="lco">Company<input id="lco" name="company" autocomplete="organization" required></label>
<label for="lnote">Anything we should know? (optional)<textarea id="lnote" rows="2" maxlength="800"></textarea></label>
<div style="position:absolute;left:-9999px" aria-hidden="true"><label for="lweb">Website<input id="lweb" name="website" tabindex="-1" autocomplete="off"></label></div>
<button class="btn" type="submit">Send me the read-out</button><p class="sent" id="leadOut" aria-live="polite"></p></form>"""
    inner = inner.replace('<button class="reset" type="button" id="reset">Clear answers</button>', '<button class="reset" type="button" id="reset">Clear answers</button>' + lead)
    body = f"""<section class="band pagehero"><div class="wrap">{cr}<h1>AI readiness scorecard</h1>
<p class="lead">Ten questions, five minutes. See where you stand on AI strategy, enablement and governance, and which gap to close first. Your answers stay in your browser unless you ask for a read-out.</p></div></section>
<section class="band tint" id="scorecard"><div class="wrap">{inner}</div></section>"""
    quiz = {"@context": "https://schema.org", "@type": "WebApplication", "name": "FiveV AI readiness scorecard", "url": f"{SITE}/scorecard",
            "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "description": "A free 10-question AI readiness assessment covering AI strategy, enablement and governance.", "provider": {"@id": f"{SITE}/#org"}}
    page("/scorecard", "Free AI readiness scorecard | FiveV",
         "Free 10-question AI readiness assessment. Score your AI strategy, enablement and governance and see which gap to close first.",
         body, schema=[ld, quiz], scripts=("scorecard",), bubble=False, priority="0.9")


def contact():
    cr, ld = crumbs([("Contact", "/contact")])
    sec = part("contact")
    inner = sec[sec.index('<div class="wrap contact">'):sec.rindex("</section>")]
    inner = inner.replace("<h2>Start with a 30-minute AI briefing</h2>", "")
    opts = "".join(f"<option>{esc(s['name'])}</option>" for s in SERVICES)
    inner = re.sub(r'<select id="pr" name="practice">.*?</select>',
                   f'<select id="pr" name="practice">{opts}<option>Not sure yet</option></select>', inner, flags=re.S)
    body = f"""<section class="band pagehero"><div class="wrap">{cr}<h1>Book a 30-minute AI briefing</h1>
<p class="lead">A focused conversation with the principal, not a sales team. Bring your AI ideas, stalled pilots or board questions.</p></div></section>
<section class="band tint">{inner}</section>
{bands([part('faq')], first_tint=False)}"""
    page("/contact", "Book an AI briefing | FiveV",
         "Book a 30-minute AI briefing with FiveV. Reply within one business day; fixed-scope proposal within a week if it's a fit.",
         body, schema=[ld, faq_schema()], bubble=False, priority="0.8")


# ---------------------------------------------------------------- insights
def normalise(md):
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


def itags(a):
    return "".join(f'<span class="itag">{esc(t)}</span>' for t in a["tags"])


def insights():
    for a in ARTICLES:
        cr, ld = crumbs([("Insights", "/insights"), (a["title"], f"/insights/{a['slug']}")])
        iso = datetime.strptime(a["date"], "%b %d, %Y").date().isoformat()
        art = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["summary"],
               "datePublished": iso, "dateModified": iso, "author": {"@id": f"{SITE}/#org"}, "publisher": {"@id": f"{SITE}/#org"},
               "image": f"{SITE}/og.png", "mainEntityOfPage": f"{SITE}/insights/{a['slug']}", "keywords": ", ".join(a["tags"])}
        content = markdown.markdown(normalise(a["content"]), extensions=["sane_lists"])
        body = f"""<section class="band"><div class="wrap narrow"><article class="prose">{cr}<div>{itags(a)}</div>
<h1>{esc(a['title'])}</h1><p class="imeta">{esc(a['date'])} · {esc(a['readTime'])} · FiveV</p>
{content}</article>
<div class="icta"><p>Which AI projects are worth funding in your business?</p><a class="btn" href="/scorecard">Take the 5-minute AI scorecard</a></div></div></section>"""
        page(f"/insights/{a['slug']}", f"{a['title']} | FiveV", a["summary"][:158], body, schema=[ld, art], priority="0.6")
    cr, ld = crumbs([("Insights", "/insights")])
    items = "".join(f"""<div class="iitem"><div>{itags(a)}</div><a href="/insights/{a['slug']}"><h3>{esc(a['title'])}</h3></a>
<p>{esc(a['summary'])}</p><p class="imeta">{esc(a['date'])} · {esc(a['readTime'])}</p></div>""" for a in ARTICLES)
    body = f"""<section class="band pagehero"><div class="wrap">{cr}<h1>Insights</h1>
<p class="lead">Practical notes on AI strategy, agentic systems and AI governance, from building them in real enterprises.</p></div></section>
<section class="band tint"><div class="wrap"><div class="ilist">{items}</div></div></section>
{cta_band()}"""
    page("/insights", "Insights on AI strategy and governance | FiveV",
         "Practical notes on AI strategy, agentic AI, conversational analytics and AI governance for enterprise leaders.", body, schema=[ld], priority="0.7")


def static():
    cr, ld = crumbs([("Privacy", "/privacy")])
    body = f"""<section class="band"><div class="wrap narrow prose">{cr}<h1>Privacy</h1><p class="imeta">Last updated: November 29, 2026</p>
<p>This policy covers the FiveV website at fivev.io. The Civic Report SMS service has its own <a href="https://civic-report-afcfa.web.app/privacy">privacy policy</a>.</p>
<h2>What we collect</h2><p>We use Google Analytics to count visits and see which pages and actions are used, for example how many people complete the scorecard or request a briefing. When you send the contact form, we receive the name, work email, company, service of interest and message you enter. The AI readiness scorecard runs in your browser; your answers are only sent to us if you ask for a written read-out.</p>
<h2>How we use it</h2><p>Only to reply to your request and, if you engage FiveV, to run that engagement. We do not sell your information, and we do not add you to marketing lists without asking.</p>
<h2>Service providers</h2><p>The site is hosted on Google Firebase. Visit statistics are processed by Google Analytics. Messages are delivered by email through our mail provider, Hostinger. Fonts are served by Google Fonts.</p>
<h2>Retention and your choices</h2><p>We keep enquiry emails for as long as they are needed to respond and for ordinary business records. To ask what we hold about you, or to have it deleted, email support@fivev.io.</p>
<h2 id="cookies">Cookies and analytics</h2><p>With your consent where the law requires it, Google Analytics sets cookies (names starting with <code>_ga</code>) that tell us how many people visit, which pages they read, how they found the site, and which key actions they take, such as starting or completing the scorecard, opening a case study or requesting a briefing. We do not send your name, email or form contents to Google Analytics. Advertising features, Google signals and ad personalisation are turned off, and we use no advertising cookies.</p><p>Visitors in the European Economic Area, the UK and Switzerland are asked before any analytics cookies are set. Anyone can change their choice at any time with <a href="#" id="fv-cookies-2" onclick="window.fvCookieSettings&&fvCookieSettings();return false">Cookie settings</a>, also linked in the footer. You can also block analytics with your browser's privacy settings.</p>
<h2>Contact</h2><p>support@fivev.io</p></div></section>"""
    page("/privacy", "Privacy | FiveV", "How FiveV handles information sent through fivev.io.", body, schema=[ld], priority="0.2")
    body = """<section class="band pagehero"><div class="wrap"><h1>That page has moved</h1><p class="lead">The FiveV site has been rebuilt. Try one of these:</p>
<div class="cta"><a class="btn" href="/">Home</a><a class="btn ghost" href="/services">Services</a><a class="btn ghost" href="/insights">Insights</a></div></div></section>"""
    page("/404", "Page not found | FiveV", "Page not found.", body, noindex=True)


def seo_files():
    urls = "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n" for p, pr in SITEMAP)
    (PUB / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n', encoding="utf-8")
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot",
            "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot", "Googlebot"]
    robots = "# Search engines and AI assistants are welcome to read and cite this site.\n" + "".join(
        f"User-agent: {b}\nAllow: /\n\n" for b in bots) + "User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: https://fivev.io/sitemap.xml\n"
    (PUB / "robots.txt").write_text(robots, encoding="utf-8")
    svc = "\n".join(f"- [{s['name']}]({SITE}/services/{s['slug']}): {s['one']} ({s['short']})" for s in SERVICES)
    arts = "\n".join(f"- [{a['title']}]({SITE}/insights/{a['slug']}): {a['summary']}" for a in ARTICLES)
    llms = f"""# FiveV

> FiveV is an independent, operator-led AI advisory practice offering AI strategy, organised as three practices: AI Strategy, AI Implementation Advisory (implementation planning, partner and platform selection, delivery assurance) and AI Governance & Leadership. It helps leadership teams pick the few AI projects worth funding, put them into production and keep them under control. Tagline: "{TAGLINE}" Every engagement is led by an operator who has held the Chief Data & AI Officer seat, with 20+ years in enterprise data and AI.

Headline: "Put AI reasoning to work in your business, with people in charge." What is new about today's AI is reasoning: it can read context, weigh options and decide the next step, so it can take on judgment-heavy steps in workflows that rule-based automation never could, with people approving exceptions. On choosing projects, FiveV's view is that most companies should fund three AI projects, not thirty, and it tests every AI idea for four things: is it the real problem, would something simpler work, are the data and an owner ready, and can it be controlled and stopped.

Track record (clients unnamed): architected the data platform behind the industry's first addressable advertising system, which enabled a $100M+ revenue opportunity; agentic solutions that build AI reasoning into enterprise workflows, with people and AI agents working as one team, raising operational productivity 40%; an AI-native software delivery framework in which specialised agents take work from product intent to tested release; multi-million-dollar value from M&A data integration. Credentials include the UC Berkeley AI Leadership Accelerator (executive education, 2026), Google Cloud Professional Data Engineer and Palantir Foundry.

FiveV advises, plans and oversees; it does not build. Builds are done by the client's own team or a vetted partner from FiveV's network (onshore, nearshore or offshore, a best-shore model), with one senior lead accountable. Any partner fees are disclosed to the client up front and in writing. Contact: support@fivev.io or {SITE}/contact.

## Services
{svc}

## Key pages
- [Home]({SITE}/): what FiveV does, point of view, track record and FAQ
- [Services]({SITE}/services): all services, grouped into three practices
- [Track record]({SITE}/track-record): case studies and credentials
- [AI readiness scorecard]({SITE}/scorecard): free 10-question assessment
- [Contact]({SITE}/contact): book a 30-minute AI briefing

## Insights
{arts}
"""
    (PUB / "llms.txt").write_text(llms, encoding="utf-8")


if __name__ == "__main__":
    for old in ("insights.html",):
        (PUB / old).unlink(missing_ok=True)
    home(); services_index()
    for s in SERVICES:
        service_page(s)
    track_record(); scorecard(); contact(); insights(); static(); seo_files()
    print(f"Built {len(SITEMAP)} indexable pages, sitemap, robots.txt and llms.txt.")
