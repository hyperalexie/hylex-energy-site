#!/usr/bin/env python3
"""Build hylexenergy.com.

Positioning and all figures come from Alex's capability deck (Hylex.pdf, 12 Oct 2026):
global fabrication, procurement, engineering and project delivery for EPCs and owners,
run from Houston through the China, Vietnam and Mexico hubs.

Run: python3 build.py   (writes the html, sitemap, llms.txt and vercel.json)
Shared css, chat widget, tracking and the enquiry form live in parts/. Posts in posts.json.
"""
import json, html, datetime, re, os, subprocess

SITE = "https://www.hylexenergy.com"
EMAIL = "amac@hylexenergy.com"
TEL_US = "+1 (281) 789-0699"
TEL_CN = "+86 183 2278 0729"
# Entity signals (2026-11-13). The founder name is the canonical Hylex one from EMAIL-SIGNATURE.md,
# which is what every Hylex email has carried since 25 Oct. No job title: nothing published states one.
FOUNDER = "Alex Mac"
LI_COMPANY = "https://www.linkedin.com/company/hylex-energy-consulting/"
LI_PERSON = "https://www.linkedin.com/in/alex-mcintosh-259a81b1/"
ORG_ID = SITE + "/#org"
PERSON_ID = SITE + "/about#founder"
e = html.escape
TODAY = datetime.date.today().isoformat()

# Google Analytics 4. Empty string means no tag is emitted at all, which is how the site shipped
# until 2026-10-15. Consent defaults deny advertising storage and keep analytics only, the same shape
# as usp-china.com. Our own QA tooling blocks these endpoints, so a gate run is never counted as a
# visitor: that mistake put 133 of 148 USP "visits" on 12 Oct down to this server.
GA_ID = "G-TX77X57GTH"

def ga_tag():
    if not GA_ID:
        return ""
    return ('<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>'
            '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}'
            "gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'});"
            "gtag('js',new Date());gtag('config','" + GA_ID + "');"
            "document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a');if(!a)return;var h=a.getAttribute('href')||'';"
            "if(h.indexOf('mailto:')===0)gtag('event','email_click');else if(h.indexOf('tel:')===0)gtag('event','phone_click');"
            "else if(h.indexOf('wa.me')>-1)gtag('event','whatsapp_click')},true);</script>")


BASE_CSS = open("parts/base.css").read()
TAIL = open("parts/tail.html").read()
FORM = open("parts/form.html").read()

EXTRA_CSS = r"""
.ig{display:grid;gap:18px}@media(min-width:800px){.ig{grid-template-columns:1fr 1fr}}
.ic{display:block;border:1px solid var(--line);border-top:3px solid var(--green);background:var(--soft);padding:24px}
.ic h2,.ic h3{font-size:22px;letter-spacing:-.012em;line-height:1.14;margin:8px 0 10px}.ic p{color:var(--mute);margin:0 0 12px}.ic span{font-weight:600;color:var(--green-d)}
/* ============ answer first block (13 Nov) ============
   A buyer, and an assistant answering for a buyer, needs the plain answer before the argument.
   One block type, same on every page that has it, built from the page's own published facts. */
.ansb{background:var(--soft);border-bottom:1px solid var(--line)}
.ansb .wrap{padding-top:clamp(24px,2.4vw,34px);padding-bottom:clamp(24px,2.4vw,34px)}
.ansb p.lead{font-size:clamp(17px,1.4vw,19px);line-height:1.6;color:var(--body);margin:0;max-width:78ch}
.ansb h2{font-size:15.5px;font-weight:600;color:var(--faint);margin:22px 0 0;letter-spacing:0}
.ansb ul{list-style:none;margin:8px 0 0;padding:0;display:grid;gap:0;border-top:1px solid var(--line)}
@media(min-width:780px){.ansb ul{grid-template-columns:1fr 1fr;gap:0 34px}}
.ansb li{font-size:15.5px;line-height:1.5;color:var(--body);padding:12px 0;border-bottom:1px solid var(--line);
  display:flex;gap:11px;align-items:flex-start}
.ansb li::before{content:"";flex:0 0 auto;width:6px;height:6px;margin-top:7px;background:var(--green)}

/* ============ home hero: the program traveller ============ */
.xh2{background:var(--paper);border-bottom:1px solid var(--line);position:relative;overflow:hidden}
.xh2::before{content:"";position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(52% 62% at 93% 2%,rgba(0,196,106,.06),transparent 70%)}
.xh2 .wrap{padding-top:clamp(28px,3.4vw,50px);padding-bottom:0}
.xh2 .top{font-size:14.5px;color:var(--faint);display:flex;gap:8px 22px;flex-wrap:wrap;align-items:center}
.xh2 .top b{color:var(--green-t);font-weight:500;display:inline-flex;align-items:center;gap:8px}
.xh2 .top b::before{content:"";width:7px;height:7px;background:var(--green);
  animation:pulse 2.8s var(--e2) infinite}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.3;transform:scale(.6)}}
/* three zones: the traveller runs the hero, the claim sits beside it, the work is evidence */
.hg{display:grid;gap:clamp(24px,2.8vw,38px);margin-top:clamp(18px,2vw,28px);align-items:start}
@media(min-width:1080px){
  .hg{grid-template-columns:292px minmax(0,1.08fr) minmax(0,.7fr);gap:0;align-items:stretch;
    margin-top:clamp(24px,2.5vw,36px)}
  .hcopy{order:2;display:flex;flex-direction:column;justify-content:center;
    padding:clamp(30px,3vw,48px) clamp(28px,3vw,50px);border-right:1px solid var(--line)}
  .trav{order:1}
  .hpic{order:3;padding:0 0 clamp(46px,4.4vw,70px) clamp(28px,3vw,50px)}
  .hpic .hshot{height:100%;aspect-ratio:auto;min-height:420px}
}
.xh2 h1{font-family:var(--d);font-size:clamp(38px,4.3vw,64px);line-height:1.0;letter-spacing:-.022em;
  margin:0;max-width:15ch}
.xh2 h1 em{font-style:normal;display:block;color:var(--green-t)}
.xh2 .sub{margin:clamp(17px,1.8vw,25px) 0 0;max-width:47ch;font-size:clamp(16.5px,1.25vw,18.5px);
  line-height:1.6;color:var(--body)}
.xh2 .cta{margin:clamp(23px,2.3vw,31px) 0 0}
/* the work is evidence, never the identity of the page */
.hshot{position:relative;overflow:hidden;background:var(--paper-3);width:100%;margin:0;aspect-ratio:4/5}
.hshot img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;
  filter:saturate(.94) contrast(1.05);transform:scale(1.03);transition:transform 2.4s var(--e)}
.xh2.in .hshot img{transform:scale(1)}
.hshot figcaption{position:absolute;left:0;right:0;bottom:0;padding:15px 17px;color:#fff;
  font-size:13.5px;line-height:1.35;background:linear-gradient(0deg,rgba(11,15,16,.86),transparent)}
@media(max-width:1079px){.hshot{aspect-ratio:16/10}}
@media(max-width:767px){.hshot figcaption{padding-right:74px}}
.sheet{border:1px solid var(--line);background:#fff}
.sheet .hd{display:flex;justify-content:space-between;align-items:center;gap:12px;
  padding:14px 18px;border-bottom:1px solid var(--line);font-size:14px;color:var(--faint)}
.sheet .hd b{color:var(--ink);font-weight:500}
.sheet ol{list-style:none;margin:0;padding:6px 20px 18px;position:relative;counter-reset:st}
@media(min-width:900px){.sheet ol{display:grid;grid-template-columns:1fr 1fr;column-gap:40px;padding-bottom:22px}
.sheet ol::before,.sheet ol::after{display:none}
.sheet li+li{border-top:0}
.sheet li:nth-child(n+3){border-top:1px solid var(--line)}}
.sheet ol::before{content:"";position:absolute;left:25px;top:25px;bottom:30px;width:1px;background:var(--line-2)}
.sheet ol::after{content:"";position:absolute;left:25px;top:24px;width:1px;background:var(--green);
  height:calc(100% - 54px);transform:scaleY(0);transform-origin:50% 0;transition:transform 1.5s var(--e) .3s}
section.s.in .sheet ol::after{transform:scaleY(1)}
.sheet li{position:relative;padding:15px 0 15px 46px}
.sheet li+li{border-top:1px solid var(--line)}
.sheet li::before{content:"";position:absolute;left:21px;top:21px;width:9px;height:9px;background:var(--green);
  opacity:0;transform:scale(.3);transition:opacity .5s var(--e),transform .5s var(--e)}
section.s.in .sheet li:nth-child(1)::before{opacity:1;transform:scale(1);transition-delay:.45s}
section.s.in .sheet li:nth-child(2)::before{opacity:1;transform:scale(1);transition-delay:.75s}
section.s.in .sheet li:nth-child(3)::before{opacity:1;transform:scale(1);transition-delay:1.05s}
section.s.in .sheet li:nth-child(4)::before{opacity:1;transform:scale(1);transition-delay:1.35s}
.sheet i{display:block;font-style:normal;font-size:13.5px;color:var(--faint);margin-bottom:5px}
.sheet b{display:block;font-size:17.5px;font-weight:600;letter-spacing:-.01em;color:var(--ink);margin-bottom:4px}
.sheet span{display:block;font-size:14.5px;line-height:1.45;color:var(--mute)}
/* ============ the traveller ============================================
   Every fabricated piece carries a traveller: a sheet that follows the steel
   from station to station and is stamped at each one. Hylex does not own the
   steel in the photograph, it owns the sheet. So the sheet runs the page.
   Stations stamp themselves once, fast. No JS, no prefers-reduced-motion:
   everything is already stamped, nothing is hidden. */
.trav{position:relative;border-top:1px solid var(--ink);padding-top:0}
@media(min-width:1080px){.trav{border-top:0;border-right:1px solid var(--line);padding:2px 26px 70px 0}}
.tvh{display:flex;justify-content:space-between;gap:10px;align-items:baseline;
  padding:13px 0 15px;font-size:13px;color:var(--faint)}
.tvh b{font-weight:600;color:var(--ink);font-size:13.5px}
@media(min-width:1080px){.tvh{display:block;padding:0 0 19px}.tvh span{display:block;margin-top:4px}}
.trav ol{list-style:none;margin:0;padding:0;position:relative}
/* the rail is drawn per station, not once down the whole list, so it stays
   connected whatever column count the breakpoint puts the stations in */
.trav li{position:relative;padding:0 0 clamp(14px,1.5vw,20px)}
.trav li a{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 10px;align-items:center;
  padding:0 0 0 22px;min-height:44px;align-content:center}
.trav li a:hover b{color:var(--green-t)}
.trav li a:hover .sk{background:var(--green);color:var(--ink);border-color:var(--green)}
.trav li a:focus-visible{outline:2px solid var(--green-t);outline-offset:3px}
.trav li::before{content:"";position:absolute;left:0;top:19px;width:7px;height:7px;
  background:var(--green)}
.js .trav li::before{opacity:0;transform:scale(.2);transition:opacity .3s,transform .34s var(--e)}
.js .xh2.in .trav li::before{opacity:1;transform:scale(1)}
.trav b{grid-column:1;display:block;font-size:15px;font-weight:600;color:var(--ink);
  line-height:1.3;letter-spacing:-.005em;transition:color .25s}
/* the stamp: lands like a rubber stamp on paper, once */
.trav .sk{grid-column:2;align-self:center;justify-self:end;
  font-size:10.5px;font-weight:700;letter-spacing:0;color:var(--green-t);
  border:1.5px solid var(--green);padding:4px 6px;line-height:1;white-space:nowrap;
  transform:rotate(-1.5deg);transition:background .25s,color .25s,border-color .25s}
.js .trav .sk{opacity:0;transform:scale(1.85) rotate(-8deg);
  transition:opacity .2s var(--e2),transform .28s var(--e2)}
.js .xh2.in .trav .sk{opacity:1;transform:scale(1) rotate(-1.5deg)}
.js .xh2.in .trav li:nth-child(1) .sk,.js .xh2.in .trav li:nth-child(1)::before{transition-delay:.20s}
.js .xh2.in .trav li:nth-child(2) .sk,.js .xh2.in .trav li:nth-child(2)::before{transition-delay:.33s}
.js .xh2.in .trav li:nth-child(3) .sk,.js .xh2.in .trav li:nth-child(3)::before{transition-delay:.46s}
.js .xh2.in .trav li:nth-child(4) .sk,.js .xh2.in .trav li:nth-child(4)::before{transition-delay:.59s}
.js .xh2.in .trav li:nth-child(5) .sk,.js .xh2.in .trav li:nth-child(5)::before{transition-delay:.72s}
.tvf{border-top:1px solid var(--line);padding-top:13px;font-size:12.5px;line-height:1.45;color:var(--faint)}
@media(max-width:1079px){.trav{padding-bottom:4px}
  .xh2 h1{max-width:20ch}.xh2 .sub{max-width:60ch}}
@media(min-width:620px) and (max-width:1079px){
  .trav ol{display:grid;grid-auto-flow:column;grid-template-columns:1fr 1fr;
    grid-template-rows:repeat(3,auto);column-gap:clamp(30px,5vw,64px)}}
/* ============ section 03: one sharp photograph, three hard facts ============ */
figure.wide{margin:0}
figure.wide img{display:block;width:100%;height:auto;max-width:600px;
  filter:saturate(.9) contrast(1.06)}
figure.wide figcaption{margin-top:14px;font-size:14.5px;line-height:1.5;color:var(--faint);max-width:62ch}
.netsplit{display:grid;gap:clamp(24px,3vw,44px)}
@media(min-width:1040px){.netsplit{grid-template-columns:600px minmax(0,1fr);align-items:start}
  .netsplit .sheet ol{display:block;padding-bottom:10px}
  .netsplit .sheet li:nth-child(n+3){border-top:1px solid var(--line)}
  .netsplit .sheet li+li{border-top:1px solid var(--line)}}
/* the network rows carry no ordinal: on this page a number means a station */
.sheet.plain li::before{display:none}
.sheet.plain li{padding-left:0}
.sheet.plain ol::before,.sheet.plain ol::after{display:none}
/* ============ the record book: the traveller, closed ============ */
.src{margin:20px 0 0;max-width:68ch;font-size:14px;line-height:1.5;color:var(--faint)}
.prov{margin:26px 0 0;max-width:68ch;font-size:14.5px;line-height:1.55;color:rgba(255,255,255,.55)}
.book{background:var(--paper-2)}
.bhead{display:grid;gap:4px clamp(36px,4vw,64px)}
@media(min-width:1000px){.bhead{grid-template-columns:1.05fr 1fr;align-items:end}
  .bhead h2{margin-bottom:0}.bhead .lead{margin:0 0 6px}}
.mdr{border:1px solid var(--line);background:#fff;margin-top:clamp(28px,3vw,44px)}
.mdr .hd{display:flex;justify-content:space-between;align-items:center;gap:12px;
  padding:14px 18px;border-bottom:1px solid var(--line);font-size:14px;color:var(--faint)}
.mdr .hd b{color:var(--ink);font-weight:600}
.mdr ol{list-style:none;margin:0;padding:0;counter-reset:none}
@media(min-width:900px){.mdr ol{display:grid;grid-template-columns:1fr 1fr;column-gap:0}
  .mdr li:nth-child(odd){border-right:1px solid var(--line)}
  .mdr li:nth-child(2){border-top:0}}
.mdr li{display:flex;align-items:baseline;gap:14px;padding:13px 18px;border-top:1px solid var(--line)}
.mdr li:first-child{border-top:0}

.mdr .sk{flex:none;width:46px;text-align:center;font-size:11px;font-weight:700;letter-spacing:.03em;
  color:var(--green-t);border:1.5px solid var(--green);padding:4px 0;line-height:1;
  transform:rotate(-1.5deg)}
.js .mdr .sk{opacity:0;transform:scale(1.8) rotate(-8deg);
  transition:opacity .2s var(--e2),transform .28s var(--e2)}
.js section.book.in .mdr .sk{opacity:1;transform:scale(1) rotate(-1.5deg)}
.js section.book.in .mdr li:nth-child(1) .sk{transition-delay:0.06s}
.js section.book.in .mdr li:nth-child(2) .sk{transition-delay:0.12s}
.js section.book.in .mdr li:nth-child(3) .sk{transition-delay:0.18s}
.js section.book.in .mdr li:nth-child(4) .sk{transition-delay:0.24s}
.js section.book.in .mdr li:nth-child(5) .sk{transition-delay:0.30s}
.js section.book.in .mdr li:nth-child(6) .sk{transition-delay:0.36s}
.js section.book.in .mdr li:nth-child(7) .sk{transition-delay:0.42s}
.js section.book.in .mdr li:nth-child(8) .sk{transition-delay:0.48s}
.js section.book.in .mdr li:nth-child(9) .sk{transition-delay:0.54s}
.js section.book.in .mdr li:nth-child(10) .sk{transition-delay:0.60s}
.mdr b{font-weight:500;font-size:15.5px;line-height:1.4;color:var(--ink)}
.book .note{margin:clamp(26px,2.8vw,38px) 0 0;max-width:72ch;font-size:16px;line-height:1.6;color:var(--mute)}
/* ============ footer title block ============ */
.tblock{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--line-dk);
  border-left:1px solid var(--line-dk);margin-bottom:clamp(38px,4.2vw,60px)}
@media(min-width:900px){.tblock{grid-template-columns:repeat(4,1fr)}}
.tblock div{padding:13px 15px;border-right:1px solid var(--line-dk);border-bottom:1px solid var(--line-dk)}
.tblock i{font-style:normal;display:block;font-size:12px;color:rgba(255,255,255,.62);margin-bottom:5px}
.tblock b{display:block;margin:0;font-size:13.5px;font-weight:600;color:#fff;line-height:1.3}
/* ============ dark data band ============ */
.dark-s{background:var(--ink);color:#fff;padding:clamp(64px,8vw,116px) 0;border-bottom:0}
.dark-s h2{color:#fff}
.dark-s .eb{color:var(--green)}
.dark-s .eb::before{color:rgba(255,255,255,.4)}
.dark-s .lead{color:rgba(255,255,255,.66)}
.dark-s .kpi{border-color:var(--line-dk)}
.dark-s .kpi div{border-color:var(--line-dk)}
.dark-s .kpi b{color:#fff;font-size:clamp(34px,3.7vw,54px)}
.dark-s .kpi span{color:rgba(255,255,255,.55)}
.dark-s .btn{border-color:rgba(255,255,255,.4);color:#fff}
.dark-s .btn::before{background:#fff}.dark-s .btn:hover{color:var(--ink)}
/* ============ dropdown nav ============ */
nav .nd{position:relative}
/* ============ inner page banner eyebrow has no counter ============ */
.pb .eb::before{content:none}
.xh .eb::before,.end .eb::before{content:none}
"""


# ---------------------------------------------------------------- nav
NAV = [
    ("What we do", "services.html", [
        ("Fabrication programs", "services.html"),
        ("Engineering", "engineering.html"),
        ("Procurement", "procurement.html"),
        ("Landed cost", "landed-cost.html"),
        ("Project controls", "digital.html"),
    ]),
    ("Capability", "capability.html", [
        ("Fabrication scope", "capability.html"),
        ("Quality and verification", "quality.html"),
        ("Sectors", "capability.html#sectors"),
    ]),
    ("Global network", "network.html", [
        ("Overview", "network.html"),
        ("China hub", "hub-china.html"),
        ("Vietnam hub", "hub-vietnam.html"),
        ("Mexico hub", "hub-mexico.html"),
        ("Houston", "network.html#houston"),
    ]),
    ("Industrial AI", "industrial-ai.html", []),
    ("About", "about.html", [
        ("Company", "about.html"),
        ("FAQ", "faq.html"),
    ]),
    ("Insights", "insights.html", []),
    ("Contact", "contact.html", []),
]


