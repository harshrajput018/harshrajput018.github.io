"""Generate personalised preview homepages for cold-outreach leads.

Usage: python3 tools/make_previews.py   -> writes preview/<slug>/index.html
Only facts from the business's public Google listing go in LEADS.
"""
import html, json, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
WA_ME = "917827960243"

LEADS = [
    dict(slug="bberetta-fitness", kind="gym", name="Bberetta Fitness", area="Sector 17, Dwarka",
         address="Pocket A2, Pocket B, Sector 17 Dwarka, Delhi 110078", phone="098111 07951",
         rating="4.9", reviews="1,020", accent="#ff3d2e",
         headline="Dwarka's <span>4.9★</span> gym.", maps="Bberetta Fitness Sector 17 Dwarka"),
    dict(slug="fitness-engineer-gym", kind="gym", name="Fitness Engineer Gym", area="Kakrola, Dwarka",
         address="124A Shiv Park, Old Palam Road, Kakrola, Dwarka, New Delhi 110078", phone="099900 36755",
         rating="5.0", reviews="292", accent="#2ee6a6",
         headline="Engineered for <span>results.</span>", maps="Fitness Engineer Gym Dwarka"),
    dict(slug="simply-teeth", kind="clinic", name="Simply Teeth", sub="Orthodontic & Implant Centre", area="Janakpuri",
         address="WZ-176, Som Bazar Road, Shiv Nagar, Janakpuri, New Delhi 110058", phone="099359 00914",
         rating="5.0", reviews="220", accent="#1f7ae0",
         headline="Straighter, healthier smiles in <span>Janakpuri</span>.", maps="SIMPLY TEETH Orthodontic and Implant Centre Janakpuri"),
    dict(slug="dashmesh-dental", kind="clinic", name="Dashmesh Dental Clinic", sub="", area="Shiv Nagar, Janakpuri",
         address="WZ-206, Street No. 12, Mother Dairy Road, Shiv Nagar, New Delhi 110058", phone="099718 77938",
         rating="5.0", reviews="221", accent="#0e8f8a",
         headline="Dental care your family <span>trusts</span>.", maps="DASHMESH DENTAL CLINIC Shiv Nagar"),
    dict(slug="anand-dental-care", kind="clinic", name="Anand Dental Care", sub="", area="Janakpuri",
         address="Ground Floor, 40 A, C5B Block, Janakpuri, New Delhi 110058", phone="085279 35777",
         rating="4.9", reviews="177", accent="#7b4bd6",
         headline="Kind, careful dentistry in <span>C5B Janakpuri</span>.", maps="Anand Dental Care C5B Janakpuri"),
    # batch 2 (2026-12-08): Dwarka physiotherapy
    dict(slug="neurology-physio-dwarka", kind="physio", name="Neurology and Physiotherapy Clinic", sub="Sector 14, Dwarka", area="Dwarka",
         address="Flat No. 676, Om Apartment, Sector 14, Pocket 2, near Gate No. 1, Dwarka, New Delhi", phone="099536 06662",
         rating="5.0", reviews="951", accent="#2a6fdb",
         headline="Move without <span>pain</span> again.", maps="Neurology and Physiotherapy clinic Om Apartment Sector 14 Dwarka"),
    dict(slug="dr-mohit-physio", kind="physio", name="Dr Mohit Physiotherapy & Rehabilitation", sub="Sector 6, Dwarka", area="Sector 6, Dwarka",
         address="79-A, Pocket 2, Sector 6 Dwarka, New Delhi 110075", phone="081307 85924",
         rating="5.0", reviews="201", accent="#0f9d76",
         headline="Recover faster, <span>stay active</span>.", maps="Dr Mohit Physiotherapy Rehabilitation Sector 6 Dwarka"),
    dict(slug="ortho-neuro-physio", kind="physio", name="Ortho and Neuro Physiotherapy Clinic", sub="Dwarka Mor", area="Dwarka Mor",
         address="RZ-137, Patel Garden, Block B, Sector 15 Dwarka, New Delhi 110059", phone="092532 61091",
         rating="4.9", reviews="91", accent="#e0582a",
         headline="Knee pain, back pain, <span>sports injuries</span>.", maps="Ortho and Neuro Physiotherapy Clinic Patel Garden Dwarka Mor"),
    dict(slug="dwarka-physio-center", kind="physio", name="Dwarka Physiotherapy Center", sub="Dasarthpuri", area="Dasarthpuri",
         address="B-42, Lane No. 7, Palam Dabri Road, Dasarthpuri, New Delhi", phone="098391 04671",
         rating="5.0", reviews="125", accent="#7b4bd6",
         headline="Expert physiotherapy near <span>Palam</span>.", maps="Dwarka Physiotherapy Center Dasarthpuri"),
    dict(slug="dr-rajawat-physio", kind="physio", name="Dr Rajawat Physiotherapy & Rehabilitation Center", sub="Dwarka Mor", area="Dwarka Mor",
         address="D-15, Sector 15, opposite Ravi Nursing Home, Dwarka Mor, New Delhi", phone="072176 47545",
         rating="5.0", reviews="91", accent="#c2410c",
         headline="Get back to the life you <span>love</span>.", maps="Dr rajawat physiotherapy and rehabilitation center Dwarka Mor"),
    # batch 3 (2026-12-08): Gurugram interior designers
    dict(slug="house-of-chimera", kind="interior", name="House of Chimera", sub="Interior Designer Company", area="Sector 103, Gurugram",
         address="Farm No 1, 80/4/2, Northern Peripheral Road, Sector 103, Gurugram, Haryana 122006", phone="094164 41644",
         rating="4.8", reviews="45", accent="#b08d57",
         headline="Interiors that feel like <em>home</em>.", maps="House Of Chimera Pvt Ltd Sector 103 Gurugram"),
    dict(slug="designs-by-sanvi", kind="interior", name="Designs By Sanvi", sub="Interior Designer, Gurgaon", area="Sector 49, Gurugram",
         address="3rd Floor, Tower A, Spaze iTech Park, Sohna Road, Sector 49, Gurugram, Haryana 122018", phone="095822 28698",
         rating="4.9", reviews="189", accent="#9a6b4f",
         headline="Spaces designed around <em>you</em>.", maps="Designs By Sanvi Spaze iTech Park Gurugram"),
    dict(slug="maa-interior", kind="interior", name="Maa Interior", sub="Interior Designer, Sohna Road", area="Sector 38, Gurugram",
         address="JMD Garden, Badshahpur Sohna Road, Islampur Village, Sector 38, Gurugram, Haryana 122018", phone="096938 15300",
         rating="4.9", reviews="248", accent="#6f7d5c",
         headline="Beautiful homes, <em>built right</em>.", maps="Maa interior JMD Garden Sohna Road Gurugram"),
    dict(slug="paimaish-interior", kind="interior", name="Paimaish Interior Designer", sub="Gurgaon", area="Sector 44, Gurugram",
         address="Kanhai Road, near HDFC Bank ATM, Sector 44, Gurugram, Haryana 122003", phone="081782 17702",
         rating="5.0", reviews="116", accent="#8a5a44",
         headline="Thoughtful interiors for <em>modern living</em>.", maps="Paimaish Interior Designer Gurgaon Sector 44"),
]