def header(active):
    items = ""
    for label, href, subs in NAV:
        on = ' class="on"' if href == active or any(s[1].split("#")[0] == active for s in subs) else ""
        if subs:
            dd = "".join(f'<a href="{h}">{e(t)}</a>' for t, h in subs)
            items += f'<div class="nd"><a href="{href}"{on}>{e(label)}</a><div class="dd">{dd}</div></div>'
        else:
            items += f'<div class="nd"><a href="{href}"{on}>{e(label)}</a></div>'
    return ('<header><div class="wrap">'
            '<a class="logo" href="index.html"><img src="hylex-logo.260.png" alt="Hylex Energy Consulting" width="260" height="88"></a>'
            f'<nav id="nav">{items}</nav>'
            '<div class="hr"><a class="btn p" href="contact.html">Send an enquiry</a>'
            '<button type="button" class="burger" aria-label="Menu" aria-expanded="false" aria-controls="nav"><i></i><i></i><i></i></button>'
            '</div></div></header>')


# Google Preferred Sources (Alex 2026-10-25). publisher.js renders the button into the empty div;
# the noscript link is Google's documented fallback for anything that cannot run the script.
PSRC_JS = '<script async src="https://news.google.com/swg/js/v1/publisher.js"></script>'


def psrc(dark=False):
    return ('<div class="psrc" google-add-preferred-source-btn data-lang="en"'
            + (' data-theme="dark"' if dark else '')
            + '></div><noscript><a href="https://www.google.com/preferences/source?q=hylexenergy.com">'
              'Add as Preferred Source</a></noscript>')


FOOTER = f"""<footer><div class="wrap"><div class="tblock">
<div><i>Program owner</i><b>Hylex Energy Consulting</b></div>
<div><i>Head office</i><b>Energy Corridor, Houston TX</b></div>
<div><i>Scope</i><b>Engineering, procurement, fabrication, controls</b></div>
<div><i>Fabrication hubs</i><b>China, Vietnam, Mexico</b></div>
</div><div class="fg">
<div><b>What we do</b><a href="services.html">Fabrication programs</a><a href="engineering.html">Engineering</a><a href="procurement.html">Procurement</a><a href="landed-cost.html">Landed cost</a><a href="digital.html">Project controls</a></div>
<div><b>Capability</b><a href="capability.html">Fabrication scope</a><a href="quality.html">Quality and verification</a><a href="capability.html#sectors">Sectors</a><a href="faq.html">FAQ</a></div>
<div><b>Global network</b><a href="hub-china.html">China hub</a><a href="hub-vietnam.html">Vietnam hub</a><a href="hub-mexico.html">Mexico hub</a><a href="network.html#houston">Houston</a><a href="industrial-ai.html">Industrial AI</a></div>
<div><b>Contact</b><a href="mailto:{EMAIL}">{EMAIL}</a><a href="tel:+12817890699">{TEL_US}</a><a href="tel:+8618322780729">{TEL_CN}</a><span>Energy Corridor, Houston TX</span></div>
</div><div class="fb">{psrc(dark=True)}<span>© 2026 Hylex Energy Consulting</span><span class="fl"><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a></span></div></div></footer>"""


def end_band(h2, p, primary=("Send an enquiry", "contact.html"),
             secondary=("Email about a call", f"mailto:{EMAIL}?subject=Call%20request")):
    return (f'<section class="end"><div class="wrap"><div><h2>{e(h2)}</h2><p>{e(p)}</p></div>'
            f'<div class="cta"><a class="btn p" href="{primary[1]}">{e(primary[0])}</a>'
            f'<a class="btn" href="{secondary[1]}">{e(secondary[0])}</a></div></div></section>')


OG = f"{SITE}/og-card.png"
PDF_GUIDE = "Hylex-RFQ-Go-No-Go-Checklist.pdf"   # the free checklist, gated behind the form on /checklist

# breadcrumb trails: filename -> [(name, path)], last entry is the page itself
TRAILS = {
    "services.html": [("Home", "/"), ("What we do", "/services")],
    "engineering.html": [("Home", "/"), ("What we do", "/services"), ("Engineering", "/engineering")],
    "procurement.html": [("Home", "/"), ("What we do", "/services"), ("Procurement", "/procurement")],
    "digital.html": [("Home", "/"), ("What we do", "/services"), ("Project controls", "/digital")],
    "capability.html": [("Home", "/"), ("Capability", "/capability")],
    "network.html": [("Home", "/"), ("Global network", "/network")],
    "hub-china.html": [("Home", "/"), ("Global network", "/network"), ("China hub", "/hub-china")],
    "hub-vietnam.html": [("Home", "/"), ("Global network", "/network"), ("Vietnam hub", "/hub-vietnam")],
    "hub-mexico.html": [("Home", "/"), ("Global network", "/network"), ("Mexico hub", "/hub-mexico")],
    "industrial-ai.html": [("Home", "/"), ("Industrial AI", "/industrial-ai")],
    "checklist.html": [("Home", "/"), ("Industrial AI", "/industrial-ai"), ("RFQ checklist", "/checklist")],
    "playbook.html": [("Home", "/"), ("Industrial AI", "/industrial-ai"), ("AI playbook", "/playbook")],
    "about.html": [("Home", "/"), ("About", "/about")],
    "contact.html": [("Home", "/"), ("Contact", "/contact")],
    "faq.html": [("Home", "/"), ("FAQ", "/faq")],
    "quality.html": [("Home", "/"), ("Capability", "/capability"), ("Quality and verification", "/quality")],
    "landed-cost.html": [("Home", "/"), ("Procurement", "/procurement"), ("Landed cost", "/landed-cost")],
    "insights.html": [("Home", "/"), ("Insights", "/insights")],
}


def breadcrumb_ld(fn):
    t = TRAILS.get(fn)
    if not t:
        return None
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                for i, (n, u) in enumerate(t)]}


def service_ld(name, desc, path):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc,
            "serviceType": name, "url": SITE + path,
            "provider": {"@id": ORG_ID},
            # Australia dropped 4 Nov: nothing on the site supports it and structured data is a claim
            "areaServed": [{"@type": "Country", "name": c} for c in
                           ("United States", "Mexico", "China", "Vietnam")]}



PAGE_INDEX = []

# llms-full.txt (2026-11-13). The full plain text of the pages a buyer or an assistant would need to
# answer a real question. Order is the order a reader needs it in, not the build order.
LLMS_FULL = ["index.html", "services.html", "engineering.html", "procurement.html", "landed-cost.html",
             "digital.html", "capability.html", "quality.html", "industrial-ai.html", "network.html",
             "hub-china.html", "hub-vietnam.html", "hub-mexico.html", "faq.html", "about.html",
             "contact.html"]
PAGE_TEXT = []


def plain(body):
    """Readable plain text from a page body. Headings keep their own line, lists keep one item a line."""
    t = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", body)
    t = re.sub(r"(?i)<br\s*/?>", "\n", t)
    t = re.sub(r"(?i)</(h[1-6]|p|li|div|section|tr|ul|ol|table)>", "\n", t)
    t = re.sub(r"(?i)<(h[1-6]|ul|ol)\b[^>]*>", "\n", t)
    t = re.sub(r"(?i)<li\b[^>]*>", "- ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    t = "\n".join(ln.strip(" -\u00b7") if ln.strip() in ("-", "\u00b7") else ln.strip() for ln in t.split("\n"))
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()

_DIM = {}


def img_dims(src):
    """Real pixel size of a local image, cached. Returns None for anything not on disk."""
    if src not in _DIM:
        try:
            from PIL import Image
            with Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), src)) as im:
                _DIM[src] = im.size
        except Exception:
            _DIM[src] = None
    return _DIM[src]


_WEBP = {}


def has_webp(src):
    """True when a WebP twin of this image is on disk."""
    if src not in _WEBP:
        alt = os.path.splitext(src)[0] + ".webp"
        _WEBP[src] = os.path.isfile(os.path.join(os.path.dirname(os.path.abspath(__file__)), alt))
    return _WEBP[src]


def make_webp():
    """Write a WebP twin of every photo. 12 Nov audit: /capability shipped 723 KB of JPEG across
    eight images, twice the weight of any other page. Recompressing the JPEGs saves 4 percent
    because they are already tight; WebP takes the same eight to 521 KB with no visible change.
    The JPEGs stay on disk, so reverting is one edit to to_webp."""
    try:
        from PIL import Image
    except Exception:
        print("  PIL missing, WebP skipped")
        return
    import glob
    here = os.path.dirname(os.path.abspath(__file__))
    made = 0
    for src in sorted(glob.glob(os.path.join(here, "img-*.jpg"))) + [os.path.join(here, "hylex-logo.png")]:
        if not os.path.isfile(src):
            continue
        dst = os.path.splitext(src)[0] + ".webp"
        if os.path.isfile(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            continue
        with Image.open(src) as im:
            im.save(dst, "WEBP", quality=80 if src.endswith(".jpg") else 88, method=6)
        made += 1
    if made:
        print(f"  {made} WebP written")


def to_webp(doc):
    """Point every <img> at its WebP twin where one exists. Only <img> tags: the og:image and the
    favicons are left alone because social scrapers and older icon code want the original."""
    def fix(tag):
        def swap(m):
            src = m.group(2) + "." + m.group(3)
            return m.group(1) + m.group(2) + ".webp" + m.group(4) if has_webp(src) else m.group(0)
        return re.sub(r'(src=")([^"]+?)\.(jpg|png)(")', swap, tag)
    return re.sub(r'<img\b[^>]*>', lambda m: fix(m.group(0)), doc)


def add_img_dims(doc):
    """Add width and height to any <img> that has none. 29 Oct audit: 21 images shipped without
    them, so every one of them reserved no space and shifted the layout as it loaded."""
    def fix(m):
        tag = m.group(0)
        if ' width=' in tag or ' height=' in tag:
            return tag
        src = re.search(r'src="([^"]+)"', tag)
        d = img_dims(src.group(1).lstrip('/')) if src else None
        return tag[:-1].rstrip() + f' width="{d[0]}" height="{d[1]}">' if d else tag
    return re.sub(r'<img\b[^>]*>', fix, doc)


# Titles under 60 characters so Google shows them whole, descriptions 140 to 160 so none is
# padded or cut, one keyword per page and no two pages sharing a title. Written 2026-10-20 after
# the usp-china.com traffic review: both sites were ranking on nothing.
SEO = {
 "index.html": ("Overseas Steel and Pipe Spool Fabrication, Managed from Houston | Hylex",
  "End to end fabrication program management for EPC companies and asset owners: engineering, procurement, fabrication and project controls in Asia and Mexico."),
 "services.html": ("Fabrication Sourcing and Project Delivery | Hylex Energy",
  "Fabrication program management, procurement and vendor ownership, technical and QA oversight, and project controls for EPC companies and asset owners."),
 "engineering.html": ("Engineering for Fabricated Equipment | Hylex Energy",
  "FEED, 3D modelling, detailed design and shop drawings, with pressure vessel and structural engineering to ASME, EN and PED, plus separation and water packages."),
 "procurement.html": ("Procurement from Asia and Mexico for EPCs | Hylex Energy",
  "Global sourcing with vendor qualification, audits, expediting and logistics across China, Vietnam and Mexico, compliant to ASME, API, PED and IEC standards."),
 "capability.html": ("Fabrication Capability: Spools, Vessels, Modules | Hylex",
  "Pipe spooling, structural steel, pressure vessels to 8 m diameter and modules over 1,000 tons, with integrated QA, NDE and digital progress reporting."),
 "hub-china.html": ("Pipe Spool, Vessel and Structural Fabrication in China | Hylex",
  "The China hub: over 200,000 dia-inches of pipe spooling a month, 40,000 tons a year of structural steel, vessels to 8 m diameter and modules to 3,000 tons."),
 "hub-vietnam.html": ("Structural Steel and Module Fabrication in Vietnam | Hylex",
  "The Vietnam hub: a 195,000 m² yard with a 312 m private jetty, 260 t gantry cranes, 20,000 tons a year of structural steel and 180,000 dia-inches of spooling."),
 "hub-mexico.html": ("Pipe Spool Fabrication and Coating in Monterrey, Mexico | Hylex",
  "The Monterrey hub: 4,000 to 5,000 spools a month, 34,000 factored dia-inches a week, an 11 hectare yard and a 100,000 sq ft coating facility, inside USMCA."),
 "network.html": ("Global Fabrication Network, Houston to Asia | Hylex",
  "Houston headquarters with fabrication and engineering hubs in China, Vietnam and Mexico: capacity, yards, load out and trade position for EPC and owner work."),
 "digital.html": ("Project Controls and Expediting for Fabrication | Hylex",
  "Weld inch tracking, progress by piece and by weight from the shop records, NDE against the ITP, material traceability and a digital manufacturing record book."),
 "checklist.html": ("Free RFQ Go / No-Go Checklist for Fabricators | Hylex",
  "Nine questions to answer before anyone spends an hour estimating: scope, certificates, weld procedures, incoterms, terms and the date. Free one page PDF."),
 "playbook.html": ("Industrial AI Playbook for Plants and Fab Shops | Hylex",
  "100 AI prompts, 12 skills and 12 agent blueprints for plants and fab shops, covering planning, NCRs, maintenance, safety and purchasing. Free download."),
 "industrial-ai.html": ("Industrial AI for Fabrication and Procurement | Hylex",
  "Three desks for an industrial business: estimating and take off, sales and follow up, marketing and search, with a private AI agent on your own server."),
 "about.html": ("About Hylex Energy Consulting | Houston, Texas",
  "Hylex Energy Consulting, Energy Corridor, Houston TX: end to end fabrication program management for EPC companies and asset owners through a global network."),
 "contact.html": ("Contact Hylex Energy | Request a Fabrication Quote",
  "Energy Corridor, Houston TX. Send drawings, specifications or a material list for fabrication and procurement pricing, and we reply within one working day."),
 "faq.html": ("FAQ for EPCs and Owners | Hylex Energy Consulting",
  "What a fabrication program manager does, how quality is controlled in a shop you do not own, what an overseas fabricator owes you, and how Hylex prices."),
 "insights.html": ("Insights on Fabrication Sourcing | Hylex Energy",
  "Notes on sourcing fabricated equipment from Asia and Mexico: landed pricing, reading bid packages, vendor qualification and project control systems."),
 "404.html": ("Page not found | Hylex Energy Consulting",
  "That page is not on this site. Find global fabrication, procurement and project delivery for EPC companies and asset owners from Hylex Energy Consulting."),
}


POSTS = sorted(json.load(open("posts.json")), key=lambda p: p["date"], reverse=True)
POST_BY = {p["slug"]: p for p in POSTS}

# Each page links the posts that answer its buyers' questions (24 Dec sweep: every post had one
# inbound link, from /insights). Home takes the newest three in home().
BUYER_Q = {
    "hub-mexico.html": ["asia-or-mexico-where-to-fabricate", "tariffs-on-fabricated-steel-imported-into-the-us-2026",
                        "how-to-source-pipe-spools-to-asme-b31-3-from-asia-or-mexico"],
    "hub-china.html": ["how-to-source-pipe-spools-to-asme-b31-3-from-asia-or-mexico",
                       "how-to-source-structural-steel-fabrication-overseas", "tariffs-on-fabricated-steel-imported-into-the-us-2026"],
    "hub-vietnam.html": ["how-to-source-structural-steel-fabrication-overseas", "asia-or-mexico-where-to-fabricate"],
    "capability.html": ["how-to-keep-fabrication-off-a-data-center-critical-path", "how-to-source-structural-steel-fabrication-overseas",
                        "how-to-source-pipe-spools-to-asme-b31-3-from-asia-or-mexico"],
    "quality.html": ["qa-nde-fat-on-imported-fabrication", "managing-an-overseas-fabrication-program"],
    "landed-cost.html": ["tariffs-on-fabricated-steel-imported-into-the-us-2026", "landed-price-from-asia"],
    "services.html": ["fabrication-sourcing-and-logistics-one-party", "managing-an-overseas-fabrication-program"],
    "procurement.html": ["fabrication-sourcing-and-logistics-one-party", "managing-an-overseas-fabrication-program"],
    "network.html": ["asia-or-mexico-where-to-fabricate", "tariffs-on-fabricated-steel-imported-into-the-us-2026"],
    "digital.html": ["managing-an-overseas-fabrication-program"],
    "industrial-ai.html": ["reading-a-bid-package"],
}


def buyer_q(slugs):
    cards = "".join(f'<a class="ic" href="insight-{s}.html"><h3>{e(POST_BY[s]["title"])}</h3>'
                    f'<p>{e(POST_BY[s]["summary"])}</p><span>Read the answer</span></a>' for s in slugs)
    return (f'<section class="s"><div class="wrap"><div class="eb">Insights</div><h2>Questions buyers ask</h2>'
            f'<div class="ig">{cards}</div></div></section>')


def page(fn, title, desc, body, active, ld=None):
    title, desc = SEO.get(fn, (title, desc))
    if fn in BUYER_Q:
        i = body.rfind('<section class="end">')
        assert i > -1, "buyer questions sit above the end band: " + fn
        body = body[:i] + buyer_q(BUYER_Q[fn]) + "\n\n" + body[i:]
    a = ANSWERS.get(fn)
    if a:
        i = body.find("</section>")
        assert i > -1, "answer block needs a banner section to sit under: " + fn
        body = body[:i + 10] + "\n" + answer_block(*a) + body[i + 10:]
    url = f"{SITE}/" + ("" if fn == "index.html" else fn.replace(".html", ""))
    if fn != "404.html":
        PAGE_INDEX.append((title, desc, url))
    if fn in LLMS_FULL or fn.startswith("insight-"):
        order = LLMS_FULL.index(fn) if fn in LLMS_FULL else len(LLMS_FULL) + len(PAGE_TEXT)
        PAGE_TEXT.append((order, title, url, plain(body)))
    blocks = list(ld or [])
    bc = breadcrumb_ld(fn)
    if bc:
        blocks.append(bc)
    ldj = "".join(f'<script type="application/ld+json">{json.dumps(x, separators=(",", ":"))}</script>' for x in blocks)
    doc = f"""<!doctype html>
<html lang="en"><head><script>document.documentElement.className="js"</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/img-icon-32.png"><link rel="icon" type="image/png" sizes="48x48" href="/img-icon-48.png"><link rel="icon" type="image/png" sizes="192x192" href="/img-icon-192.png"><link rel="apple-touch-icon" href="/img-icon-180.png">
{'<meta name="robots" content="noindex, follow">' if fn == "404.html" else f'<link rel="canonical" href="{url}">'}
<meta name="google-site-verification" content="5lLqt_MN86aVO2VkLGsd1zxDl5vYC9yxgDOhDw3d26c">
<meta property="og:type" content="website"><meta property="og:site_name" content="Hylex Energy Consulting">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{"" if fn == "404.html" else f'<meta property="og:url" content="{url}">'}<meta property="og:image" content="{OG}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{OG}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Semi+Condensed:wght@600;700&display=swap" rel="stylesheet">
<style>{BASE_CSS}{EXTRA_CSS}</style>{ga_tag()}{PSRC_JS}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ldj}
{header(active)}
<main id="main">
{body}
</main>
{FOOTER}
{TAIL}
<script defer src="/_vercel/speed-insights/script.js"></script>
</body></html>"""
    doc = re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"', lambda m: 'href="/' + ('' if m.group(1) == 'index' else m.group(1)) + (m.group(2) or '') + '"', doc)
    doc = add_img_dims(doc)
    doc = to_webp(doc)
    open(fn, "w").write(doc)
    return url


ANSWERS = {
 "services.html": (
  "Hylex runs the fabrication program for EPC companies and asset owners buying fabricated equipment "
  "they will not be standing next to. One party owns shop readiness, sourcing, QA and NDE, the "
  "documentation and the freight, and reports on all of it. It suits a project team that would "
  "otherwise have to add procurement, inspection and fabrication specialists to its own staff.", [
   "Four parts: fabrication program management, procurement and vendor ownership, technical and QA oversight, project controls and reporting",
   "Houston holds the client interface, engineering coordination, procurement and QA",
   "Fabrication hubs in China, Vietnam and Mexico carry the capacity, the yards and the load out",
   "Every enquiry is read by a principal and answered inside one working day"]),

 "engineering.html": (
  "Engineering for equipment that will be built in a workshop on the other side of the world. Hylex "
  "covers front end studies, 3D modelling, detailed design and the as built record, so the output is "
  "documentation a fabricator can build from rather than a design reworked at the shop. It is for EPC "
  "and owner teams who want design and fabrication held by the same party.", [
   "Front end design, 3D modelling, detailed design, process, mechanical and structural, as built and lifecycle",
   "Pressure vessel and heat exchanger design to ASME, EN and PED",
   "PDMS, SmartPlant and E3D, with clash detection and routing optimisation",
   "Piping isometrics, structural fabrication drawings, equipment layouts and installation schematics"]),

 "procurement.html": (
  "Hylex sources material and equipment for a project out of China, Vietnam and Mexico and carries the "
  "whole process, from material requisition to the documentation that arrives with the goods. Vendor "
  "qualification, audits, negotiation, expediting, inspection coordination and logistics sit with one "
  "party. It is for procurement teams that want the regional access without running the RFPs and the "
  "shop audits themselves.", [
   "Vendor qualification, auditing, commercial negotiation and compliance verification",
   "Expediting, inspection coordination and logistics planning in one managed process",
   "Prequalified vendor base compliant with ASME, API, PED and IEC",
   "Direct relationships with steel mills, foundries, valve and instrumentation suppliers"]),

 "landed-cost.html": (
  "This is the cost build up Hylex prices imported fabrication on, written out so a project can check "
  "an offer line by line. A shop quotes ex works. A project pays delivered to site, and between the "
  "two sit eight cost lines plus four things that have to be confirmed for each shipment. It is for "
  "estimators and procurement leads comparing an import offer against a local quote.", [
   "The eight lines: ex works, packing and preservation, inland transport and port charges, ocean freight and insurance, US duty, brokerage and entry, inland delivery, inspection and documentation",
   "Duty rates can change between quote and delivery, so the basis and its date belong on the face of the offer",
   "Out of gauge and heavy lift items move the packing and freight lines more than the steel price does",
   "Compare on one basis: same scope, same inspection level, same delivery date, stated validity with a tariff clause"]),

 "digital.html": (
  "Project controls for fabrication running in more than one country. Progress is reported by piece and "
  "by weight out of the shop's own workbooks, with NDE results read against the inspection and test "
  "plan, so a program in three countries reads as one picture. It is for project managers currently "
  "reconciling a separate spreadsheet from every shop.", [
   "Fit up, welding and final check recorded by piece and by kilogram",
   "NDE results reported against the ITP, so an examination that did not happen is visible",
   "Material certificates tied back to the heat number as the work proceeds",
   "Digital manufacturing record book and as built data at handover"]),

 "capability.html": (
  "What the workshops in the Hylex network can build: pipe spools, pressure vessels and columns, "
  "structural steel and platework, and pre assembled modules. Every figure on this page is nameplate "
  "capacity declared by the partner workshops and checked on audit, which means capacity available to "
  "a Hylex managed program rather than Hylex output. It is for engineers checking whether a package "
  "fits the network before they send it.", [
   "Pipe spooling with CNC cutting and beveling, automated welding, hydrotesting and digital traceability on every spool",
   "Pressure vessels, exchangers and columns, ASME, PED and API certified fabrication and testing",
   "Structural steel and platework: pipe racks, structures and platforms, with load out quays",
   "Pre assembled modules and complete process packages",
   "Fabricated and tested to ASME, API, PED, EN, ISO, NORSOK M-501 and ISO 12944"]),

 "quality.html": (
  "Quality control on fabrication nobody from your team is standing next to. The shop is qualified "
  "against your specification before award, the inspection and test plan with its hold points is agreed "
  "before the first cut, and those points are attended by Hylex or by a third party appointed alongside. "
  "It is for owners and EPCs who need the evidence to leave with the steel.", [
   "Shop qualification against your specification before award, not against a capability statement",
   "WPS and PQR reviewed and accepted by Hylex, with the qualification records staying with the manufacturer",
   "VT, MT, PT, RT, UT and PMI against the agreed ITP, hold points and FAT witnessed on your behalf",
   "A third party inspection agency can be appointed alongside at your option",
   "Record book at handover: material certificates, WPS and PQR, the signed ITP with its NDE reports, hydrotest and FAT records, dimensional and coating records, as built drawings"]),

 "industrial-ai.html": (
  "A separate line of work from the fabrication programs. Hylex builds the estimating, sales and "
  "marketing systems it runs its own desk on, and sets the same systems up for fabricators, suppliers "
  "and distributors on their own servers. It is for an industrial business that wants these systems on "
  "its own infrastructure rather than another subscription.", [
   "Three desks: estimating and take off, sales and follow up, marketing and search",
   "Bid packages read sheet by sheet, with spools and components counted, weighed and typed",
   "Priced against your own settled jobs rather than a generic rate book, with the error band measured",
   "A private agent on your own server, so the data stays inside the business"]),

 "hub-china.html": (
  "China is the backbone of the network: pipe spooling, vessels, structural steel and modularisation at "
  "a scale that is hard to match elsewhere. It carries the heavy engineering and the module work, and "
  "it is the route most packages take unless tariff exposure or schedule points somewhere else.", [
   "Pipe spooling with automated cutting, welding and hydrotesting, full digital traceability",
   "Vessels and exchangers to 8 m diameter and 150 mm wall, single units over 300 tons",
   "ASME, PED and API certified fabrication and testing",
   "Large scale pipe racks, modules and steel frameworks"]),

 "hub-vietnam.html": (
  "Vietnam covers heavy structural fabrication, modular assembly and integrated process units, with its "
  "own deep water load out. It gives an EPC an alternative to China based supply inside the same "
  "program, which matters when the risk is tariff exposure or a trade decision rather than the welding.", [
   "195,000 m2 yard with 31,000 m2 of covered workshops and 22 m hook height in the assembly bays",
   "260 t heavy lift gantry crane capacity",
   "312 m private jetty, 10,000 DWT load out, 20 t per m2 quay bearing",
   "Structural steel over 20,000 tons a year and pipe spooling over 180,000 dia-inches a year",
   "Process skids and modular units, over 60 units a year"]),

 "hub-mexico.html": (
  "Monterrey gives a North American project pipe spooling and industrial coating capacity an hour and a "
  "half from the Texas border, inside USMCA. It is the nearshore route when customs complexity, freight "
  "time or tariff exposure decides the sourcing rather than the shop rate.", [
   "4,000 to 5,000 spools a month on a single shift, 34,000 factored dia-inches a week",
   "11 hectare yard with 29,700 m2 of covered production space",
   "100,000 sq ft coating facility with four blasting booths",
   "CNC cutting and beveling, multi process and automated welding, NDE and heat treatment",
   "Spoolgen detailing with SAM material tracking and allocation"]),
}


def answer_block(lead, facts):
    return ('<section class="ansb"><div class="wrap">'
            f'<p class="lead">{e(lead)}</p><h2>Key facts</h2><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in facts) + "</ul></div></section>")


def banner(crumb, h1, p, eyebrow):
    return (f'<section class="pb"><div class="wrap"><div class="crumb">{" · ".join(crumb)}</div>'
            f'<div class="eb" style="margin-top:14px">{e(eyebrow)}</div>'
            f'<h1>{e(h1)}</h1><p>{e(p)}</p></div></section>')


def kpis(pairs, cls="k4"):
    return f'<div class="kpi {cls}">' + "".join(
        f"<div><b>{e(b)}</b><span>{e(s)}</span></div>" for b, s in pairs) + "</div>"


LLMS_HEAD = f"""# Hylex Energy Consulting

> Global fabrication, procurement, engineering and project delivery for EPC companies and asset owners. Hylex takes ownership of the fabrication execution process from shop readiness and sourcing through QA, NDE, FAT and logistics, delivered through fabrication and engineering hubs in China, Vietnam and Mexico, with headquarters in the Energy Corridor, Houston, Texas.

## Key facts
- Four services: engineering and design, global procurement, fabrication delivery, project controls and lifecycle reporting
- Houston holds the client interface, engineering coordination, procurement and QA; the hubs hold the capacity, the yards and the load out
- Capacity attribution: every tonnage, dia-inch and square metre figure below is nameplate capacity declared by the partner workshops and checked on audit. It is capacity available to a Hylex managed program, not Hylex output, and Hylex does not own the yards
- Pipe spooling over 250,000 dia-inches a month across the workshops
- Structural steel and platework over 50,000 tons a year
- Pressure vessels and columns to 8 m diameter and 150 mm wall, single units over 300 tons
- Pre assembled modules 1,000 to 3,000 tons and up to 32 m long
- Over 16,000 m2 of surface preparation and coating, including TSA, FBE, epoxy and galvanizing
- Over 500 prequalified manufacturers and OEMs; strategic sourcing gives an indicative 20 to 40 percent saving against local procurement, priced per scope rather than guaranteed
- Fabricated and tested to ASME, API, PED, EN, ISO, NORSOK M-501 and ISO 12944
- China hub: over 200,000 dia-inches a month, over 40,000 tons a year structural, modules to 3,000 tons
- Vietnam hub: 195,000 m2 yard, 31,000 m2 covered workshops, 260 t gantry cranes, 312 m private jetty with 10,000 DWT load out
- Mexico hub: Monterrey, 4,000 to 5,000 spools a month, 34,000 factored dia-inches a week, 11 hectare yard, 100,000 sq ft coating facility, inside USMCA
- Sectors: chemical, LNG terminals, downstream, power, mining and semiconductor
- Separate line of work: industrial AI systems for estimating, sales pipeline, shop floor tracking and a private agent on the client's own server
- Every enquiry is handled by a principal, answered within one working day

"""

CODES = ('<div class="codes"><span>Fabricated and tested to</span>'
         '<b>ASME</b><b>API</b><b>PED</b><b>EN</b><b>ISO</b><b>NORSOK M-501</b><b>ISO 12944</b></div>')


# ---------------------------------------------------------------- pages
def home():
    body = f"""<section class="xh2"><div class="wrap">
<div class="top"><b>Four locations, one program</b><span>Houston, China, Vietnam, Mexico</span></div>
<div class="hg">
<div class="hcopy">
<h1>We run the fabrication program. <em>You run the project.</em></h1>
<p class="sub">Hylex takes complete ownership of fabrication execution for EPC companies and asset owners. Engineering, global procurement, fabrication and project controls, under one owner from concept to commissioning.</p>
<div class="cta"><a class="btn p" href="contact.html"><span>Send us the scope</span></a><a class="btn" href="services.html"><span>What we do</span></a></div>
{CODES}
</div>
<div class="trav">
<div class="tvh"><b>What leaves your desk</b><span>Signed over to Hylex</span></div>
<ol>
<li><a href="network.html"><b>Qualifying and auditing the workshops</b><span class="sk">HYLEX</span></a></li>
<li><a href="procurement.html"><b>Chasing material certs back to the heat number</b><span class="sk">HYLEX</span></a></li>
<li><a href="capability.html#qa"><b>Running the inspection and NDE regime</b><span class="sk">HYLEX</span></a></li>
<li><a href="digital.html"><b>Every shop turned into one progress report</b><span class="sk">HYLEX</span></a></li>
<li><a href="capability.html"><b>Coating, FAT and load out coordination</b><span class="sk">HYLEX</span></a></li>
</ol>
<p class="tvf">You hold the record book, not the coordination.</p>
</div>
<div class="hpic"><figure class="hshot"><img src="img-piperacks.jpg" alt="Galvanised pipe racks and spools laid out in the fabrication shop" fetchpriority="high" width="784" height="1125"><figcaption>Pipe racks and spools, shop assembled</figcaption></figure></div>
</div>
</div></section>

<section class="s"><div class="wrap"><div class="eb">What we do</div><h2>One partner, the whole lifecycle</h2>
<p class="lead">Four disciplines under one owner, so nothing falls between a designer, a buyer and a workshop.</p>
<div class="doors">
<div class="door"><div class="eb"><b>Engineering and design</b></div><h3>Fabrication ready execution</h3>
<p>Detailed shop drawings, 3D models, clash checks and datasheets, from FEED through as built.</p>
<div class="lk"><a href="engineering.html">Engineering</a></div></div>
<div class="door"><div class="eb"><b>Procurement</b></div><h3>Global sourcing under one owner</h3>
<p>Vendor qualification, audits, commercial negotiation, expediting and logistics coordination across China, Vietnam and Mexico.</p>
<div class="lk"><a href="procurement.html">Procurement</a></div></div>
<div class="door"><div class="eb"><b>Fabrication delivery</b></div><h3>Pipe spools to complete modules</h3>
<p>Pipe spooling, pressure vessels, structural steel, platework and turnkey skid systems through a network of qualified workshops.</p>
<div class="lk"><a href="capability.html">Capability</a><a href="network.html">The hubs</a></div></div>
<div class="door"><div class="eb"><b>Project controls</b></div><h3>Progress you can see</h3>
<p>Real time weld inch tracking, fabrication dashboards, NDE reporting, material traceability and digital manufacturing record books.</p>
<div class="lk"><a href="digital.html">Project controls</a></div></div>
</div></div></section>

<section class="s dark-s"><div class="wrap"><div class="eb">Scale</div><h2>What can the fabrication network take on?</h2>
<p class="lead">Capacity held across the hubs, available to one program without you qualifying a single workshop.</p>
{kpis([("250,000+", "Dia-inches of pipe spooling per month across the workshops"),
       ("50,000+", "Tons a year of structural steel and platework"),
       ("8 m / 150 mm", "Vessel diameter and wall thickness, single units over 300 tons"),
       ("1,000 to 3,000 t", "Pre assembled modules, up to 32 m in length")])}
<p class="prov">Nameplate capacity declared by the partner workshops and checked on audit. It is capacity available to your program, not Hylex output.</p>
<div class="cta" style="margin-top:30px"><a class="btn" href="capability.html"><span>Full fabrication scope</span></a></div></div></section>

<section class="s"><div class="wrap"><div class="eb">Global network</div><h2>Houston decides. The hubs build.</h2>
<p class="lead">Houston holds the client interface, the engineering coordination and the procurement. The fabrication hubs carry the capacity, the yards and the load out.</p>
<div class="netsplit">
<figure class="wide"><img src="img-structural.jpg" alt="Structural steel frame fabricated for load out, the member weight stencilled on the web" loading="lazy" width="600" height="600"><figcaption>Heavy structural, fabricated and marked for load out. The weight on the member is the first entry in its record.</figcaption></figure>
<div class="sheet plain"><div class="hd"><b>The network</b><span>Who does what, and where</span></div>
<ol>
<li><i>Houston, Texas</i><b>The interface</b><span>Client contact, engineering coordination, procurement and QA.</span></li>
<li><i>China</i><b>Heavy fabrication</b><span>Full capability, mega module assembly, engineering support.</span></li>
<li><i>Vietnam</i><b>Yard and jetty</b><span>Heavy structural, modular assembly, deep sea load out.</span></li>
<li><i>Mexico</i><b>Nearshore</b><span>Monterrey spooling and coating, inside USMCA.</span></li>
</ol></div>
</div>
<div class="cta" style="margin-top:38px"><a class="btn" href="network.html"><span>The global network</span></a></div></div></section>

{buyer_q([p["slug"] for p in POSTS[:3]])}

<section class="s book"><div class="wrap"><div class="eb">The record book</div>
<div class="bhead"><h2>At load out you get this, not a coordination problem</h2>
<p class="lead">Everything signed over on that sheet closes into one manufacturing data record. Every hold point, every certificate and every test ends up in the book, so the asset arrives with its own history attached.</p></div>
<div class="mdr"><div class="hd"><b>Manufacturing data record</b><span>Contents, as issued at handover</span></div>
<ol>
<li><span class="sk">ITP</span><b>Inspection and test plan, every hold point signed</b></li>
<li><span class="sk">WPS</span><b>Welding procedures and procedure qualification records</b></li>
<li><span class="sk">WQT</span><b>Welder qualification certificates against the procedures used</b></li>
<li><span class="sk">MTR</span><b>Material test reports, traced to the heat number on the piece</b></li>
<li><span class="sk">NDE</span><b>Radiography, ultrasonic, magnetic particle and dye penetrant reports</b></li>
<li><span class="sk">DIM</span><b>Dimensional and fit up reports</b></li>
<li><span class="sk">PT</span><b>Pressure and leak test records</b></li>
<li><span class="sk">DFT</span><b>Surface preparation, film thickness and adhesion records</b></li>
<li><span class="sk">AB</span><b>As built drawings with the red lines integrated</b></li>
<li><span class="sk">NCR</span><b>Non conformance reports and how each one was closed</b></li>
</ol></div>
<p class="note">Fabrication stops being your problem to manage because the proof of it leaves with the steel. No procurement, inspection or fabrication specialists on your staff. One team owning cost, schedule, quality and compliance. One progress picture instead of a spreadsheet from every shop.</p>
<div class="cta" style="margin-top:36px"><a class="btn" href="digital.html"><span>How the record is built</span></a></div></div></section>

{end_band("Send us the scope", "Drawings, datasheets and specification. We reply within one working day.")}"""
    ld = [
        {"@context": "https://schema.org", "@type": "Organization", "@id": ORG_ID,
         "name": "Hylex Energy Consulting", "alternateName": "Hylex Energy",
         "sameAs": [LI_COMPANY],
         "founder": {"@type": "Person", "@id": PERSON_ID, "name": FOUNDER,
                     "url": SITE + "/about", "sameAs": [LI_PERSON]},
         # logo is the wordmark, not the 512 px app icon. streetAddress dropped: "Energy Corridor" is a
         # district, not a street, and a wrong address in schema is worse than none (4 Nov).
         "url": SITE + "/", "logo": f"{SITE}/hylex-logo.png", "email": EMAIL, "telephone": TEL_US,
         "address": {"@type": "PostalAddress",
                     "addressLocality": "Houston", "addressRegion": "TX", "addressCountry": "US"},
         "description": "Global fabrication, procurement, engineering and project delivery for EPC companies and asset owners."},
        {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#website",
         "name": "Hylex Energy Consulting",
         "alternateName": "Hylex Energy", "url": SITE + "/", "inLanguage": "en",
         "publisher": {"@id": ORG_ID}},
    ]
    return page("index.html", "Hylex Energy Consulting | Global fabrication, procurement and project delivery",
                "End to end fabrication program management for EPC companies and asset owners. Engineering, global procurement, fabrication and project controls through hubs in China, Vietnam and Mexico.",
                body, "index.html", ld)


def services():
    body = f"""{banner(['<a href="index.html">Home</a>', 'What we do'], "Full fabrication management",
        "Hylex takes complete ownership of the fabrication execution process from day one, so your procurement and project teams can stay on strategy while we carry the technical, commercial and operational load.", "What we do")}

<section class="s"><div class="wrap"><div class="eb">The four parts</div><h2>What does a fabrication program manager take on?</h2>
<div class="nlist">
<div><b>Fabrication program management</b><ul><li>End to end oversight from shop readiness and sourcing to QA, NDE, FAT and logistics</li><li>Every interface managed between your engineering team, the fabricators, the inspectors and the freight forwarders</li></ul></div>
<div><b>Procurement and vendor ownership</b><ul><li>Single point of accountability for supplier selection, qualification, contracting and expediting</li><li>Your procurement team does not have to run the RFPs or the audits</li></ul></div>
<div><b>Technical and QA oversight</b><ul><li>Fabrication technical reviews, review and acceptance of the shop WPS and PQR, inspection regimes and document control</li><li>Reviewed by our own subject matter experts rather than taken on the shop word, with the qualification records staying where the code puts them, with the manufacturer</li></ul></div>
<div><b>Project controls and lifecycle reporting</b><ul><li>Progress dashboards, weld inch tracking, NDE reporting and material traceability</li><li>Complete digital manufacturing record books and as built data at handover</li></ul></div>
</div></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="split">
<div><div class="eb">Houston</div><h2>North American governance over Asian capacity</h2>
<p>The Houston office holds early engagement and feasibility, multi discipline design oversight, vendor prequalification and material strategy, a single point of contact for milestone reporting and change management, and QA and NDE coordination including third party audits.</p>
<p><a class="btn" href="network.html#houston">The Houston hub</a></p></div>
<div><img src="img-shopfloor.jpg" alt="Fabrication workshop floor with assemblies in progress" loading="lazy"></div>
</div></div></section>

<section class="s"><div class="wrap"><div class="eb">Why it matters</div><h2>What changes for your team when fabrication is managed for you?</h2>
<div class="tags">
<div>Zero internal burden<span>No procurement, inspection or fabrication specialists on staff.</span></div>
<div>Single point accountability<span>One team owns cost, schedule, quality and compliance.</span></div>
<div>Faster mobilisation<span>No procurement delay, no staffing gap, no technical onboarding.</span></div>
<div>Optimised outcomes<span>A qualified global network instead of whoever is already on the approved list.</span></div>
<div>Predictable reporting<span>One progress picture, not a spreadsheet from every shop.</span></div>
<div>Clean handover<span>Digital record books, as built data and maintenance packages at completion.</span></div>
</div></div></section>

{end_band("Put a scope in front of us", "Send the drawings and the specification. We come back with the execution plan, not just a price.")}"""
    return page("services.html", "What we do | Hylex Energy Consulting",
                "Fabrication program management, procurement and vendor ownership, technical and QA oversight, and project controls for EPC companies and asset owners.",
                body, "services.html", [service_ld("Fabrication program management", "End to end management of fabrication execution for EPC companies and asset owners, from shop readiness and sourcing to QA, NDE, FAT and logistics.", "/services")])


def engineering():
    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="services.html">What we do</a>', 'Engineering'],
        "Engineering that bridges design and the shop floor",
        "A full spectrum of engineering services that turn complex project requirements into buildable, optimised and cost effective solutions, from front end studies through detailed design to as built.", "Engineering")}