PHYSIO_SERVICES = [("🦴", "Back & neck pain", "Relief for slip disc, sciatica, cervical and lower-back pain."),
    ("🦵", "Knee & joint pain", "Arthritis, post-surgery rehab and joint mobility."),
    ("⚽", "Sports injuries", "Sprains, ligament injuries and return-to-sport plans."),
    ("🧠", "Neuro rehabilitation", "Recovery support after stroke, Bell's palsy and nerve conditions."),
    ("🏋️", "Exercise therapy", "A personalised exercise plan you can follow at home."),
    ("🏠", "Home visits", "Ask on WhatsApp whether home sessions are available in your area.")]

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Anton&display=swap" rel="stylesheet">'

WA_ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="#fff" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.4.6-.4.4c-.1.1-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.3Z"/></svg>'


def banner(L):
    msg = urllib.parse.quote(f"Hi Harsh, I saw the website preview you made for {L['name']}.")
    return (f'<div class="pv">Free preview designed by <b>Harsh Rajput</b> for {html.escape(L["name"])}. '
            f'This is not the official website. Like it? <a href="https://wa.me/{WA_ME}?text={msg}">WhatsApp Harsh</a> '
            f'· <a href="../../">See his work</a></div>')


def common_css(acc):
    return f""":root{{--acc:{acc}}}*{{box-sizing:border-box;margin:0;padding:0}}html{{scroll-behavior:smooth}}
body{{font-family:"Plus Jakarta Sans",system-ui,sans-serif;line-height:1.6}}a{{color:inherit}}
.pv{{background:#111;color:#eee;font-size:13px;text-align:center;padding:9px 14px}}.pv a{{color:#ffcf5c;font-weight:700}}
.wa{{position:fixed;right:18px;bottom:18px;width:58px;height:58px;border-radius:50%;background:#1fae54;display:grid;place-items:center;box-shadow:0 12px 26px rgba(0,0,0,.3);z-index:9}}
.wa svg{{width:30px;height:30px}}
iframe{{width:100%;height:300px;border:0;border-radius:18px}}
"""