<section class="s"><div class="wrap"><div class="eb">Core capabilities</div><h2>Which engineering does Hylex cover, from FEED to as built?</h2>
<div class="nlist">
<div><b>Front end design</b><ul><li>Feasibility studies, conceptual layouts and early cost modelling to de risk decisions before fabrication</li><li>Process flow diagrams, P&amp;IDs and basis of design aligned to your objectives</li></ul></div>
<div><b>3D modelling</b><ul><li>Full plant modelling with clash detection and routing optimisation</li><li>PDMS, SmartPlant and E3D, with digital twin integration</li></ul></div>
<div><b>Detailed design</b><ul><li>Piping isometrics, structural fabrication drawings, equipment layouts and installation schematics</li><li>Build ready documentation tied into the procurement and fabrication workflow</li></ul></div>
<div><b>Process, mechanical and structural</b><ul><li>Pressure vessel and heat exchanger design to ASME, EN and PED</li><li>Modularisation, skid layout engineering and structural calculations optimised for transport</li></ul></div>
<div><b>As built and lifecycle</b><ul><li>Red line integration, as built documentation and predictive maintenance data</li><li>Continuing support for modifications, upgrades and expansion</li></ul></div>
</div></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="split rev">
<div><div class="eb">Process technology</div><h2>Separation and water treatment packages</h2>
<p>Through a specialist engineering partner we supply proprietary process systems with a field record across offshore platforms, FPSOs and onshore facilities.</p>
<div class="nlist" style="margin-top:20px">
<div><b>Dehydration</b><p>Removes over 85 percent of water from production streams under 50 percent water cut, taking oil in water below 30 mg/L. Compact, with no moving parts.</p></div>
<div><b>Hydrocyclone and CFU</b><p>Hydrocyclone takes oil in water from under 1000 mg/L to under 100 mg/L. Compact flotation takes it below 30 mg/L.</p></div>
<div><b>Ultrafiltration</b><p>Removes particulates and organics from 0.002 to 0.1 micron, ten times the anti fouling performance of conventional membranes, Class A1 water for reinjection.</p></div>
<div><b>Biofilm wastewater</b><p>Up to 99 percent media fill with no clogging, for high COD and high turbidity streams offshore and in petrochemical plants.</p></div>
</div>
<p class="src">Performance figures are the partner published data for the equipment, confirmed per project against your own stream and specification.</p></div>
<div><img src="img-processunit.jpg" alt="Process package under assembly in the workshop" loading="lazy"></div>
</div></div></section>

{end_band("Send the drawings", "Feasibility, detailed design, or a package that needs engineering before anyone can build it.")}"""
    return page("engineering.html", "Engineering | Hylex Energy Consulting",
                "FEED, 3D modelling and digital twin, detailed design and shop drawings, pressure vessel and structural engineering to ASME, EN and PED, plus proprietary separation and water treatment packages.",
                body, "engineering.html", [service_ld("Engineering and design", "FEED, 3D modelling, detailed design and shop drawings, pressure vessel and structural engineering to ASME, EN and PED.", "/engineering")])


def procurement():
    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="services.html">What we do</a>', 'Procurement'],
        "Global sourcing without the procurement overhead",
        "Comprehensive sourcing across China, Vietnam, Mexico and other manufacturing regions, so every project has the right materials and equipment, on time, on budget and compliant with international standards.", "Procurement")}

<section class="s"><div class="wrap">
{kpis([("500+", "Prequalified manufacturers and OEMs across piping, structural, mechanical, E&I and specialty equipment"),
       ("20 to 40%", "Indicative saving against local procurement through strategic sourcing, priced per scope against your own baseline"),
       ("3 regions", "China, Vietnam and Mexico, so tariff and trade exposure is not single sourced")], "k3")}
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">What it covers</div><h2>What does global procurement for an energy project cover?</h2>
<div class="nlist">
<div><b>Full lifecycle sourcing</b><ul><li>Material requisition through delivery and documentation</li><li>Vendor qualification, auditing, commercial negotiation and compliance verification</li><li>Expediting, inspection coordination and logistics planning in one managed process</li></ul></div>
<div><b>Regional specialisation</b><ul><li>China: cost effective high volume manufacturing and short lead times</li><li>Vietnam: tariff resilient sourcing with competitive labour and logistics</li><li>Mexico: nearshore supply for USMCA projects with less customs complexity</li></ul></div>
<div><b>Cost and risk</b><ul><li>Multi region options reduce tariff exposure, trade disruption and single source dependency</li><li>Prequalified vendor base compliant with ASME, API, PED and IEC</li><li>Direct relationships with steel mills, foundries, valve and instrumentation suppliers</li></ul></div>
<div><b>Logistics and delivery</b><ul><li>Global transport, export packing, sea freight planning and delivery scheduling</li><li>Shipment tracking and customs documentation so the package does not sit at the port</li></ul></div>
</div></div></section>

<section class="s"><div class="wrap"><div class="split">
<div><div class="eb">Delivered</div><h2>The scope arrives as one consignment, not six</h2>
<p>Packing, freight and documentation are planned with the fabrication schedule rather than after it. One party is answerable for what lands on your site and when.</p>
<p><a class="btn" href="contact.html">Send a material list</a></p></div>
<div><img src="img-logistics.jpg" alt="Container vessel loaded for export" loading="lazy"></div>
</div></div></section>

{end_band("Send a material list or a vendor scope", "We come back with sourcing options by region, with the cost and the lead time against each.")}"""
    return page("procurement.html", "Procurement | Hylex Energy Consulting",
                "Global sourcing with vendor qualification, audits, expediting and logistics. Over 500 prequalified manufacturers across China, Vietnam and Mexico, compliant to ASME, API, PED and IEC.",
                body, "procurement.html", [service_ld("Global procurement and sourcing", "Vendor qualification, audits, commercial negotiation, expediting and logistics across China, Vietnam and Mexico.", "/procurement")])


def capability():
    body = f"""{banner(['<a href="index.html">Home</a>', 'Capability'], "Overall fabrication capability",
        "Fully integrated fabrication through a network of specialised facilities across China, Vietnam and Mexico, from piping and pressure vessels to modular units and complete process packages.", "Capability")}

<section class="s"><div class="wrap">
{kpis([("250,000+", "Dia-inches of pipe spooling per month"),
       ("50,000+", "Tons a year, structural steel and platework"),
       ("300+ tons", "Single unit vessel weight, up to 8 m diameter and 150 mm wall"),
       ("16,000+ m²", "Surface preparation and coating facilities")])}
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">Scope</div><h2>What can the workshops fabricate?</h2>
<div class="pcards">
<figure><img src="img-piperacks.jpg" alt="Pipe spools racked after fabrication" loading="lazy"><figcaption><b>Pipe spooling and piping systems</b><ul><li>Over 250,000 dia-inches a month across multiple workshops</li><li>CNC cutting and beveling, automated welding, hydrotesting</li><li>Digital traceability on every spool</li></ul></figcaption></figure>
<figure><img src="img-structural.jpg" alt="Structural steel frame fabricated and painted" loading="lazy"><figcaption><b>Structural steel and platework</b><ul><li>Over 50,000 tons a year of pipe racks, structures and platforms</li><li>Heavy frameworks and large assembly bays</li><li>Load out quays for mega module construction</li></ul></figcaption></figure>
<figure><img src="img-vessels.jpg" alt="Row of pressure vessels completed in the workshop" loading="lazy"><figcaption><b>Pressure vessels, exchangers and columns</b><ul><li>Diameters to 8 m, wall thickness to 150 mm</li><li>Single unit weights over 300 tons</li><li>Built to ASME, PED, API and EN</li></ul></figcaption></figure>
<figure><img src="img-skid.jpg" alt="Packaged process skid complete with piping and instruments" loading="lazy"><figcaption><b>Modular skids and turnkey units</b><ul><li>Pre assembled modules over 1,000 tons and 32 m long</li><li>Mechanical, piping, E&amp;I and coating integrated</li><li>Delivered plug and play</li></ul></figcaption></figure>
<figure><img src="img-column.jpg" alt="Large diameter column under welding" loading="lazy"><figcaption><b>Specialised materials</b><ul><li>Stainless, duplex, super duplex and clad materials</li><li>Surface engineering including TSA, FBE, epoxy and galvanizing</li><li>Coating to ISO 12944 and NORSOK M-501</li></ul></figcaption></figure>
<figure><img src="img-platework.jpg" alt="Access platform and handrail assembly" loading="lazy"><figcaption><b>Platework and secondary steel</b><ul><li>Access platforms, handrails, gratings and ladders</li><li>Pipe supports, guides, anchors, shoes and trunnions</li><li>Engineered to the process and load case</li></ul></figcaption></figure>
</div></div></section>

<section class="s" id="package"><div class="wrap"><div class="eb">On a package</div><h2>What can we meet on your package?</h2>
<p style="max-width:68ch">Send the requirements as you wrote them. We answer each one, and say plainly where we cannot.</p>
<ul class="chk" style="max-width:68ch">
<li>Basic and detailed engineering, with native model files and non native exports</li>
<li>PE stamped design in the project state, through our engineering partner, for structural packages</li>
<li>Fabrication at a shop certified to the code and specification the package calls for</li>
<li>Material to the ASTM or ASME grades specified, with no substitution unless you approve it</li>
<li>Galvanizing or paint system as specified, by area</li>
<li>Delivery to site, sequenced to your construction plan</li>
</ul>
<h3 style="margin-top:28px">Stick built or modular?</h3>
<p style="max-width:68ch">We price both and you compare them on cost and schedule. Shipping empty modules often does not pay, because you are paying to move air. Modules start to win when they arrive with the pipe, cable tray or equipment already installed, and we will price that option too.</p>
<p style="max-width:68ch">If you need an NDA before you share drawings, send it and we will sign it.</p>
</div></section>

<section class="s" id="qa"><div class="wrap"><div class="split rev">
<div><div class="eb">Quality</div><h2>How is quality controlled across the hubs?</h2>
<p>Comprehensive inspection and test plans, non destructive examination covering VT, MT, PT, RT, UT and PMI, factory acceptance testing and complete documentation packages.</p>
<p>Progress is reported as real time weld inch tracking and fabrication dashboards, and the manufacturing record book is delivered digitally.</p>
<p><a class="btn p" href="quality.html">How quality is verified</a> <a class="btn" href="digital.html">How progress is reported</a></p>
{CODES}</div>
<div><img src="img-welder.jpg" alt="Welder working on a pipe spool" loading="lazy"></div>
</div></div></section>

<section class="s" id="sectors" style="background:var(--soft)"><div class="wrap"><div class="eb">Sectors</div><h2>Which sectors does Hylex fabricate for?</h2>
<div class="tags">
<div>Chemical<span>Process plant, reactors and utilities.</span></div>
<div>LNG terminals<span>Cryogenic piping, modules and storage support steel.</span></div>
<div>Downstream<span>Refinery units, exchangers and pipe racks.</span></div>
<div>Power<span>Boiler steel, ducting and balance of plant.</span></div>
<div>Mining<span>Processing structures, chutes, tanks and platework.</span></div>
<div>Semiconductor<span>High purity piping, skids and clean utility packages.</span></div>
<div>Data centers<span>Structural steel, pipe racks, cooling skids and module frames.</span></div>
</div></div></section>

{end_band("Send a fabrication scope", "Drawings, line lists or an equipment schedule. We come back with capacity, route and lead time.")}"""
    return page("capability.html", "Fabrication capability | Hylex Energy Consulting",
                "Pipe spooling over 250,000 dia-inches a month, 50,000 tons a year of structural steel, pressure vessels to 8 m diameter, modules over 1,000 tons, with integrated QA, NDE and digital reporting.",
                body, "capability.html", [service_ld("Fabrication delivery", "Pipe spooling, pressure vessels, structural steel, platework and turnkey modular skid systems.", "/capability")])


HUBS = {
    "china": dict(
        name="China", title="Pipe spool, vessel and structural fabrication in China", img="img-hub-china.jpg",
        lead="China is the backbone of the delivery platform, combining fabrication capacity, heavy engineering and modularisation at a scale and flexibility that is hard to match elsewhere.",
        kpi=[("200,000+", "Dia-inches of pipe spooling per month"),
             ("40,000+", "Tons a year of structural steel and platework"),
             ("to 3,000 tons", "Pre assembled module weight"),
             ("30 to 50%", "Indicative saving against Western markets, priced per scope")],
        blocks=[
            ("Pipe spooling and piping", ["Automated cutting, welding and hydrotesting", "Full digital traceability on every spool"]),
            ("Vessels and exchangers", ["Diameter to 8 m, wall thickness to 150 mm, single units over 300 tons", "ASME, PED and API certified fabrication and testing"]),
            ("Structural and platework", ["Large scale pipe racks, modules and steel frameworks", "Annual output over 40,000 tons"]),
            ("Modular skids and packages", ["Integrated piping, mechanical, E&amp;I, insulation and coatings", "Pre assembled, tested and loaded out complete"]),
            ("Heavy yard assembly", ["One of the largest heavy industrial assembly yards in Asia", "Pre assembly before shipment cuts site labour and installation schedule"]),
            ("Sourcing and supply chain", ["Access to steel mills, component OEMs and raw material suppliers", "Mature domestic ecosystem with supplier redundancy"]),
        ],
        desc="China fabrication and engineering hub: over 200,000 dia-inches of pipe spooling a month, 40,000 tons a year of structural steel, vessels to 8 m diameter and modules to 3,000 tons."),
    "vietnam": dict(
        name="Vietnam", title="Structural steel and module fabrication in Vietnam", img="img-structural.jpg",
        imgalt="Heavy structural module fabricated and painted for load out",
        lead="Vietnam covers heavy structural fabrication, modular assembly and integrated process units, with deep water load out and a trade position that gives EPCs an alternative to China based supply.",
        kpi=[("195,000 m²", "Total yard area, 136,000 m² outdoor fabrication and laydown"),
             ("31,000 m²", "Covered workshops, with 6,884 m² assembly bays at 22 m hook height"),
             ("260 t", "Heavy lift gantry crane capacity"),
             ("312 m", "Private jetty, 10,000 DWT load out, 20 t/m² quay bearing")],
        blocks=[
            ("Production capacity", ["Structural steel over 20,000 tons a year", "Pipe spooling over 180,000 dia-inches a year", "Process skids and modular units, over 60 units a year"]),
            ("Integrated facilities", ["Machining, cutting, rolling, cap forming and hot induction bending", "Dedicated blasting, painting and coating halls to ISO 12944 and NORSOK M-501", "Pressure vessel fabrication, piping, outfitting and pre dressing"]),
            ("Logistics and load out", ["Direct deep sea access from the private jetty", "Heavy haul SPMT handling and sea fastening engineering"]),
            ("Trade position", ["Section 301 is a China measure and does not apply to Vietnam origin. Section 232 still applies to covered steel articles", "Lets EPCs diversify sourcing and reduce trade exposure without losing cost position"]),
        ],
        desc="Vietnam fabrication hub: 195,000 m² yard, 312 m private jetty, 260 t gantry cranes, over 20,000 tons a year of structural steel and 180,000 dia-inches of pipe spooling."),
    "mexico": dict(
        name="Mexico", title="Pipe spool fabrication and coating in Monterrey, Mexico", img="img-hub-mexico.jpg",
        lead="Monterrey gives North American projects pipe spooling and industrial coating capacity an hour and a half from the Texas border, inside USMCA, with direct port and rail connections.",
        kpi=[("4,000 to 5,000", "Spools a month on a single shift"),
             ("34,000", "Factored dia-inches a week of welding throughput"),
             ("11 hectares", "Total yard area, 29,700 m² covered production space"),
             ("100,000 sq ft", "Coating facility with four blasting booths")],
        blocks=[
            ("Pipe spool fabrication", ["CNC cutting and beveling, multi process and automated welding", "Spoolgen detailing and SAM material tracking and allocation", "NDE and heat treatment services", "Real time spool tracking and data analytics"]),
            ("Blasting and coating", ["Ultra high solids and liquid coatings, thermal spray aluminium", "Climate controlled blasting and painting environments", "7,400 m² painting area, 3,350 m² weekly painting output"]),
            ("Structural pipe supports", ["Shop attached and field supports, guides, anchors, shoes, trunnions, base plates and dummy legs", "Engineered to the specific process and load requirement"]),
            ("Trade and workforce", ["Inside USMCA, an hour and a half from the Texas border", "Section 232 still applies to covered steel articles from Mexico unless an exemption applies, so we confirm the HTS line and origin basis for each package with your customs broker", '<a href="insight-tariffs-on-fabricated-steel-imported-into-the-us-2026.html" style="color:var(--green-d);font-weight:600">What tariffs apply in 2026</a>', "Direct port and rail connections for rapid export", "Licensed and accredited local workforce"]),
        ],
        desc="Mexico fabrication hub at Monterrey: 4,000 to 5,000 spools a month, 34,000 factored dia-inches a week, an 11 hectare yard and a 100,000 sq ft coating facility, inside USMCA."),
}


def hub(key):
    h = HUBS[key]
    blocks = "".join(f'<div><b>{e(t)}</b><ul>' + "".join(f"<li>{x}</li>" for x in items) + "</ul></div>"
                     for t, items in h["blocks"])
    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="network.html">Global network</a>', h["name"]],
        h["title"], h["lead"], "Fabrication hub")}

<section class="s"><div class="wrap">{kpis(h["kpi"])}</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">Capabilities</div><h2>What does the {h["name"]} hub fabricate?</h2>
<div class="nlist">{blocks}</div>
{CODES}</div></section>

<section class="s"><div class="wrap"><div class="split">
<div><div class="eb">In the network</div><h2>One program, routed to the right yard</h2>
<p>Scope is placed where the capacity, the trade position and the schedule fit, and the whole package still reports to one team in Houston. The other hubs cover what this one does not.</p>
<p><a class="btn" href="network.html">The global network</a></p></div>
<div><img src="{h['img']}" alt="{e(h.get('imgalt', h['title']))}" loading="lazy"></div>
</div></div></section>

{end_band("Send a scope for " + h["name"], "Drawings, line lists or an equipment schedule. We come back with capacity, route and lead time.")}"""
    hub_country = {"china": "China", "vietnam": "Vietnam", "mexico": "Mexico"}[key]
    ld = [{"@context": "https://schema.org", "@type": "Service",
           "name": h["title"], "description": h["desc"], "serviceType": "Fabrication and engineering",
           "url": f"{SITE}/hub-{key}", "provider": {"@id": ORG_ID},
           "areaServed": [{"@type": "Country", "name": c} for c in ("United States", hub_country)]}]
    return page(f"hub-{key}.html", f"{h['title']} | Hylex Energy Consulting", h["desc"], body,
                f"hub-{key}.html", ld)


def network():
    body = f"""{banner(['<a href="index.html">Home</a>', 'Global network'], "Hubs across North America and Asia",
        "Houston holds the client interface, the engineering coordination and the procurement. The fabrication hubs in China, Vietnam and Mexico carry the capacity, the yards and the load out.", "Global presence")}

<section class="s" id="houston"><div class="wrap"><div class="split">
<div><div class="eb">Houston, Texas</div><h2>Headquarters and global support hub</h2>
<p>The Houston office brings North American standards, project governance and client facing support to fabrication delivered on the other side of the world.</p>
<div class="nlist" style="margin-top:20px">
<div><b>Front end development</b><p>Early engagement, feasibility studies and cost modelling to de risk decisions before fabrication starts.</p></div>
<div><b>Engineering coordination</b><p>Multi discipline design oversight, 3D model integration and technical alignment with your requirements.</p></div>
<div><b>Procurement intelligence</b><p>Vendor prequalification, material strategy and commercial negotiation run by a dedicated procurement team.</p></div>
<div><b>Client interface</b><p>A single point of contact for project tracking, milestone reporting, document control and change management.</p></div>
<div><b>QA and inspection</b><p>QA specialists and NDE coordination, including third party audits and regulatory liaison.</p></div>
</div></div>
<div><img src="img-skid.jpg" alt="Completed process skid ready for despatch" loading="lazy"></div>
</div></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">Fabrication hubs</div><h2>Should the scope go to China, Vietnam or Mexico?</h2>
<div class="pcards p3">
<figure><img src="img-hub-china.jpg" alt="China fabrication and engineering hub" loading="lazy"><figcaption><b>China</b><p>Full fabrication, heavy yard and mega module assembly. Over 200,000 dia-inches a month and modules to 3,000 tons.</p><p style="margin-top:10px"><a href="hub-china.html" style="color:var(--green-d);font-weight:600">China hub</a></p></figcaption></figure>
<figure><img src="img-structural.jpg" alt="Heavy structural module fabricated and painted for load out" loading="lazy"><figcaption><b>Vietnam</b><p>Heavy structural work of the kind the Vietnam yard runs, on a 195,000 m² yard with a 312 m private jetty. Tariff resilient.</p><p style="margin-top:10px"><a href="hub-vietnam.html" style="color:var(--green-d);font-weight:600">Vietnam hub</a></p></figcaption></figure>
<figure><img src="img-hub-mexico.jpg" alt="Mexico fabrication hub at Monterrey" loading="lazy"><figcaption><b>Mexico</b><p>Monterrey spooling and coating, 1.5 hours from the Texas border, inside USMCA. Nearshore for North America.</p><p style="margin-top:10px"><a href="hub-mexico.html" style="color:var(--green-d);font-weight:600">Mexico hub</a></p></figcaption></figure>
</div></div></section>

<section class="s"><div class="wrap"><div class="eb">Why three</div><h2>Why source across three regions instead of one?</h2>
<div class="tags">
<div>Tariff exposure<span>Multi region options, so one trade decision does not reprice the package.</span></div>
<div>Schedule<span>Capacity found where the yard is free, not where the enquiry happened to land.</span></div>
<div>Load out<span>Deep water jetty for modules, nearshore rail and road for North American spools.</span></div>
</div></div></section>

{end_band("Not sure which hub fits?", "Send the scope. Routing, capacity and lead time come back with the offer.")}"""
    return page("network.html", "Global network | Hylex Energy Consulting",
                "Houston headquarters with fabrication and engineering hubs in China, Vietnam and Mexico. Capacity, yards, load out and trade position for EPC and owner projects.",
                body, "network.html")


def digital():
    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="services.html">What we do</a>', 'Project controls'],
        "Progress you can see, not progress you are told about",
        "Fabrication reported by piece and by weight, out of the shop's own records, so a program running in three countries reads as one picture rather than four spreadsheets.", "Project controls")}

<section class="s"><div class="wrap"><div class="eb">What you get</div><h2>What is reported from the shop floor, and where does it come from?</h2>
<table><tbody>
<tr><td>Progress and weld inch tracking</td><td>Fit up, welding and final check recorded by piece and by kilogram, read from the shop’s own workbooks rather than a percentage someone types in</td></tr>
<tr><td>Take off and quantities</td><td>Every sheet of the package read, spools and components counted, weighed and typed against the piping class, with conflicts raised before anyone prices them</td></tr>
<tr><td>NDE and inspection</td><td>Inspection results, hold point releases and repair rates tracked against the ITP as the work happens</td></tr>
<tr><td>Material traceability</td><td>Heat numbers, certificates and release notes tied to the piece, not filed separately and reconciled at the end</td></tr>
<tr><td>Documentation</td><td>A digital manufacturing record book that is built through the job and handed over complete, not assembled in the last week</td></tr>
<tr><td>Reporting</td><td>One progress picture across every hub, with the deadlines and the exceptions, in a brief you can forward</td></tr>
</tbody></table></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">In use</div><h2>Running systems, not screenshots of a demo</h2>
<p class="aip" style="max-width:720px;margin:0 0 26px">Three views from a working installation. Customer names and commercial figures are masked.</p>
<div class="shots">
<figure class="wide"><img src="img-sys-takeoff.jpg" alt="Bid package take off with spools counted, weighed and typed against the piping class" loading="lazy">
<figcaption><b>Take off from a bid package</b>A 69 page drawing set read sheet by sheet. Every spool typed, counted and weighed against the piping class, with the conflicts raised before pricing.</figcaption></figure>
<figure><img src="img-sys-shopfloor.jpg" alt="Shop floor progress tracker by piece and by weight" loading="lazy">
<figcaption><b>Shop floor</b>Progress by piece and by kilogram, fit up through final check, read from the shop’s own workbooks.</figcaption></figure>
<figure><img src="img-sys-pipeline.jpg" alt="Enquiry and package board tied to the mail threads" loading="lazy">
<figcaption><b>Package tracking</b>Every package on one board, updated from the correspondence rather than by hand, with the response time on each.</figcaption></figure>
</div></div></section>

<section class="s" id="how"><div class="wrap"><div class="eb">How it works</div><h2>Why the numbers hold up</h2>
<div class="steps" style="margin-top:8px">
<div><span>01</span><b>From the shop, not about it</b><p>Figures come out of the workbooks the shop already keeps, so reporting does not depend on anyone writing a status email.</p></div>
<div><span>02</span><b>By piece and by weight</b><p>Percent complete is derived from pieces and kilograms through each gate, which is hard to flatter.</p></div>
<div><span>03</span><b>Exceptions first</b><p>What is late, what failed inspection and what is waiting on a decision, ahead of what went fine.</p></div>
<div><span>04</span><b>One picture</b><p>Three hubs, one report. You do not reconcile three formats to find out where the program stands.</p></div>
</div></div></section>

{end_band("Ask for a sample progress report", "We will show you what the weekly looks like on a live package, with the names taken out.",
          ("Send an enquiry", "contact.html"), ("Ask for a sample", f"mailto:{EMAIL}?subject=Sample%20progress%20report"))}"""
    return page("digital.html", "Project controls | Hylex Energy Consulting",
                "Weld inch tracking, progress by piece and by weight from the shop's own records, NDE and inspection against the ITP, material traceability and a digital manufacturing record book.",
                body, "digital.html", [service_ld("Project controls and reporting", "Weld inch tracking, progress by piece and weight, NDE against the ITP, material traceability and digital manufacturing record books.", "/digital")])


SHOWCASE_FLOWS = json.load(open("parts/showcase-flows.json"))
STEP_TAG = {"trigger": "Starts", "tool": "Script", "ai": "AI", "gate": "Person decides", "output": "Result"}


def flow_steps(f):
    """One flow as numbered step cards; a gate may carry a plain note on what each answer does."""
    cards = []
    for i, n in enumerate(f["nodes"], 1):
        br = f'<p class="br">{e(n["note"])}</p>' if n.get("note") else ""
        cards.append(f'<div role="listitem" class="{n["type"]}"><span>{i:02d}</span><i>{STEP_TAG[n["type"]]}</i>'
                     f'<b>{e(n["label"])}</b><p>{e(n["sub"])}</p>{br}</div>')
    return f'<div class="steps flow" role="list">{"".join(cards)}</div>'


def showcase():
    desks = zip(("Desk one", "Desk two", "Desk three"), ("Estimating", "Sales", "Marketing"), SHOWCASE_FLOWS)
    flows = "".join(f'<div class="fl"><div class="eb">{d} · {k}</div><h3>{e(f["name"])}</h3><p>{e(f["summary"])}</p>{flow_steps(f)}</div>'
                    for d, k, f in desks)
    legend = " ".join(f"<i>{t}</i>" for t in STEP_TAG.values())
    return f"""<section class="s" id="showcase"><div class="wrap"><div class="eb">See it run</div><h2>Three jobs, step by step</h2>
<p class="lead">Each desk is a set of fixed steps. Scripts do the counting, the model does the reading, and a person makes every decision that leaves the building.</p>
<p class="flow-key">{legend}</p>
{flows}</div></section>"""


def industrial_ai():
    body = f"""{banner(['<a href="index.html">Home</a>', 'Industrial AI'], "More bids out, nothing dropped, found when buyers look",
        "A separate line of work. We build and run the estimating, sales and marketing systems behind our own fabrication programs, then set the same ones up for fabricators, suppliers and distributors on their own servers. Send one bid package and you get the take off and the clarification list back, so you can judge the work before you commit to anything.", "Industrial AI")}

<section class="s"><div class="wrap"><div class="eb">What we build</div><h2>What does an industrial AI consultant actually build?</h2>
<p class="lead">Three desks. Estimating turns a bid package into a priced offer. Sales keeps every enquiry answered and every account warm. Marketing gets you found by the buyer and by the assistant the buyer asks.</p>
<div class="doors">
<div class="door"><div class="eb"><b>Desk one</b></div><h3>Estimating and take off</h3>
<p>From the drawing set to the submission pack, priced against your own settled jobs rather than a generic rate book.</p></div>
<div class="door"><div class="eb"><b>Desk two</b></div><h3>Sales and follow up</h3>
<p>Every enquiry on one board, every promise closed, every quiet account chased on schedule.</p></div>
<div class="door"><div class="eb"><b>Desk three</b></div><h3>Marketing and search</h3>
<p>Found when a buyer searches, and cited when a buyer asks an AI assistant instead.</p></div>
<div class="door"><div class="eb"><b>Underneath</b></div><h3>A private agent</h3>
<p>On your own server, reading your own systems, working with your team in the chat app they already use.</p></div>
</div></div></section>

{showcase()}

<section class="s" id="estimating" style="background:var(--soft)"><div class="wrap"><div class="eb">Desk one</div><h2>Estimating and take off</h2>
<div class="nlist">
<div><b>Bid pack intake</b><ul>
<li>Drawings, specifications, data sheets, bills of quantity in Excel, Word documents and zipped packages read sheet by sheet</li>
<li>An intake brief, a scope and item table and the clarification list, before anyone opens a spreadsheet</li>
<li>A go or no go screen first, so estimating hours are not spent on a job you were never going to win</li></ul></div>
<div><b>Take off</b><ul>
<li>Pipe spools counted, weighed and typed against the piping class: dia inch and weld inches, B16.9 fittings, B16.5 flanges, B36.10 weights, radiography, hydrotest, post weld heat treatment and paint</li>
<li>Structural steel by section and weight band, with galvanising or paint area and non destructive testing</li>
<li>Platework and liners: chutes, bins, hoppers, ducting and spill trays, with wear plate, rubber, ceramic, polyurethane and UHMWPE separated</li>
<li>Vessels, tanks, header boxes and process skids split into frame, spools, supports and assembly</li>
<li>Conflicts and missing information raised as a flag register rather than assumed into a rate</li></ul></div>
<div><b>Pricing</b><ul>
<li>Priced against your own quoted, sent and settled jobs, with the error band measured before you trust it</li>
<li>Supplier and subcontract quotes benchmarked against your own price book, with the source shown</li>
<li>A fixed check every number passes before it leaves: terms, risk, rate source, cost floor, heavy wall, alloy, exchange rate, arithmetic and attachments</li>
<li>Revisions handled when the client asks for a discount, sends a draft purchase order or pushes terms</li></ul></div>
<div><b>Submission</b><ul>
<li>The client price schedule filled, the cover letter that leads with the offer, clarifications and deviations, delivery and payment schedules</li>
<li>One pack, assembled and checked, in your own house style</li></ul></div>
</div></div></section>

<section class="s" id="sales"><div class="wrap"><div class="eb">Desk two</div><h2>Sales and follow up</h2>
<div class="nlist">
<div><b>Nothing waits</b><ul>
<li>Who is owed a reply, across every mailbox, and what is overdue</li>
<li>Open loops found and closed: promises made and not kept, questions unanswered for days</li>
<li>Quiet accounts chased on schedule, with the silence verified against the live mailbox instead of a local log</li>
<li>Stale and at risk deals listed by days since the last real contact</li></ul></div>
<div><b>Before you call</b><ul>
<li>A one screen brief on the company: history, past enquiries, what was quoted, what went wrong last time</li>
<li>Account plans on the targets that matter, with the buying units and the people mapped</li>
<li>Prospect lists built from a profile you set, checked against who you already know</li>
<li>The warmest way in to a company you have never sold to</li></ul></div>
<div><b>After the meeting</b><ul>
<li>Calls joined, recorded and transcribed, then turned into a recap with the next actions</li>
<li>Follow up drafted on the thread it belongs to, for a person to release</li>
<li>Prequalification forms, vendor registrations and buyer questions answered from your own approved documents only</li></ul></div>
</div></div></section>

<section class="s" id="marketing" style="background:var(--soft)"><div class="wrap"><div class="eb">Desk three</div><h2>Marketing and search</h2>
<div class="nlist">
<div><b>Found</b><ul>
<li>Technical audit of the site: titles, structured data, speed, crawl, the pages a buyer actually searches for</li>
<li>Whether you appear when a buyer asks an AI assistant about your trade, scored against the rivals you name</li>
<li>Drift watched after every change, so a release does not quietly cost you the ranking you had</li></ul></div>
<div><b>Written like you</b><ul>
<li>Drafts rewritten so they read like a person in your business wrote them, in English or Chinese</li>
<li>Every claim on a deck or a page checked against a source before it ships, with the unprovable ones pulled</li>
<li>Client decks built in your own template from your verified facts and your own photographs</li></ul></div>
<div><b>Watching</b><ul>
<li>Competitor pages snapshotted and compared, material changes only, silence when nothing moved</li>
<li>Sourced and dated research on a market, a buyer or a technology, with the date on every claim</li></ul></div>
</div></div></section>

<section class="s"><div class="wrap"><div class="eb">What you receive</div><h2>What lands in your hands</h2>
<table><tbody>
<tr><td>Take off workbook</td><td>Every line with its quantity, weight and source, in Excel, ready for your estimator to price or to check</td></tr>
<tr><td>Priced sheet</td><td>The offer with its assumptions on the face of it, not buried inside a rate</td></tr>
<tr><td>Clarification list</td><td>What the package did not say, written as questions you can send to the client</td></tr>
<tr><td>Flag register</td><td>Conflicts, missing dimensions and anything that needed a decision, listed rather than assumed</td></tr>
<tr><td>Submission pack</td><td>Price schedule, cover letter, deviations and schedules, assembled and checked as one pack</td></tr>
<tr><td>Daily brief</td><td>Pipeline, deadlines and what is overdue, in one message instead of four spreadsheets</td></tr>
</tbody></table></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">In use</div><h2>Running systems, not screenshots of a demo</h2>
<p class="aip" style="max-width:720px;margin:0 0 26px">Three views from a working installation. Customer names and commercial figures are masked.</p>
<div class="shots">
<figure class="wide"><img src="img-sys-takeoff.jpg" alt="Bid package take off with spools counted, weighed and typed against the piping class" loading="lazy">
<figcaption><b>Take off from a bid package</b>A 69 page drawing set read sheet by sheet. Every spool typed, counted and weighed against the piping class, with the conflicts raised before pricing.</figcaption></figure>
<figure><img src="img-sys-pipeline.jpg" alt="Sales pipeline board tied to the mail threads" loading="lazy">
<figcaption><b>Pipeline</b>Every enquiry on one board, updated from the mailbox rather than by hand, with first reply time on each card.</figcaption></figure>
<figure><img src="img-sys-shopfloor.jpg" alt="Shop floor progress tracker by piece and by weight" loading="lazy">
<figcaption><b>Shop floor</b>Progress by piece and by kilogram, fit up through final check, read from the shop’s own workbooks.</figcaption></figure>
</div></div></section>

<section class="s" id="agent"><div class="wrap"><div class="eb">AI agent</div><h2>Can I run an AI agent on my own server instead of a cloud service?</h2>
<p class="aip" style="max-width:760px">A private agent that lives on your server, reads your systems, and works with your team in the chat app they already use.</p>
<div class="steps" style="margin-top:28px">
<div><span>01</span><b>Private server</b><p>Your cloud account and your data. Read only links to the mailbox, file server, ERP or MES. Scheduled jobs, backups and a watchdog.</p></div>
<div><span>02</span><b>Model with tools</b><p>Reads drawings, enquiries and spreadsheets. Takes off bills of material, drafts proposals, remembers your rules and decisions.</p></div>
<div><span>03</span><b>In your chat app</b><p>Telegram, WhatsApp or Teams. It answers what came in overnight and drafts the clarification list for you to send.</p></div>
<div><span>04</span><b>Human approval</b><p>Nothing goes to a client without a person releasing it. Separate brains per company, no data mixing.</p></div>
</div></div></section>

<section class="s" id="setup" style="background:var(--soft)"><div class="wrap"><div class="eb">How a setup runs</div><h2>From one bid package to a working desk</h2>
<div class="nlist">
<div><b>01 · Trial</b><p>Send one bid package. We return the take off and the clarification list, so you can judge the work before committing to anything.</p></div>
<div><b>02 · Your data</b><p>Past quotes, cost history and the mailbox connected, read only, on your own server.</p></div>
<div><b>03 · One desk first</b><p>Estimating, sales or marketing, whichever is costing you most. Running in weeks, not a programme.</p></div>
<div><b>04 · Then the rest</b><p>The second and third desks, the reporting and the agent, added once the first one is relied on.</p></div>
</div></div></section>

<section class="s" id="limits"><div class="wrap"><div class="eb">Straight about it</div><h2>What this does not do</h2>
<div class="nlist">
<div><b>Not engineering</b><p>No detailing, no connection design, no stamped calculations. The take off reads the drawings you already have.</p></div>
<div><b>Not a code checker</b><p>It does not sign a design off against AISC, AWS D1.1 or ACI 318, and it does not qualify a weld procedure. What it cannot resolve goes on the flag register for your engineer.</p></div>
<div><b>Not automatic pricing</b><p>Rates and margin stay yours. Every price is an input a person sets, and a person releases every document that leaves the building.</p></div>
<div><b>Not nesting or CAM</b><p>No plate nesting, no cut lists out of the model, no link into your machines.</p></div>
<div><b>Not a replacement for your estimator</b><p>It hands them the take off, the flags and the checks. The judgement stays theirs.</p></div>
</div></div></section>

<section class="s" id="checklist"><div class="wrap"><div class="eb">Free download</div><h2>The RFQ go / no-go checklist</h2>
<p class="aip" style="max-width:720px;margin:0 0 22px">Nine questions to answer before anyone spends an hour estimating. One page, no newsletter signup.</p>
<a class="btn p" href="checklist.html">Get the checklist</a></div></section>

<section class="s" id="playbook" style="background:var(--soft)"><div class="wrap"><div class="eb">Free download</div><h2>The Industrial AI Playbook</h2>
<p class="aip" style="max-width:720px;margin:0 0 22px">100 prompts, 12 skills and 12 agents for plants and fab shops, with a 30-day quick start. A PDF and a filterable spreadsheet.</p>
<a class="btn p" href="playbook.html">Get the free playbook</a></div></section>

{end_band("Send us one bid package", "We return the take off and a clarification list, so you can judge the work. No system access needed to start.",
          ("Send a package", "contact.html"), ("Ask about a setup", f"mailto:{EMAIL}?subject=Industrial%20AI%20setup"))}"""
    return page("industrial-ai.html", "Industrial AI | Hylex Energy Consulting",
                "Three desks for an industrial business: estimating and take off, sales and follow up, marketing and search, with a private AI agent on your own server.",
                body, "industrial-ai.html", [service_ld("Industrial AI systems", "Estimating and take off, sales and follow up, marketing and search, with a private AI agent on your own server, set up for fabricators, suppliers and distributors.", "/industrial-ai")])