def clinic(L):
    tel = L["phone"].replace(" ", "")
    wa = "91" + tel.lstrip("0")
    book = urllib.parse.quote(f"Hi {L['name']}, I'd like to book an appointment.")
    sub = f'<small>{html.escape(L["sub"])}</small>' if L.get("sub") else ""
    services = PHYSIO_SERVICES if L["kind"] == "physio" else [("🦷", "Check-ups & cleaning", "Routine exams, scaling and polishing for the whole family."),
                ("💉", "Root canal treatment", "Treatment for painful or infected teeth, done gently."),
                ("😁", "Braces & aligners", "Orthodontic options to straighten teeth at any age."),
                ("🔩", "Dental implants", "Fixed replacements for missing teeth."),
                ("✨", "Fillings & cosmetic care", "Tooth-coloured fillings, whitening and smile makeovers."),
                ("🧒", "Kids' dentistry", "Patient, friendly care for children.")]
    svc = "".join(f'<div class="s"><span>{i}</span><h3>{t}</h3><p>{d}</p></div>' for i, t, d in services)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{html.escape(L['name'])} · {html.escape(L['area'])} (website preview)</title>{FONTS}
<style>{common_css(L['accent'])}
body{{color:#10233a;background:#fff}}
header{{position:sticky;top:0;background:#fff;border-bottom:1px solid #e6edf3;z-index:5}}
nav{{max-width:1120px;margin:auto;padding:14px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px}}
.logo{{font-weight:800;font-size:19px;line-height:1.15}}.logo small{{display:block;font-size:12px;font-weight:600;color:#5a6b7d}}
.btn{{display:inline-flex;align-items:center;gap:8px;background:var(--acc);color:#fff;text-decoration:none;font-weight:700;border-radius:12px;padding:13px 20px;font-size:15px}}
.btn.g{{background:#1fae54}}.btn.o{{background:#fff;color:var(--acc);box-shadow:inset 0 0 0 1.5px var(--acc)}}
.hero{{max-width:1120px;margin:auto;padding:56px 20px;display:grid;grid-template-columns:1.1fr 1fr;gap:44px;align-items:center}}
.rt{{display:inline-flex;gap:8px;align-items:center;background:#fff7e0;color:#7a5600;font-weight:700;font-size:14px;padding:7px 14px;border-radius:999px}}
h1{{font-size:clamp(34px,5vw,56px);line-height:1.08;letter-spacing:-.03em;margin:18px 0}}h1 span{{color:var(--acc)}}
.lead{{color:#5a6b7d;font-size:18px;margin-bottom:26px;max-width:46ch}}.row{{display:flex;gap:12px;flex-wrap:wrap}}
.hero img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:26px}}
section{{max-width:1120px;margin:auto;padding:64px 20px}}h2{{font-size:clamp(28px,3.6vw,38px);letter-spacing:-.02em;margin-bottom:24px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.s{{border:1px solid #e6edf3;border-radius:18px;padding:24px}}
.s span{{font-size:26px}}.s h3{{margin:10px 0 4px;font-size:18px}}.s p{{color:#5a6b7d;font-size:15px}}
.why{{background:#f4f8fb}}.why .grid div{{background:#fff;border-radius:18px;padding:24px}}.why b{{display:block;font-size:24px;color:var(--acc)}}
.visit{{display:grid;grid-template-columns:1fr 1.2fr;gap:28px;align-items:start}}.visit p{{margin-bottom:14px;color:#5a6b7d}}.visit b{{color:#10233a}}
footer{{text-align:center;padding:28px 20px;color:#5a6b7d;font-size:14px;border-top:1px solid #e6edf3}}
@media(max-width:820px){{.hero,.visit{{grid-template-columns:1fr}}.grid{{grid-template-columns:1fr}}nav .btn{{padding:10px 14px;font-size:14px;flex:none}}.call span{{display:none}}.hero img{{aspect-ratio:4/3}}.logo{{font-size:17px}}}}
</style></head><body>
{banner(L)}
<header><nav><div class="logo">{html.escape(L['name'])}{sub}</div><a class="btn call" href="tel:{tel}">Call<span> {html.escape(L['phone'])}</span></a></nav></header>
<main>
<div class="hero"><div>
<span class="rt">★ {L['rating']} on Google · {L['reviews']} patient reviews</span>
<h1>{L['headline']}</h1>
<p class="lead">Rated {L['rating']}★ by {L['reviews']} patients on Google. Book your visit in one tap on WhatsApp, no waiting on hold.</p>
<div class="row"><a class="btn g" href="https://wa.me/{wa}?text={book}">{WA_ICON} Book on WhatsApp</a><a class="btn o" href="#treatments">Treatments</a></div>
</div><img src="../../img/{"physio-hero" if L["kind"]=="physio" else "dent1"}.jpg" alt="{"Physiotherapist treating a patient" if L["kind"]=="physio" else "Dental treatment room"}" width="600" height="600"></div>
<section id="treatments"><h2>{'What we treat' if L['kind']=='physio' else 'Treatments'}</h2><div class="grid">{svc}</div></section>
<div class="why"><section><h2>Why patients choose us</h2><div class="grid">
<div><b>★ {L['rating']}</b>Average Google rating across {L['reviews']} reviews</div>
<div><b>Local</b>Right here in {html.escape(L['area'])}, easy to reach</div>
<div><b>1 tap</b>Appointments over WhatsApp or a phone call</div>
</div></section></div>
<section class="visit" id="visit"><div><h2>Visit us</h2>
<p><b>Address</b><br>{html.escape(L['address'])}</p><p><b>Phone</b><br><a href="tel:{tel}">{html.escape(L['phone'])}</a></p>
<a class="btn g" href="https://wa.me/{wa}?text={book}">{WA_ICON} Book on WhatsApp</a></div>
<iframe title="Map" loading="lazy" src="https://www.google.com/maps?q={urllib.parse.quote(L['maps'])}&output=embed"></iframe></section>
</main><footer>Preview homepage designed by Harsh Rajput. Name, address, phone and rating are from the public Google listing; services and photos are placeholders to be replaced with yours.</footer>
<a class="wa" href="https://wa.me/{wa}?text={book}" aria-label="Book on WhatsApp">{WA_ICON}</a>
</body></html>"""


def gym(L):
    tel = L["phone"].replace(" ", "")
    wa = "91" + tel.lstrip("0")
    trial = urllib.parse.quote(f"Hi {L['name']}, I'd like to book a free trial session.")
    feats = [("01", "Full strength floor", "Free weights, racks and machines for every level."),
             ("02", "Trainers on the floor", "Personal training and form guidance when you need it."),
             ("03", "Cardio & conditioning", "Treadmills, bikes and space for functional training.")]
    f = "".join(f'<article><b>{n}</b><h3>{t}</h3><p>{d}</p></article>' for n, t, d in feats)
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{html.escape(L['name'])} · {html.escape(L['area'])} (website preview)</title>{FONTS}
<style>{common_css(L['accent'])}
body{{background:#0c0c0d;color:#f2f2ef}}
nav{{max-width:1160px;margin:auto;padding:18px 20px;display:flex;justify-content:space-between;align-items:center}}
.logo{{font-family:Anton,sans-serif;font-size:26px;letter-spacing:.03em;text-transform:uppercase}}
.btn{{display:inline-flex;align-items:center;gap:8px;background:var(--acc);color:#0c0c0d;text-decoration:none;font-weight:800;padding:14px 24px;text-transform:uppercase;font-size:14px;letter-spacing:.05em}}
.btn.g{{background:#1fae54;color:#fff}}.btn.o{{background:transparent;color:#fff;box-shadow:inset 0 0 0 2px #fff}}
.hero{{min-height:86vh;display:flex;align-items:flex-end;background:linear-gradient(180deg,rgba(12,12,13,.3),#0c0c0d),url(../../img/gym1.jpg) center/cover}}
.hero div{{max-width:1160px;margin:auto;width:100%;padding:0 20px 70px}}
.rt{{display:inline-block;background:rgba(255,255,255,.1);backdrop-filter:blur(6px);padding:8px 14px;font-weight:700;font-size:14px;margin-bottom:18px}}
h1{{font-family:Anton,sans-serif;font-size:clamp(52px,10vw,130px);line-height:.95;text-transform:uppercase}}h1 span{{color:var(--acc)}}
.lead{{max-width:50ch;color:#cfcfca;font-size:18px;margin:18px 0 26px}}.row{{display:flex;gap:12px;flex-wrap:wrap}}
section{{max-width:1160px;margin:auto;padding:80px 20px}}h2{{font-family:Anton,sans-serif;font-size:clamp(36px,6vw,60px);text-transform:uppercase;margin-bottom:30px}}
.feat{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.feat article{{background:#161618;border:1px solid #26262a;padding:26px}}
.feat b{{font-family:Anton,sans-serif;font-size:40px;color:var(--acc)}}.feat h3{{margin:8px 0 4px}}.feat p{{color:#9a9a96;font-size:15px}}
.cta{{background:linear-gradient(90deg,#0c0c0d,rgba(12,12,13,.55)),url(../../img/gym3.jpg) center/cover;padding:70px 36px}}
.cta p{{color:#cfcfca;margin-bottom:22px;max-width:50ch}}
.visit{{display:grid;grid-template-columns:1fr 1.2fr;gap:28px}}.visit p{{color:#b5b5b0;margin-bottom:14px}}.visit b{{color:#fff}}
footer{{text-align:center;padding:28px 20px;color:#8a8a86;font-size:14px;border-top:1px solid #26262a}}
@media(max-width:820px){{.feat,.visit{{grid-template-columns:1fr}}.cta{{padding:44px 22px}}nav .btn{{padding:10px 14px}}}}
</style></head><body>
{banner(L)}
<nav><div class="logo">{html.escape(L['name'])}</div><a class="btn" href="tel:{tel}">Call now</a></nav>
<main>
<div class="hero"><div><span class="rt">★ {L['rating']} on Google · {L['reviews']} member reviews</span>
<h1>{L['headline']}</h1>
<p class="lead">Train in {html.escape(L['area'])} with a community that shows up. Book a free trial on WhatsApp in one tap.</p>
<div class="row"><a class="btn" href="https://wa.me/{wa}?text={trial}">Book a free trial</a><a class="btn o" href="#visit">Find us</a></div></div></div>
<section><h2>Why train here</h2><div class="feat">{f}</div></section>
<section><div class="cta"><h2>Your first session is on us</h2><p>Message us on WhatsApp, pick a time, walk in. No pressure, no joining fee to try.</p>
<a class="btn g" href="https://wa.me/{wa}?text={trial}">{WA_ICON} Claim on WhatsApp</a></div></section>
<section class="visit" id="visit"><div><h2>Find us</h2><p><b>Address</b><br>{html.escape(L['address'])}</p><p><b>Phone</b><br><a href="tel:{tel}">{html.escape(L['phone'])}</a></p></div>
<iframe title="Map" loading="lazy" src="https://www.google.com/maps?q={urllib.parse.quote(L['maps'])}&output=embed"></iframe></section>
</main><footer>Preview homepage designed by Harsh Rajput. Name, address, phone and rating are from the public Google listing; services and photos are placeholders to be replaced with yours.</footer>
<a class="wa" href="https://wa.me/{wa}?text={trial}" aria-label="Book on WhatsApp">{WA_ICON}</a>
</body></html>"""


def interior(L):
    tel = L["phone"].replace(" ", "")
    wa = "91" + tel.lstrip("0")
    ask = urllib.parse.quote(f"Hi {L['name']}, I'd like a free consultation for my home interiors.")
    svc = [("Full home interiors", "Concept to handover for apartments, villas and builder floors."),
           ("Modular kitchens & wardrobes", "Made-to-measure storage that fits the way you live."),
           ("Living & bedroom design", "Layouts, lighting, furniture and finishes that work together."),
           ("Office & commercial", "Workspaces and showrooms that reflect your brand.")]
    sv = "".join(f'<div class="s"><span>0{i+1}</span><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(svc))
    steps = "".join(f"<li><b>{t}</b><span>{d}</span></li>" for t, d in [
        ("Free consultation", "Share your floor plan and ideas on WhatsApp or a site visit."),
        ("Design & 3D views", "See your space before a single wall is touched."),
        ("Execution", "Our team handles materials, carpentry and finishing."),
        ("Handover", "A finished home, on schedule.")])
    sub = f'<small>{html.escape(L["sub"])}</small>' if L.get("sub") else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{html.escape(L['name'])} · {html.escape(L['area'])} (website preview)</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>{common_css(L['accent'])}
body{{background:#f6f2ec;color:#2b2520}}
header{{position:sticky;top:0;z-index:5;background:rgba(246,242,236,.92);backdrop-filter:blur(8px);border-bottom:1px solid #e4dcd0}}
nav{{max-width:1180px;margin:auto;padding:14px 20px;display:flex;justify-content:space-between;align-items:center;gap:12px}}
.logo{{font-family:"Cormorant Garamond",serif;font-size:26px;font-weight:600;line-height:1}}.logo small{{display:block;font-family:"Plus Jakarta Sans";font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#7a6e62;margin-top:4px}}
.btn{{display:inline-flex;align-items:center;gap:8px;background:#2b2520;color:#fff;text-decoration:none;font-weight:600;padding:13px 22px;font-size:14px;letter-spacing:.04em;flex:none}}
.btn.g{{background:#1fae54}}.btn.o{{background:transparent;color:#2b2520;box-shadow:inset 0 0 0 1.5px #2b2520}}
.hero{{max-width:1180px;margin:auto;padding:56px 20px;display:grid;grid-template-columns:1fr 1.15fr;gap:48px;align-items:center}}
.rt{{font-size:14px;font-weight:600;color:var(--acc);letter-spacing:.03em}}
h1{{font-family:"Cormorant Garamond",serif;font-weight:500;font-size:clamp(44px,6.5vw,80px);line-height:1;margin:16px 0 20px}}h1 em{{color:var(--acc)}}
.lead{{color:#6b6157;font-size:18px;max-width:44ch;margin-bottom:28px}}.row{{display:flex;gap:12px;flex-wrap:wrap}}
.hero img{{width:100%;aspect-ratio:5/4;object-fit:cover}}
section{{max-width:1180px;margin:auto;padding:72px 20px}}h2{{font-family:"Cormorant Garamond",serif;font-weight:500;font-size:clamp(34px,4.6vw,52px);margin-bottom:30px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:#e4dcd0;border:1px solid #e4dcd0}}.s{{background:#fbf8f3;padding:28px}}
.s span{{font-family:"Cormorant Garamond",serif;font-size:30px;color:var(--acc)}}.s h3{{font-size:17px;margin:8px 0 6px}}.s p{{color:#6b6157;font-size:15px}}
.gal{{display:grid;grid-template-columns:1.4fr 1fr;gap:14px}}.gal img{{width:100%;height:100%;object-fit:cover;aspect-ratio:4/3}}
.note{{font-size:13px;color:#8a7e72;margin-top:10px}}
ol{{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:18px;counter-reset:s}}ol li{{counter-increment:s;border-top:1.5px solid #2b2520;padding-top:16px}}
ol li::before{{content:"0" counter(s);font-family:"Cormorant Garamond",serif;font-size:28px;color:var(--acc);display:block}}ol b{{display:block}}ol span{{color:#6b6157;font-size:15px}}
.visit{{display:grid;grid-template-columns:1fr 1.2fr;gap:28px}}.visit p{{color:#6b6157;margin-bottom:14px}}.visit b{{color:#2b2520}}
footer{{text-align:center;padding:28px 20px;color:#8a7e72;font-size:14px;border-top:1px solid #e4dcd0}}
@media(max-width:860px){{.hero,.gal,.visit{{grid-template-columns:1fr}}.grid,ol{{grid-template-columns:1fr 1fr}}.call span{{display:none}}.logo{{font-size:21px}}.hero img{{aspect-ratio:4/3}}}}
@media(max-width:520px){{.grid,ol{{grid-template-columns:1fr}}}}
</style></head><body>
{banner(L)}
<header><nav><div class="logo">{html.escape(L['name'])}{sub}</div><a class="btn call" href="tel:{tel}">Call<span> {html.escape(L['phone'])}</span></a></nav></header>
<main>
<div class="hero"><div><span class="rt">★ {L['rating']} on Google · {L['reviews']} client reviews</span>
<h1>{L['headline']}</h1>
<p class="lead">Interior design and execution in {html.escape(L['area'])}. Rated {L['rating']}★ by {L['reviews']} clients on Google. Start with a free consultation on WhatsApp.</p>
<div class="row"><a class="btn g" href="https://wa.me/{wa}?text={ask}">{WA_ICON} Free consultation</a><a class="btn o" href="#work">See projects</a></div></div>
<img src="../../img/int1.jpg" alt="Warm, modern living room interior" width="700" height="560"></div>
<section><h2>What we design</h2><div class="grid">{sv}</div></section>
<section id="work"><h2>Recent spaces</h2><div class="gal"><img src="../../img/int2.jpg" alt="Living room with gallery wall" loading="lazy"><img src="../../img/int3.jpg" alt="Neutral living room with sectional sofa" loading="lazy"></div>
<p class="note">Placeholder photos: your real project photos go here.</p></section>
<section><h2>How it works</h2><ol>{steps}</ol></section>
<section class="visit"><div><h2>Visit our studio</h2><p><b>Address</b><br>{html.escape(L['address'])}</p><p><b>Phone</b><br><a href="tel:{tel}">{html.escape(L['phone'])}</a></p>
<a class="btn g" href="https://wa.me/{wa}?text={ask}">{WA_ICON} Chat on WhatsApp</a></div>
<iframe title="Map" loading="lazy" src="https://www.google.com/maps?q={urllib.parse.quote(L['maps'])}&output=embed"></iframe></section>
</main><footer>Preview homepage designed by Harsh Rajput. Name, address, phone and rating are from the public Google listing; services and photos are placeholders to be replaced with yours.</footer>
<a class="wa" href="https://wa.me/{wa}?text={ask}" aria-label="Chat on WhatsApp">{WA_ICON}</a>
</body></html>"""


for L in LEADS:
    out = ROOT / "preview" / L["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text({"gym": gym, "interior": interior}.get(L["kind"], clinic)(L))
    print("wrote", out.relative_to(ROOT))