def checklist():
    rows = """<div><b>01 · Can we talk to them at all?</b><p>Client or end owner on a do-not-contact list, or already held by a partner or distributor.</p></div><div><b>02 · Is it our size?</b><p>Inside the job size you win and make money on. Far smaller and overhead eats it, far larger and capacity and bonding bite.</p></div><div><b>03 · Do we make every product in scope?</b><p>Anything you never do needs a named partner before you bid, or it is a decline.</p></div><div><b>04 · Do we hold every certificate they demand?</b><p>Demanded and not held is a block unless the client accepts an alternative in writing. A capability is not a certificate.</p></div><div><b>05 · Do we have the weld procedures?</b><p>Duplex, chrome moly and nickel alloys need qualified procedures. Without them, count the weeks and the cost.</p></div><div><b>06 · Can we accept the incoterm and the date?</b><p>A delivered term carrying freight risk you have not priced, or a date no real lead time supports.</p></div><div><b>07 · Can we live with the terms?</b><p>Uncapped delay damages, a cap over 10 percent, uncapped liability, warranty over 24 months, payment after site arrival.</p></div><div><b>08 · What happened last time?</b><p>Past quotes, wins and losses with this client. With no record, say so rather than guess a win rate.</p></div><div><b>09 · Is there time?</b><p>Working days to the due date against the effort the pack actually needs.</p></div>"""
    form = r"""<form id="gf" class="inq" novalidate>
<input type="text" name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px">
<div class="fg"><label>Name*<input name="name" required></label><label>Work email*<input type="email" name="email" required></label>
<label>Company<input name="company"></label><label>What you fabricate<input name="scope" placeholder="Spools, structural, vessels, modules"></label></div>
<input type="hidden" name="type" value="Guide"><input type="hidden" name="lang" value="en">
<button class="btn p" type="submit">Send me the checklist</button>
<p id="gm" class="inqmsg" aria-live="polite"></p>
<p id="gd" class="inqmsg" hidden><a class="btn p" href="/Hylex-RFQ-Go-No-Go-Checklist.pdf" download>Download the PDF</a></p></form>
<style>.inq .fg{display:grid;grid-template-columns:1fr;gap:14px;max-width:820px;margin-bottom:18px}@media(min-width:700px){.inq .fg{grid-template-columns:1fr 1fr}}
.inq label{display:flex;flex-direction:column;font-size:14px;font-weight:600;color:var(--mute);gap:6px;min-width:0}
.inq input{width:100%;box-sizing:border-box;min-width:0;font:inherit;font-size:16px;border:1px solid #cfd3d6;border-radius:4px;padding:11px 12px;color:var(--ink)}
.inqmsg{margin-top:12px;font-weight:600}</style>
<script>(function(){var f=document.getElementById('gf'),m=document.getElementById('gm'),d=document.getElementById('gd');
f.addEventListener('submit',async function(e){e.preventDefault();
if(!f.name.value.trim()||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.value)){m.textContent='Please give your name and a valid work email.';return}
var sb=f.querySelector('button');if(sb.disabled)return;sb.disabled=true;
m.textContent='Sending...';try{var r=await fetch('/api/inquiry',{method:'POST',body:new FormData(f)});var j=await r.json();
if(j.ok){window.hxSent&&hxSent();m.textContent='Here it is. The download is below, and a copy of your details is with us.';d.hidden=false;sb.style.display='none'}
else{sb.disabled=false;m.textContent=j.error||'Could not send. Please email amac@hylexenergy.com for the checklist.'}}
catch(x){sb.disabled=false;m.textContent='Could not send. Please email amac@hylexenergy.com for the checklist.'}})})();</script>"""

    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="industrial-ai.html">Industrial AI</a>', 'RFQ checklist'],
        "The RFQ go / no-go checklist",
        "Nine questions to answer before anyone spends an hour estimating. Most shops lose more money pricing jobs they were never going to win than on jobs they priced wrong.", "Free download")}

<section class="s" id="get"><div class="wrap"><div class="eb">Get the PDF</div><h2>Where should it go?</h2>
<p class="aip" style="max-width:700px;margin:0 0 26px">Name and a work email, and the download appears on this page. No newsletter signup, and we will not pass your address on.</p>
{form}</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">What is in it</div><h2>Nine questions, scored before the estimate starts</h2>
<p class="aip" style="max-width:760px;margin:0 0 26px">Score each one pass, warn, block or unknown, and write down the evidence: the page, the clause, the email. The one page PDF carries the questions, the scoring and the four verdicts.</p>
<div class="nlist">{rows}</div></div></section>

{end_band("Want this run on every RFQ that lands?",
          "The same nine checks run automatically on an inbound package, with intake, quote checking, call prep and follow up beside them.",
          ("See the systems", "industrial-ai.html"), ("Ask about a setup", f"mailto:{EMAIL}?subject=RFQ%20checklist"))}"""
    return page("checklist.html", "RFQ go / no-go checklist | Hylex Energy Consulting",
                "Nine questions to answer before anyone spends an hour estimating, as a free one page PDF for fabricators.",
                body, "industrial-ai.html")


PLAYBOOK_FAQ = [
 ("Who is this for?", "Plant managers, operations and production managers, quality and maintenance leads, EHS coordinators, buyers and manufacturing engineers in industrial companies."),
 ("Do I need special software?", "No. You need an AI tool your company has approved and the ability to export data from your existing systems."),
 ("Is my data safe?", "The playbook does not collect your data. It includes rules on what to paste and what to keep out, so you can use it within your company's policies."),
 ("Is it really free?", "Yes. You get the full playbook after filling in the short form."),
 ("What is the AI process audit?", "A free 30-minute call where Hylex looks at one process in your plant with you and shows what an agent with a human checkpoint could look like for it. There is no obligation."),
]


def playbook():
    benefits = """<div><b>Built for job shops and heavy industry.</b><p>Prompts speak the language of fabrication, machining, process equipment, oilfield and energy supply, and plant maintenance: mill certs, weld repairs, hold points, burn tables, PM backlogs.</p></div>
<div><b>Clear inputs, finished outputs.</b><p>Every prompt tells you exactly what to paste in and what you get back, such as a ranked list, a draft NCR, or a customer-ready status note.</p></div>
<div><b>Works with the systems you already have.</b><p>If you can export a table from your ERP, MES, CMMS or a spreadsheet, you can use it today in your company-approved AI tool.</p></div>
<div><b>Human review built in.</b><p>Every agent blueprint stops at a named human checkpoint, and the governance section covers data handling and accuracy checks.</p></div>
<div><b>A 30-day plan to get started.</b><p>One area, one owner, real data, and a clear decision on day 30.</p></div>"""
    inside = """<div><b>100 prompts</b><p>Across 10 areas: production planning, shop floor and OEE, quality and NCR/CAPA, maintenance and reliability, safety and EHS, purchasing and suppliers, cost and variance (actual vs. standard), workforce, engineering changes, and customer orders and on-time delivery.</p></div>
<div><b>12 reusable skills</b><p>Such as a shop data normalizer, a tolerance and units checker and a root cause interviewer.</p></div>
<div><b>12 agent blueprints</b><p>With trigger, inputs, steps, systems touched, deliverable and human checkpoint.</p></div>
<div><b>30-day quick start</b><p>Laid out week by week.</p></div>
<div><b>Governance rules</b><p>For data handling, human review and accuracy.</p></div>
<div><b>Two files</b><p>Delivered as a PDF and a filterable spreadsheet.</p></div>"""
    roles = ["Plant or General Manager", "Operations or Production", "Quality", "Maintenance or Reliability", "EHS",
             "Purchasing or Supply Chain", "Engineering", "Owner or Executive", "Other"]
    sizes = ["1 to 49", "50 to 199", "200 to 499", "500 to 999", "1,000 or more"]
    opts = lambda xs: '<option value="">Choose one</option>' + "".join(f"<option>{e(x)}</option>" for x in xs)
    form = f"""<form id="pf" class="inq" method="post">
<p class="aip" style="max-width:700px;margin:0 0 26px">Fill in the short form and the download appears on this page.</p>
<input type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px">
<div class="fg"><label>First name*<input name="first_name" autocomplete="given-name" required pattern=".*\\S.*"></label><label>Last name*<input name="last_name" autocomplete="family-name" required pattern=".*\\S.*"></label>
<label>Work email*<input type="email" name="email" autocomplete="email" required></label><label>Company*<input name="company" autocomplete="organization" required></label>
<label>Role*<select name="role" required>{opts(roles)}</select></label><label>Company size (employees)*<select name="size" required>{opts(sizes)}</select></label>
<label class="full">Biggest bottleneck right now (optional)<textarea name="bottleneck" rows="3"></textarea></label></div>
<input type="hidden" name="name"><input type="hidden" name="type" value="Guide"><input type="hidden" name="lang" value="en"><input type="hidden" name="guide" value="playbook">
<button class="btn p" type="submit">Send me the playbook</button>
<p class="src">By submitting, you agree that Hylex Energy may email you about the playbook. We do not share your details.</p>
<p id="pm" class="inqmsg" aria-live="polite"></p></form>
<div id="pd" hidden><h3 tabindex="-1">Your playbook is ready</h3>
<div class="cta"><a class="btn p" href="/Hylex-Industrial-AI-Playbook.pdf" download>Download the PDF</a><a class="btn" href="/Hylex-Industrial-AI-Playbook.xlsx" download>Download the spreadsheet</a></div>
<h3>Where to start</h3><p>Open the Quick Start sheet and pick one area with a visible pain point. Run five prompts from that category on real data this week.</p>
<h3>Want help picking the first process?</h3><p>Book a free 30-minute AI process audit with Hylex.</p>
<button id="pa" class="btn p" type="button">Request the free audit</button>
<p id="pam" class="inqmsg" aria-live="polite" tabindex="-1"></p></div>
<style>.inq .fg{{display:grid;grid-template-columns:1fr;gap:14px;max-width:820px;margin-bottom:18px}}@media(min-width:700px){{.inq .fg{{grid-template-columns:1fr 1fr}}}}
.inq label{{display:flex;flex-direction:column;font-size:14px;font-weight:600;color:var(--mute);gap:6px;min-width:0}}.inq .full{{grid-column:1/-1}}
.inq input,.inq select,.inq textarea{{width:100%;box-sizing:border-box;min-width:0;font:inherit;font-size:16px;border:1px solid #cfd3d6;border-radius:4px;padding:11px 12px;color:var(--ink);background:#fff}}
.inqmsg{{margin-top:12px;font-weight:600}}#pd h3{{margin:28px 0 8px}}#pd h3:first-child{{margin-top:0}}#pd .cta{{margin:18px 0 8px}}#pd p{{max-width:68ch}}</style>
<script>(function(){{var f=document.getElementById('pf'),m=document.getElementById('pm'),d=document.getElementById('pd'),
a=document.getElementById('pa'),am=document.getElementById('pam'),x=f.elements,
fail='Could not send. Please email {EMAIL} and we will send the playbook.',afail='Could not send. Please email {EMAIL} to book the audit.';
async function post(b){{return (await fetch('/api/inquiry',{{method:'POST',body:b}})).json()}}
f.addEventListener('submit',async function(e){{e.preventDefault();
x.namedItem('name').value=x.first_name.value.trim()+' '+x.last_name.value.trim();
var sb=f.querySelector('button[type=submit]');if(sb.disabled)return;sb.disabled=true;
m.textContent='Sending...';try{{var j=await post(new FormData(f));
if(j.ok){{window.hxSent&&hxSent();f.hidden=true;d.hidden=false;d.querySelector('h3').focus()}}else{{sb.disabled=false;m.textContent=j.error||fail}}}}catch(_){{sb.disabled=false;m.textContent=fail}}}});
a.addEventListener('click',async function(){{var b=new FormData(f);b.set('type','Enquiry');b.delete('guide');
b.set('message','Requests the free 30-minute AI process audit after downloading the playbook.');
a.disabled=true;am.textContent='Sending...';try{{var j=await post(b);
if(j.ok){{a.style.display='none';am.textContent='Thanks. We have your request and will be in touch.';am.focus()}}else{{a.disabled=false;am.textContent=j.error||afail}}}}
catch(_){{a.disabled=false;am.textContent=afail}}}})}})();</script>"""
    faq = "".join(f'<div><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in PLAYBOOK_FAQ)

    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="industrial-ai.html">Industrial AI</a>', 'AI playbook'],
        "The Industrial AI Playbook: 100 prompts, 12 skills and 12 agents for plants and fab shops",
        "Ready-to-run AI prompts for the work that fills your week: schedules, shift reports, NCRs, maintenance backlogs, safety documents, purchasing and receiving, and customer order status. Written for build-to-order manufacturers, not consumer goods lines. Free download.", "Free download")}

<section class="s" id="benefits"><div class="wrap"><div class="eb">Benefits</div><h2>Written for build-to-order manufacturers</h2>
<div class="nlist">{benefits}</div>
<div class="cta" style="margin-top:28px"><a class="btn p" href="#get">Get the free playbook</a></div></div></section>

<section class="s" id="inside" style="background:var(--soft)"><div class="wrap"><div class="eb">What's inside</div><h2>100 prompts, 12 skills and 12 agent blueprints</h2>
<div class="nlist">{inside}</div></div></section>

<section class="s" id="get"><div class="wrap"><div class="eb">Get the playbook</div><h2>Get the free playbook</h2>
{form}</div></section>

<section class="s" id="faq" style="background:var(--soft)"><div class="wrap"><div class="eb">FAQ</div><h2>Before you download</h2>
<div class="faq">{faq}</div></div></section>

{end_band("Want these running as real agents in your plant?",
          "Book a free 30-minute AI process audit with Hylex.",
          ("Book the free audit", f"mailto:{EMAIL}?subject=AI%20process%20audit"), ("Get the free playbook", "#get"))}"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                          for q, a in PLAYBOOK_FAQ]}]
    return page("playbook.html", "Industrial AI Playbook | Hylex Energy Consulting",
                "100 prompts, 12 skills and 12 agents for plants and fab shops, as a free PDF and spreadsheet.",
                body, "industrial-ai.html", ld)


def about():
    body = f"""{banner(['<a href="index.html">Home</a>', 'About'], "Fabrication as a managed program, not a purchase order",
        "Hylex Energy Consulting provides end to end project execution support for complex industrial developments, through a global fabrication network, strategic procurement and engineering run out of Houston.", "About")}

<section class="s"><div class="wrap"><div class="aig">
<div><p class="aip" style="margin:0 0 14px">We work with EPC companies and asset owners on fabrication and supply for energy, mining and process projects. Hylex takes complete ownership of fabrication execution from day one, acting as an embedded extension of your organisation.</p>
<p class="aip" style="margin:0 0 14px">That removes the need for in house subject matter experts, vendor management overhead, and the coordination cost that sits between an engineering team and a workshop on the other side of the world.</p>
<p class="aip" style="margin:0 0 14px">Every enquiry is handled by a principal, from first drawing to delivery.</p>
<p class="aip" style="margin:0;font-size:16px;color:var(--mute)">{FOUNDER}, principal, Hylex Energy Consulting. <a href="{LI_PERSON}" rel="me noopener" target="_blank" style="color:var(--green-d);font-weight:600">LinkedIn profile</a> · <a href="{LI_COMPANY}" rel="noopener" target="_blank" style="color:var(--green-d);font-weight:600">Company page</a></p></div>
<ul class="cv"><li>Fabrication program management for EPCs and owners</li><li>Engineering, procurement and project controls</li><li>Hubs in China, Vietnam and Mexico</li><li>Chemical, LNG, downstream, power, mining and semiconductor</li><li>Energy Corridor, Houston TX</li></ul></div></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">How we work</div><h2>What you can hold us to</h2>
<div class="tags">
<div>One contact<span>A principal reads your enquiry and answers it. Nothing is handed to a desk that has not seen the drawings.</span></div>
<div>Straight answers<span>If a shop cannot build it well, we say so rather than route it anyway.</span></div>
<div>One working day<span>Every enquiry gets a reply inside one working day, even when the answer is that we need longer.</span></div>
</div>
{CODES}</div></section>

{end_band("Let us build the future together", "Developing a project, optimising a fabrication strategy, or exploring global sourcing. Send the scope.")}"""
    ld = [{"@context": "https://schema.org", "@type": "Person", "@id": PERSON_ID,
           "name": FOUNDER, "url": SITE + "/about", "sameAs": [LI_PERSON],
           "worksFor": {"@id": ORG_ID}},
          {"@context": "https://schema.org", "@type": "Organization", "@id": ORG_ID,
           "name": "Hylex Energy Consulting", "url": SITE + "/", "sameAs": [LI_COMPANY],
           "founder": {"@id": PERSON_ID}}]
    return page("about.html", "About | Hylex Energy Consulting",
                "Hylex Energy Consulting, Energy Corridor, Houston TX. End to end fabrication program management for EPC companies and asset owners through a global fabrication network.",
                body, "about.html", ld)


def contact():
    body = f"""{banner(['<a href="index.html">Home</a>', 'Contact'], "Let us build the future together",
        "Whether you are developing a world scale energy project, optimising fabrication strategy or exploring global sourcing, send the scope and we reply within one working day.", "Contact")}

<section class="s"><div class="wrap">{FORM}</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">Direct</div><h2>Other ways to reach us</h2>
<div class="tags">
<div>Email<span><a href="mailto:{EMAIL}" style="color:var(--green-d);font-weight:600;display:inline-block;padding:12px 0">{EMAIL}</a></span></div>
<div>United States<span><a href="tel:+12817890699" style="color:var(--green-d);font-weight:600;display:inline-block;padding:12px 0">{TEL_US}</a><br>Energy Corridor, Houston TX</span></div>
<div>China<span><a href="tel:+8618322780729" style="color:var(--green-d);font-weight:600;display:inline-block;padding:12px 0">{TEL_CN}</a></span></div>
</div></div></section>"""
    return page("contact.html", "Contact | Hylex Energy Consulting",
                "Contact Hylex Energy Consulting. Energy Corridor, Houston TX. Send drawings, specifications or a material list and we reply within one working day.",
                body, "contact.html")


FAQ = [
 ("What Hylex does", [
  ("What does Hylex do?",
   "Hylex Energy Consulting manages fabrication execution end to end for EPC companies and asset owners: engineering, global procurement, fabrication, QA and NDE oversight, documentation and logistics. Houston holds the client interface and the fabrication hubs in China, Vietnam and Mexico carry the capacity."),
  ("Who manages fabrication for an EPC that has no shop of its own?",
   "A fabrication program manager does. Hylex is engaged by EPCs and owners who have no yard and no procurement or inspection staff to run one. Hylex qualifies the workshops, places and expedites the work, runs the inspection regime and delivers the record book at handover."),
  ("What is a fabrication program manager, and how is that different from a trading company?",
   "A trading company sells a price and steps back. A fabrication program manager owns the execution. Hylex qualifies and audits the workshop, reviews and accepts the shop WPS and PQR, sets the inspection and test plan with hold points, tracks weld inches and NDE against it, and stays answerable for cost, schedule and quality."),
  ("Can one company handle engineering, procurement and fabrication for a single package?",
   "Yes. Hylex covers front end studies, 3D modelling and detailed design, global sourcing and vendor qualification, fabrication in China, Vietnam or Mexico, and project controls through to as built data. One owner from concept to commissioning, rather than three contracts that each stop at the next interface."),
  ("Who inspects an overseas fabricator on my behalf?",
   "Hylex does, through its own QA specialists and NDE coordination out of Houston, with third party inspection available at your option. The shop is qualified against your specification before award, and the inspection and test plan with its hold points is agreed before the first cut."),
 ]),
 ("Quality and verification", [
  ("Which codes and standards do you build to?",
   "Hylex works to ASME, API, PED, EN and ISO, with coating to ISO 12944 and NORSOK M-501. Pressure equipment is fabricated and tested to ASME, PED and API, and the shop is qualified against your specification before award."),
  ("How is quality controlled in a workshop you do not own?",
   "An inspection and test plan with hold points is agreed up front. Non destructive examination covers VT, MT, PT, RT, UT and PMI, factory acceptance testing is witnessed, third party inspection is available at your option, and Hylex delivers a complete digital manufacturing record book at handover."),
  ("What quality documents should an overseas fabricator provide?",
   "Material certificates traceable to the heat number, the approved WPS and PQR with welder qualification records, the signed inspection and test plan, NDE reports against it, hydrotest and FAT records, dimensional reports, coating records and as built drawings. Hylex collects these as the work proceeds rather than chasing them after shipment."),
  ("Who witnesses factory acceptance testing if I cannot travel?",
   "Hylex witnesses FAT at the workshop on your behalf, and a third party inspection agency can be appointed alongside at your option. Results are reported against the agreed inspection and test plan rather than as a line in a status email."),
  ("How do I check material traceability on imported pipe spools?",
   "Traceability runs from the mill certificate through the heat number to the spool. Hylex chases material certificates back to the heat number as part of the program, and the workshops carry digital traceability on every spool, so the record book ties each piece to its material."),
  ("How do I know what progress is real?",
   "Progress reaches Hylex by piece and by kilogram from the shop own workbooks, not as a percentage someone types into a status email. Weld inch tracking, NDE results against the ITP and material traceability are reported in one picture across every hub."),
 ]),
 ("Capacity, routing and trade", [
  ("What can the network fabricate?",
   "The Hylex network covers pipe spooling at over 250,000 dia-inches a month, structural steel and platework at over 50,000 tons a year, pressure vessels and columns to 8 m diameter and 150 mm wall thickness with single unit weights over 300 tons, and pre assembled modules of 1,000 to 3,000 tons and 32 m long. Those are nameplate capacities declared by the partner workshops and checked on audit. They are capacity available to your program, not Hylex output, and Hylex does not own the yards."),
  ("Where does the work ship from?",
   "Hylex ships from China and Vietnam by sea, including a 312 m private jetty with 10,000 DWT load out and 20 t/m² quay bearing at the Vietnam yard. Mexico serves North American projects by road and rail from Monterrey, an hour and a half from the Texas border."),
  ("Should fabrication go to China, Vietnam or Mexico?",
   "It depends on the package rather than on a standing preference. China gives volume, heavy yard capacity and short lead times. Vietnam has the jetty for modules, and Section 301 is a China measure that does not apply to Vietnam origin, though Section 232 still applies to covered articles. Mexico sits inside USMCA and is nearest for North American spools. Hylex returns the routing with the offer."),
  ("How do you deal with tariffs and trade risk?",
   "By sourcing across three regions rather than one. Section 232 still applies to covered steel articles from all three. Section 301 is a China measure and does not apply to Vietnam origin, Mexico sits inside USMCA, and China gives volume and lead time. A trade decision in one region does not reprice a whole Hylex package."),
  ("Does USMCA cover fabricated steel from Mexico?",
   "Treatment turns on rules of origin and on the tariff classification of the finished item, not on the fabrication address alone, so it is confirmed per package rather than assumed. Hylex fabricates in Monterrey for North American projects and sets out the origin and classification basis with the offer so your customs broker can confirm the duty position."),
 ]),
 ("Enquiries and quoting", [
  ("What information does a fabricator need in order to quote?",
   "Drawings, datasheets, line lists or an equipment schedule, the specification, and the delivery location and date. If part of that is missing Hylex will say what is needed rather than price around it."),
  ("How do I compare quotes from shops in different countries?",
   "Not on the ex works number alone. A comparable figure needs the scope boundary, the inspection and test plan, material origin, export packing, freight, duty and the delivery date in the same place for every option. Hylex returns sourcing options by region with the cost and the lead time against each, on one basis."),
  ("What lead time should I expect on a large fabrication package?",
   "It depends on yard loading at the time of award rather than on a published figure, which is why Hylex returns capacity, routing and lead time together with the offer instead of quoting a standard duration. Send the drawings and the required on site date and the achievable date comes back against them."),
  ("How quickly does Hylex reply?",
   "Within one working day, even when the answer is that Hylex needs longer to price it properly."),
 ]),
]


def faq_page():
    groups = ""
    for g, items in FAQ:
        rows = "".join(f'<div><h3>{e(q)}</h3><p>{e(a)}</p></div>' for q, a in items)
        groups += f'<h2 class="faqh">{e(g)}</h2><div class="faq">{rows}</div>'
    body = f"""{banner(['<a href="index.html">Home</a>', 'FAQ'], "Questions buyers ask first",
        "What a fabrication program manager does, how quality is controlled in a shop you do not own, what documents an overseas fabricator owes you, how the hubs are chosen and what Hylex needs in order to quote.", "FAQ")}

<section class="s"><div class="wrap">{groups}
{CODES}</div></section>

{end_band("Still have a question?", "Send it with the drawings and we will answer both inside one working day.")}"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}}
                          for _g, items in FAQ for q, a in items]}]
    return page("faq.html", "FAQ for EPCs and Owners | Hylex Energy Consulting",
                "Answers on fabrication program management, overseas quality control and FAT witness, the documents a fabricator owes you, China Vietnam and Mexico routing, tariffs and what Hylex needs in order to quote.",
                body, "faq.html", ld)


QUALITY_Q = [
 ("How do I verify an ASME U stamp on an overseas fabricator?",
  "Ask for the certificate itself rather than a logo on a brochure. An ASME certificate names the holder, the stamp designator, the scope it covers and an expiry date, and ASME publishes a public list of certificate holders to check the name against. Confirm the item you are buying sits inside that scope and that the certificate is current on the date of fabrication. Hylex does this during shop qualification, before any award."),
 ("How do I audit a fabrication shop I have never visited?",
  "You send someone. Hylex audits the workshop against your specification before award, covering certification scope, welding procedure and welder qualification records, calibration, NDE capability, the material control system and current yard loading. The audit result is what decides whether the scope goes there, and a third party agency can audit alongside at your option."),
 ("What goes wrong when you buy fabrication direct from an overseas shop?",
  "The problems usually sit in the paperwork rather than the welding: a certificate scope that does not cover the item, an inspection and test plan agreed too late to carry hold points, material certificates that cannot be tied back to the heat number, and a record book assembled after shipment from whatever survived. Each one is cheap to prevent before award and expensive to argue about after delivery."),
 ("Who is accountable if an inspection is missed?",
  "Hylex is. The inspection and test plan is Hylex's to run, hold points are attended by Hylex or by the third party agency appointed alongside, and the record book delivered at handover is the evidence. A shop reporting on its own work is not a control."),
]

QUALITY_STAGES = [
 ("Before award", [
  ("Shop qualification",
   "The workshop is qualified against your specification, not against a general capability statement. Hylex audits certification scope, equipment, manpower and current yard loading against the package, and the audit result decides where the scope is placed."),
  ("Welding procedures",
   "The shop WPS and PQR are reviewed and accepted by Hylex subject matter experts rather than taken on the shop's word. The qualification records stay where the code puts them, with the manufacturer, and Hylex holds the review."),
  ("The inspection and test plan",
   "An ITP with hold points and witness points is agreed before the first cut, so the points at which work stops for inspection are settled in the contract rather than negotiated once the steel is cut."),
 ]),
 ("During fabrication", [
  ("Non destructive examination",
   "VT, MT, PT, RT, UT and PMI, carried out against the agreed ITP. Results are reported against the plan rather than summarised, so an examination that did not happen is visible rather than absorbed."),
  ("Witness and third party",
   "Hylex attends hold points and witnesses factory acceptance testing on your behalf. A third party inspection agency can be appointed alongside at your option, and Houston coordinates third party audits and regulatory liaison."),
  ("Material traceability",
   "Material certificates are chased back to the heat number as the work proceeds. The workshops carry digital traceability on every spool, so each piece ties to its material rather than to a packing list."),
  ("Progress that can be checked",
   "Progress comes by piece and by kilogram from the shop’s own workbooks. Weld inch tracking, NDE results against the ITP and material status report in one picture across every hub."),
 ]),
 ("At handover", [
  ("The manufacturing record book",
   "Delivered digitally and complete: material certificates, welding procedure and welder qualification records, the signed ITP with its NDE reports, hydrotest and FAT records, dimensional and coating records, and as built drawings."),
  ("As built data",
   "As built documentation and maintenance data are handed over with the record book, so the package is owned and maintainable from day one rather than reconstructed later."),
 ]),
]


def quality():
    stages = ""
    for i, (stage, items) in enumerate(QUALITY_STAGES):
        rows = "".join(f"<div><b>{e(t)}</b><p>{e(d)}</p></div>" for t, d in items)
        top = "" if i == 0 else ' style="margin-top:38px"'
        stages += f'<div class="eb"{top}>{e(stage)}</div><div class="nlist">{rows}</div>'
    qs = "".join(f"<div><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in QUALITY_Q)
    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="capability.html">Capability</a>', 'Quality and verification'],
        "How do you verify fabrication you cannot stand next to?",
        "Shop qualification before award, an inspection and test plan with hold points, NDE and FAT witnessed on your behalf, material certificates chased back to the heat number, and a complete digital record book at handover.",
        "Quality and verification")}

<section class="s"><div class="wrap">{stages}
{CODES}</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">Questions</div>
<h2>What buyers ask before they place work overseas</h2>
<div class="faq" style="margin-top:18px">{qs}</div></div></section>

{end_band("Send the specification and the quality requirement",
          "Hylex comes back with the qualification route, the inspection and test plan and who witnesses what.")}"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in QUALITY_Q]},
          service_ld("Quality assurance and verification on overseas fabrication",
                     "Shop qualification before award, an inspection and test plan with hold points, NDE and FAT witnessed on the buyer's behalf, material traceability to the heat number and a complete digital manufacturing record book at handover.",
                     "/quality")]
    return page("quality.html", "Quality and Verification on Overseas Fabrication | Hylex",
                "How Hylex qualifies an overseas workshop before award, runs the ITP and NDE, witnesses FAT on your behalf and hands over a complete digital record book.",
                body, "quality.html", ld)

LANDED_LINES = [
 ("1. Ex works price",
  "Material, fabrication, testing and the shop's margin. This is the only line most quotes contain, and on an import it is not what the project pays."),
 ("2. Packing and preservation",
  "Export crating, end caps, desiccant, bracing, and anything the site specification adds. Out of gauge and heavy lift items change this line more than the steel price does."),
 ("3. Inland transport and port charges",
  "Haulage to the port of loading, terminal handling and loading. For modules and long items this is routing engineering, not a freight booking."),
 ("4. Ocean freight and cargo insurance",
  "Container, breakbulk or flat rack. Out of gauge pieces and project cargo move this line by multiples, which is why the fabrication drawing and the shipping method are decided together."),
 ("5. Duty and tariff",
  "The base duty rate for the tariff classification, plus any additional programme that applies to the product and its country of origin, Section 232 among them. The rate basis and the date it was taken belong on the face of the offer, because this line moves."),
 ("6. US customs brokerage and inland delivery",
  "Entry filing, brokerage, bonds and merchandise processing, then delivery from the US port to site. Permits and escorts for oversize loads sit here."),
 ("7. Inspection and documentation",
  "Third party inspection where the specification calls for it, and the manufacturing record book. Cheap on the quote, expensive when it is missing at handover."),
 ("8. Currency and validity",
  "The exchange rate basis, the date, how long the price holds and what happens if a duty rate changes inside that window. A landed price with no validity and no tariff clause is an estimate."),
]

LANDED_CONFIRM = [
 ("Tariff classification",
  "What the finished item classifies as on entry, which is not always what the shop calls it. A fabricated assembly and the steel that went into it can classify differently."),
 ("Country of origin, and melt and pour",
  "Origin follows the rules of origin for the finished article, and several steel programmes also look at where the steel was melted and poured. Moving the fabrication address does not by itself move the origin."),
 ("The basis the duty applies to",
  "Whether duty is calculated on the steel content or on the full entered value changes the number materially on a fabricated item. This is confirmed per package rather than assumed."),
 ("The rate, on a date",
  "Duty and tariff rates on steel and derivative products can change between quote and delivery. Any figure is quoted with its source and the date it was taken, and your customs broker confirms it before award."),
]

LANDED_Q = [
 ("Is it still cheaper to fabricate in Asia after the 2026 tariffs?",
  "Sometimes, and the duty rate alone will not tell you. Duty is one of eight lines in a landed cost, and packing, out of gauge freight and inland delivery often move a comparison further than the rate does. The only honest answer is a landed figure for your package, with the rate basis and the date on its face. Hylex prices it that way rather than quoting ex works and leaving the rest to you."),
 ("Does moving fabrication to Mexico remove the tariff question?",
  "No, it changes it. Origin follows the rules of origin for the finished article and several steel programmes also look at where the steel was melted and poured, so a Monterrey address does not on its own settle the duty position. Hylex sets out the origin and classification basis with the offer so your broker can confirm it."),
 ("Why do two quotes for the same spools come back so far apart?",
  "Usually because they are not the same offer. Check the incoterm, the scope boundary, the inspection level, whether export packing and preservation are in or out, the delivery date, and whether the price is ex works or landed. Hylex returns options by region on one basis so the comparison is between routes rather than between quotation styles."),
 ("How long should a landed price from Asia hold?",
  "Long enough to award, with a stated validity and a clause that says what happens if a duty rate moves inside it. A price with no validity and no tariff clause transfers that risk to you quietly. Hylex states both."),
]


def landed_cost():
    lines = "".join(f"<div><b>{e(t)}</b><p>{e(d)}</p></div>" for t, d in LANDED_LINES)
    conf = "".join(f"<div><b>{e(t)}</b><p>{e(d)}</p></div>" for t, d in LANDED_CONFIRM)
    qs = "".join(f"<div><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in LANDED_Q)
    body = f"""{banner(['<a href="index.html">Home</a>', '<a href="procurement.html">Procurement</a>', 'Landed cost'],
        "What does it cost to land fabricated equipment from Asia?",
        "A shop quotes ex works. A project pays delivered to site. These are the eight lines between the two, and the four things that have to be confirmed per shipment before any of it is a price.",
        "Landed cost")}

<section class="s"><div class="wrap"><div class="eb">The build up</div>
<h2>The eight lines a landed cost has to carry</h2>
<div class="nlist" style="margin-top:18px">{lines}</div></div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><div class="eb">To confirm</div>
<h2>What moves, and is confirmed per shipment</h2>
<p style="max-width:760px;color:var(--mute)">Hylex does not publish a duty rate on this page. Rates on steel and derivative
products can change between quote and delivery, and a number printed on a web page is the wrong place to take one from. These are
the four things that decide the figure for your package.</p>
<div class="nlist" style="margin-top:18px">{conf}</div></div></section>

<section class="s"><div class="wrap"><div class="eb">Questions</div>
<h2>What buyers ask about landed cost</h2>
<div class="faq" style="margin-top:18px">{qs}</div>
<p style="margin-top:28px"><a class="btn" href="insight-landed-price-from-asia.html">The article version of this</a>
<a class="btn" href="quality.html">How quality is verified</a></p></div></section>

{end_band("Send the scope and the delivery address",
          "Hylex comes back with a landed figure, line by line, with the duty basis and the date it was taken on the face of it.")}"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in LANDED_Q]},
          service_ld("Landed cost estimating for imported fabrication",
                     "A delivered price built line by line from ex works to site: packing and preservation, inland transport and port charges, ocean freight and insurance, US duty with its basis and date, brokerage and entry, inland delivery, inspection and documentation.",
                     "/landed-cost")]
    return page("landed-cost.html", "Landed Cost of Fabrication from Asia | Hylex Energy",
                "The eight lines between an ex works quote and a delivered price from Asia, and the four things a buyer confirms per shipment before the figure is real.",
                body, "landed-cost.html", ld)

def insights():
    posts = sorted(json.load(open("posts.json")), key=lambda p: p["date"], reverse=True)
    css = ('<style>.art p{font-size:18px;line-height:1.75;color:#2a3135;max-width:760px}'
           '.art p.byl{font-size:14px;color:var(--mute);border-bottom:1px solid var(--line);padding-bottom:16px;margin:0 0 26px}'
           '.art h2{font-size:clamp(21px,2vw,25px);letter-spacing:-.012em;line-height:1.2;margin:34px 0 12px;max-width:760px}'
           '.art ul.al{list-style:none;margin:0 0 18px;padding:0;max-width:760px}'
           '.art ul.al li{font-size:17px;line-height:1.6;color:#2a3135;padding:9px 0 9px 20px;position:relative}'
           '.art ul.al li::before{content:"";position:absolute;left:0;top:17px;width:6px;height:6px;background:var(--green)}</style>')
    cards = "".join(
        f'<a class="ic" href="insight-{p["slug"]}.html"><div class="eb">{p["date"]}</div>'
        f'<h2>{e(p["title"])}</h2><p>{e(p["summary"])}</p><span>Read</span></a>' for p in posts)
    body = (banner(['<a href="index.html">Home</a>', 'Insights'], "Notes from the desk",
                   "Sourcing fabricated equipment from Asia, landed price, reading a bid package, and what the project control systems actually do.", "Insights")
            + css + f'<section class="s"><div class="wrap">{psrc()}<div class="ig" style="margin-top:22px">{cards}</div></div></section>'
            + end_band("Have a scope to place?", "Send the drawings and specification. We reply within one working day."))
    urls = [page("insights.html", "Insights | Hylex Energy Consulting",
                 "Notes on sourcing fabricated equipment from Asia, landed pricing, bid packages and project control systems.",
                 body, "insights.html")]
    # Body items: "## " is a subheading, "- " is a list item, anything else is a paragraph.
    # Added 13 Nov so an approved draft publishes by dropping it into posts.json, with no code change.
    def render_body(items):
        out, bullets = [], []
        def flush():
            if bullets:
                out.append("<ul class=\"al\">" + "".join(f"<li>{e(b)}</li>" for b in bullets) + "</ul>")
                bullets.clear()
        for x in items:
            if x.startswith("## "):
                flush(); out.append(f"<h2>{e(x[3:])}</h2>")
            elif x.startswith("- "):
                bullets.append(x[2:])
            else:
                flush(); out.append(f"<p>{e(x)}</p>")
        flush()
        return "".join(out)

    LINK_NAMES = {"services": "What we do", "engineering": "Engineering", "procurement": "Procurement",
                  "landed-cost": "Landed cost", "digital": "Project controls", "capability": "Capability",
                  "quality": "Quality and verification", "industrial-ai": "Industrial AI",
                  "network": "The global network", "contact": "Send an enquiry"}

    for p in posts:
        art = render_body(p["body"])
        url = f'{SITE}/insight-{p["slug"]}'
        shown = datetime.date.fromisoformat(p["date"]).strftime("%-d %B %Y")
        pb = (banner(['<a href="index.html">Home</a>', '<a href="insights.html">Insights</a>', e(p["date"])],
                     p["title"], p["summary"], "Insights")
              + css + f'<section class="s"><div class="wrap art">'
              f'<p class="byl">Hylex Energy Consulting, Houston · Published <time datetime="{p["date"]}">{shown}</time></p>'
              f'{art}'
              + (('<p style="margin-top:28px">' + " ".join(
                    f'<a class="btn{" p" if k == "contact" else ""}" href="{k}.html">{e(LINK_NAMES.get(k, k))}</a>'
                    for k in p["links"]) + ' <a class="btn" href="insights.html">All insights</a></p>')
                 if p.get("links") else
                 '<p style="margin-top:28px"><a class="btn p" href="contact.html">Send us your scope</a> '
                 '<a class="btn" href="insights.html">All insights</a></p>')
              + '</div></section>')
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting",
               "headline": p["title"], "description": p["summary"],
               "mainEntityOfPage": {"@type": "WebPage", "@id": url},
               "url": url, "inLanguage": "en",
               "datePublished": p["date"], "dateModified": p["date"],
               "wordCount": sum(len(x.split()) for x in p["body"]),
               "image": OG,
               "author": {"@type": "Person", "@id": PERSON_ID, "name": FOUNDER,
                          "url": SITE + "/about", "sameAs": [LI_PERSON]},
               "publisher": {"@id": ORG_ID}}]
        urls.append(page(f'insight-{p["slug"]}.html', f'{p["title"]} | Hylex', p["summary"],
                         pb, "insights.html", ld))
    return urls



def privacy():
    body = f"""{banner(['<a href="index.html">Home</a>', 'Privacy'], "What this site collects, and why",
        "Written from what the site actually does rather than from a template. Every item below is something the code on this site really records.", "Privacy")}

<section class="s"><div class="wrap">
<p class="aip" style="max-width:68ch">Hylex Energy Consulting runs this site to explain what we do and to let you reach us. We keep a visitor log so we know which pages are read and whether anyone is trying to contact us. We do not sell anything we collect, we do not run advertising on this site, and we do not pass your details to anyone for marketing.</p>
<p class="aip" style="max-width:68ch;margin-top:14px">If you only read the site and never contact us, the only record of you is the visit log described below.</p>
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><h2>What the site records on every page view</h2>
<p style="max-width:68ch">One short record per page view, stored privately and collected by our own system every hour.</p>
<table><tbody>
<tr><td>Date and time</td><td>When the page was opened</td></tr>
<tr><td>IP address</td><td>The address your connection presents, together with the country and city your network reports</td></tr>
<tr><td>Page</td><td>The path you opened, for example /capability</td></tr>
<tr><td>Where you came from</td><td>The website name only, for example google.com. Never the full address of the page you came from, and never what you searched for</td></tr>
<tr><td>Browser</td><td>The browser identification string your browser sends to every site it visits</td></tr>
<tr><td>A session number</td><td>A random number so that several pages read in one sitting read as one visit. It is not tied to your name and it is cleared when you close the tab</td></tr>
<tr><td>A campaign tag</td><td>Only if you arrived on a link that carried one, so we can tell which approach brought you here</td></tr>
<tr><td>Actions</td><td>If you tap our email, a phone number, WhatsApp or WeChat, ask for a quotation, start or send the enquiry form, or open the chat, we record that it happened</td></tr>
</tbody></table>
<p class="src">Automated traffic is excluded. Search engine and AI crawlers are welcome on this site and our robots file invites them, but they are not people and they are not written to the visitor log.</p>
</div></section>

<section class="s"><div class="wrap"><h2>When you contact us</h2>
<p style="max-width:68ch">The enquiry form, the call request, the chat and the free downloads all reach us as a message, and a copy is kept in a private log so an enquiry cannot be lost.</p>
<table><tbody>
<tr><td>Enquiry or call request</td><td>Your name, company, email, phone, country, the scope, material or code, quantity, the dates you need, any link you give, your message, and a file if you attach one up to 4 MB</td></tr>
<tr><td>Checklist download</td><td>Your name and email, and your company and what you fabricate if you give them</td></tr>
<tr><td>Playbook download</td><td>Your first and last name, work email, company, role and company size, and your biggest bottleneck if you give it</td></tr>
<tr><td>Chat</td><td>What you type, and your name and email if you give them</td></tr>
<tr><td>Recorded with all of them</td><td>Date and time, IP address, country and city, and the page you were on</td></tr>
</tbody></table>
<p class="src">These messages are delivered to us through Telegram, so Telegram carries them. Attachments are held in our own private storage only when delivery fails, so that your drawings are not lost.</p>
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><h2>Analytics, and your choice about it</h2>
<p style="max-width:68ch">This site uses Google Analytics. It is set to analytics only: advertising storage is denied and personalised advertising is switched off. You are asked before it runs, and if you decline it does not run. Our own visitor log described above is separate from Analytics and is not affected by that choice, because we need it to answer enquiries and to know the site is working.</p>
</div></section>

<section class="s"><div class="wrap"><h2>What is stored in your browser</h2>
<table><tbody>
<tr><td>Your analytics choice</td><td>Kept so you are not asked again</td></tr>
<tr><td>A session number</td><td>Cleared when you close the tab</td></tr>
<tr><td>A campaign tag</td><td>Kept for 90 days if you arrived on a tagged link</td></tr>
<tr><td>Chat</td><td>Your conversation, so it is still there if you change page</td></tr>
</tbody></table>
<p class="src">One cookie is used, and only on our own devices, so that our visits do not count as yours. Clearing your browser data removes all of it.</p>
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><h2>Who else sees anything</h2>
<table><tbody>
<tr><td>Vercel</td><td>Hosts this site, so it handles every request and sees your IP address</td></tr>
<tr><td>Google</td><td>Analytics if you accept it, the fonts this site uses, and the button that adds Hylex to your preferred sources in Google Search. Each of those loads from Google and Google sees your IP address</td></tr>
<tr><td>Telegram</td><td>Carries enquiries, chat messages and attachments to us</td></tr>
</tbody></table>
<p class="src">Nobody else. We do not use advertising networks, trackers or data brokers on this site.</p>
</div></section>

<section class="s"><div class="wrap"><h2>Keeping it, and getting rid of it</h2>
<p style="max-width:68ch">Visit records are collected into our own internal log and removed from the website storage as they are collected. Enquiries are kept as business correspondence, in the same way an email to us would be.</p>
<p style="max-width:68ch;margin-top:14px">Write to <a href="mailto:{EMAIL}" style="color:var(--green-t);font-weight:600">{EMAIL}</a> and ask for a copy of what we hold about you, or ask us to delete it, and we will. Ask us a question about any of this at the same address.</p>
<p class="src">Hylex Energy Consulting, Energy Corridor, Houston, Texas. Last updated 12 November 2026.</p>
</div></section>"""
    return page("privacy.html", "Privacy | Hylex Energy Consulting",
                "What hylexenergy.com records on a visit, what happens to an enquiry, the analytics choice you are given, and how to ask for a copy or a deletion.",
                body, "")


def terms():
    body = f"""{banner(['<a href="index.html">Home</a>', 'Terms'], "Terms of use for this website",
        "What the information on this site is, and what it is not. Short, because the site is a description of our work rather than a product you buy here.", "Terms")}

<section class="s"><div class="wrap">
<p class="aip" style="max-width:68ch">This site is published by Hylex Energy Consulting, Energy Corridor, Houston, Texas. Reading it is subject to what follows.</p>
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><h2>What the figures on this site are</h2>
<p style="max-width:68ch">Capability figures, capacities, lead times and any prices shown here describe what our network has done and what it can normally do. They are there to help you judge whether to talk to us. They are not a quotation and they are not an offer, and they will not match every job, because scope, material, code and schedule change what is possible.</p>
<p style="max-width:68ch;margin-top:14px">Only a written quotation issued by Hylex for your scope binds us, and only on the terms written on it.</p>
</div></section>

<section class="s"><div class="wrap"><h2>Content</h2>
<p style="max-width:68ch">The text, images and documents on this site belong to Hylex Energy Consulting or are used with permission. Read them, quote a line with a credit, send the link to a colleague. Do not republish a page, a document or a photograph as your own.</p>
</div></section>

<section class="s" style="background:var(--soft)"><div class="wrap"><h2>Availability and links</h2>
<p style="max-width:68ch">We keep the site accurate and available, but we do not promise it is free of error or never offline. Where it links to another organisation, that is a pointer, not an endorsement, and what happens on their site is theirs.</p>
</div></section>

<section class="s"><div class="wrap"><h2>Law</h2>
<p style="max-width:68ch">These terms are governed by the laws of the State of Texas.</p>
<p style="max-width:68ch;margin-top:14px">Questions about anything here go to <a href="mailto:{EMAIL}" style="color:var(--green-t);font-weight:600">{EMAIL}</a>. How we handle information is set out on the <a href="privacy.html" style="color:var(--green-t);font-weight:600">privacy page</a>.</p>
<p class="src">Last updated 12 November 2026.</p>
</div></section>"""
    return page("terms.html", "Terms of use | Hylex Energy Consulting",
                "Terms of use for hylexenergy.com: what the capability figures and prices on the site are, what binds us, content ownership, availability and governing law.",
                body, "")


def notfound():
    body = (banner(['<a href="index.html">Home</a>', 'Not found'], "That page is not here",
                   "The link may be from an older version of this site. The sections below cover everything on it.", "404")
            + """<section class="s"><div class="wrap"><div class="doors">
<div class="door"><h3>Fabrication managed end to end</h3><p>Engineering, procurement, fabrication delivery and project controls for EPCs and owners.</p><div class="lk"><a href="services.html">What we do</a><a href="capability.html">Capability</a></div></div>
<div class="door"><h3>China, Vietnam and Mexico</h3><p>Three fabrication hubs and a Houston headquarters holding the client interface.</p><div class="lk"><a href="network.html">The network</a><a href="contact.html">Contact</a></div></div>
</div></div></section>""")
    return page("404.html", "Page not found | Hylex Energy Consulting",
                "That page is not on this site. Global fabrication, procurement and project delivery from Hylex Energy Consulting.", body, "")


# ---------------------------------------------------------------- run
def lastmod(url):
    """When this page last actually changed. Every URL used to carry the build date, which tells a
    crawler nothing: 18 pages all claiming to have changed today means none of them is believed.
    Uses the file's last commit, or today when the working tree differs from it (4 Nov)."""
    name = url[len(SITE) + 1:] or "index"
    fn = name + ".html"
    try:
        if subprocess.run(["git", "diff", "--quiet", "HEAD", "--", fn], cwd=os.path.dirname(os.path.abspath(__file__))).returncode:
            return TODAY
        d = subprocess.run(["git", "log", "-1", "--format=%cs", "--", fn], cwd=os.path.dirname(os.path.abspath(__file__)),
                           capture_output=True, text=True).stdout.strip()
        return d or TODAY
    except Exception:
        return TODAY


def main():
    make_webp()
    urls = [home(), services(), engineering(), procurement(), capability(), network(),
            hub("china"), hub("vietnam"), hub("mexico"), digital(), industrial_ai(), checklist(), playbook(),
            quality(), landed_cost(), about(), faq_page(), contact()]
    urls += [privacy(), terms()]
    urls += insights()
    notfound()

    open("sitemap.xml", "w").write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(f"<url><loc>{u}</loc><lastmod>{lastmod(u)}</lastmod></url>" for u in urls) + "</urlset>\n")
    open("sitemap.txt", "w").write("\n".join(urls) + "\n")

    open("llms.txt", "w").write(LLMS_HEAD + "\n## Pages\n" + "".join(
        f"- [{t}]({u}): {d}\n" for t, d, u in PAGE_INDEX)
        + f"\n## Full text\n- [Every page above as one plain text file]({SITE}/llms-full.txt)\n"
        + "\n## Contact\n"
        f"- Email {EMAIL}\n- United States {TEL_US}, Energy Corridor, Houston TX\n- China {TEL_CN}\n")

    full = [LLMS_HEAD.rstrip() + "\n",
            f"Full plain text of the main pages of {SITE}, generated {TODAY}. "
            "Every figure here is also on the page it came from.\n"]
    for _i, t, u, txt in sorted(PAGE_TEXT):
        full.append("\n\n" + "=" * 78 + f"\n# {t}\nURL: {u}\n" + "=" * 78 + "\n\n" + txt + "\n")
    full.append(f"\n\n## Contact\n- Email {EMAIL}\n- United States {TEL_US}, Energy Corridor, Houston TX\n"
                f"- China {TEL_CN}\n")
    open("llms-full.txt", "w").write("".join(full))

    csp = ("default-src 'self'; img-src 'self' data: https://www.gstatic.com" + (" https://*.google-analytics.com https://*.googletagmanager.com" if GA_ID else "") + "; "
           "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
           "font-src 'self' https://fonts.gstatic.com; "
           "script-src 'self' 'unsafe-inline' https://news.google.com https://www.gstatic.com" + (" https://www.googletagmanager.com" if GA_ID else "") + "; "
           "frame-src https://news.google.com; "
           "connect-src 'self' https://news.google.com https://play.google.com https://*.vercel-insights.com" + (" https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com" if GA_ID else "") + "; "
           "frame-ancestors 'self'; base-uri 'self'; form-action 'self'")
    cfg = {
        "cleanUrls": True,
        # 4 Nov: /capability and /capability/ both returned 200, so every page existed twice.
        "trailingSlash": False,
        "headers": [
            {"source": "/(.*)", "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"},
                {"key": "Strict-Transport-Security", "value": "max-age=31536000"},
                {"key": "Content-Security-Policy", "value": csp},
            ]},
            {"source": "/(img-.*|hylex-logo\\..*|og-card.png|favicon.ico)", "headers": [
                {"key": "Cache-Control", "value": "public, max-age=2592000"}]},
            {"source": "/sitemap.xml", "headers": [
                {"key": "Content-Type", "value": "text/xml; charset=utf-8"},
                {"key": "Content-Disposition", "value": "inline"}]},
            {"source": "/llms.txt", "headers": [
                {"key": "Content-Type", "value": "text/plain; charset=utf-8"}]},
            {"source": "/llms-full.txt", "headers": [
                {"key": "Content-Type", "value": "text/plain; charset=utf-8"}]},
        ],
        # The catch-all redirect that used to live here sent every unknown URL to a 307 at "/", so the
        # site had no 404 at all and a crawler saw an unlimited number of valid pages. Four of the seven
        # 29 Oct checks flagged it independently. Vercel serves 404.html with a real 404 without it.
    }
    open("vercel.json", "w").write(json.dumps(cfg, indent=2) + "\n")

    # What changed, for IndexNow. deploy.sh compares this against .build-manifest.json from the last
    # deploy, submits only the URLs whose bytes moved, then promotes it (13 Nov).
    import hashlib
    man = {}
    for u in urls:
        fn = (u[len(SITE) + 1:] or "index") + ".html"
        if os.path.exists(fn):
            man[u] = hashlib.sha256(open(fn, "rb").read()).hexdigest()
    open(".build-manifest.json.new", "w").write(json.dumps(man, indent=0, sort_keys=True) + "\n")
    print("pages", len(urls) + 1)
    for u in urls:
        print("  ", u)


if __name__ == "__main__":
    main()
