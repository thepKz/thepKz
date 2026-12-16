#!/usr/bin/env python3
"""Generate every SVG asset of the profile README (stdlib only).

Live data comes from the GitHub API (uses GITHUB_TOKEN when present).
If the API is unreachable it falls back to data/snapshot.json.
Run:  python scripts/build.py
"""
import json, os, sys, datetime, urllib.request
from pathlib import Path
from xml.sax.saxutils import escape as esc

USER = "thepKz"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SNAP = ROOT / "data" / "snapshot.json"

# ---- palette: luxury gold on obsidian, neon cyan / magenta accents ----------
BG, BG2 = "#07060c", "#0d0b16"
GOLD, GOLD_HI, GOLD_LO = "#E8C170", "#F8EBC0", "#9C6F22"
CYAN, MAG, VIO, GRN = "#00F0FF", "#FF2E88", "#8B5CF6", "#39FF88"
TXT, DIM = "#F3ECDC", "#D2C49E"
CREAM, WARM = "#F1E9D8", "#E4D9BC"
MONO = "'JetBrains Mono','Fira Code','SF Mono',Consolas,'Courier New',monospace"
SANS = "'Segoe UI','Helvetica Neue',Arial,sans-serif"

LANG_SHORT = {"TypeScript": "TS", "JavaScript": "JS", "Python": "PY"}
LANG_COLOR = {"TypeScript": CYAN, "JavaScript": GOLD, "HTML": MAG, "CSS": VIO,
              "Python": GRN, "Java": "#FF8A3D", "C": "#8892A6", "EJS": "#B5651D"}


# ---------------------------------------------------------------- data -------
def fetch_data():
    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "profile-readme-builder"})
        tok = os.environ.get("GITHUB_TOKEN")
        if tok:
            req.add_header("Authorization", f"Bearer {tok}")
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.load(r)
    try:
        user = get(f"https://api.github.com/users/{USER}")
        repos, page = [], 1
        while True:
            chunk = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed&page={page}")
            repos += chunk
            if len(chunk) < 100:
                break
            page += 1
        data = {"user": {k: user[k] for k in ("public_repos", "followers", "created_at")},
                "repos": [{k: r.get(k) for k in ("name", "language", "stargazers_count", "fork", "pushed_at", "created_at")}
                          for r in repos],
                "synced": datetime.date.today().isoformat()}
        SNAP.write_text(json.dumps(data, indent=1), encoding="utf-8")
        return data
    except Exception as e:  # network / rate limit
        print("API unavailable, using snapshot:", e, file=sys.stderr)
        return json.loads(SNAP.read_text(encoding="utf-8"))


# ------------------------------------------------------------- svg kit -------
def svg(w, h, body, title, extra_defs=""):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".5" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_LO}"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".3" stop-color="{GOLD}"/><stop offset=".55" stop-color="{GOLD_LO}"/><stop offset=".8" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_HI}"/></linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="glow2" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".035"/></pattern>
<clipPath id="round"><rect width="{w}" height="{h}" rx="14"/></clipPath>
{extra_defs}
</defs>
<g clip-path="url(#round)">
<rect width="{w}" height="{h}" fill="url(#panel)"/>
{body}
<rect width="{w}" height="{h}" fill="url(#scan)"/>
</g>
<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="url(#edge)" stroke-opacity=".9" stroke-width="1.6"/>
<rect x="5" y="5" width="{w-10}" height="{h-10}" rx="10" fill="none" stroke="{GOLD}" stroke-opacity=".22"/>
</svg>
'''


def corners(w, h, c=GOLD, s=22, m=14):
    p = []
    for x, y, dx, dy in ((m, m, 1, 1), (w-m, m, -1, 1), (m, h-m, 1, -1), (w-m, h-m, -1, -1)):
        p.append(f'<path d="M{x} {y+dy*s} V{y} H{x+dx*s}" fill="none" stroke="{c}" stroke-width="2" opacity=".9"/>')
    return "".join(p)


def write(name, content):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(content, encoding="utf-8")
    print("wrote", name, len(content) // 1024 or 1, "KB")


# ---------------------------------------------------------------- hero -------
def hero(d):
    """Dark-luxe cyberpunk: one spotlit monogram stage, asymmetric type, quiet rails."""
    import random, math
    rnd = random.Random(23)
    W, H = 1000, 470
    n_repos = d["user"]["public_repos"]
    stars = sum(r["stargazers_count"] for r in d["repos"] if not r["fork"])
    CX, CY = 765, 222            # monogram centre
    CREAM = "#F1E9D8"
    defs, body = [], []
    defs.append(
        f'<radialGradient id="vig" cx=".72" cy=".42" r=".75"><stop offset="0" stop-color="#1c1426"/><stop offset=".55" stop-color="#0c0912"/><stop offset="1" stop-color="#050408"/></radialGradient>'
        f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".30"/><stop offset=".6" stop-color="{GOLD}" stop-opacity=".07"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="520" y2="0"><stop offset="0" stop-color="{CREAM}"/><stop offset=".38" stop-color="{CREAM}"/><stop offset=".5" stop-color="{GOLD}"/><stop offset=".62" stop-color="{CREAM}"/><stop offset="1" stop-color="{CREAM}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="-640 0;640 0" dur="6.5s" begin="1.6s" repeatCount="indefinite"/></linearGradient>'
        f'<linearGradient id="hexf" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a2033"/><stop offset=".5" stop-color="#120d1a"/><stop offset="1" stop-color="#0a0710"/></linearGradient>'
        f'<linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#07050b"/><stop offset="1" stop-color="#07050b" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fadeR" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#07050b"/><stop offset="1" stop-color="#07050b" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>')
    body.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')

    # --- far skyline (cool, very dim) + near skyline (warm black) -----------------
    def skyline(base, hmin, hmax, fill, seed, left_cap=None, win=0):
        r2 = random.Random(seed); x, out = 0, []
        while x < W:
            bw = r2.randint(24, 56); bh = r2.randint(hmin, hmax)
            if left_cap and x < 560: bh = min(bh, left_cap)
            out.append(f'<rect x="{x}" y="{base-bh}" width="{bw-2}" height="{bh}" fill="{fill}"/>')
            for _ in range(r2.randint(0, win)):
                wx = x + r2.randint(3, max(4, bw-8)); wy = base - r2.randint(5, max(6, bh-3)); c = r2.choice([GOLD, GOLD, CYAN, MAG])
                out.append(f'<rect x="{wx}" y="{wy}" width="2" height="2" fill="{c}"><animate attributeName="opacity" values=".85;.1;.85" dur="{r2.uniform(3,8):.1f}s" begin="-{r2.uniform(0,7):.1f}s" repeatCount="indefinite"/></rect>')
            x += bw
        return "".join(out)
    body.append(f'<g opacity=".9">{skyline(408, 60, 150, "#0f0b19", 5)}</g>')
    body.append(skyline(408, 14, 70, "#07050b", 9, left_cap=34, win=3))

    # --- spotlight cone + stage floor -------------------------------------------
    body.append(f'<polygon points="{CX-14},0 {CX+14},0 {CX+190},408 {CX-190},408" fill="url(#cone)"><animate attributeName="opacity" values=".75;1;.75" dur="6s" repeatCount="indefinite"/></polygon>')
    body.append(f'<ellipse cx="{CX}" cy="360" rx="210" ry="30" fill="url(#floor)"/>')
    for i, (rx, ry) in enumerate(((70, 10), (130, 18), (190, 26))):
        body.append(f'<ellipse cx="{CX}" cy="360" rx="{rx}" ry="{ry}" fill="none" stroke="{CYAN if i==1 else GOLD}" stroke-opacity=".5" stroke-width="1">'
                    f'<animate attributeName="stroke-opacity" values=".08;.7;.08" dur="4.5s" begin="{i*.9}s" repeatCount="indefinite"/></ellipse>')
    # floor perspective lines (stage only)
    body.append("".join(f'<line x1="{CX+i*14}" y1="338" x2="{CX+i*44}" y2="392" stroke="{CYAN}" stroke-opacity=".22"/>' for i in range(-9, 10)))

    # --- rain (atmosphere, very low key) ------------------------------------------
    rain = []
    for _ in range(38):
        x = rnd.uniform(0, W+60); dur = rnd.uniform(1.6, 3.2); ln = rnd.randint(10, 22)
        rain.append(f'<line x1="0" y1="0" x2="-3" y2="{ln}" stroke="{CYAN}" stroke-opacity="{rnd.uniform(.10,.24):.2f}" transform="translate({x:.0f} -30)">'
                    f'<animateTransform attributeName="transform" type="translate" values="{x:.0f} -30;{x-70:.0f} {H+20}" dur="{dur:.1f}s" begin="-{rnd.uniform(0,3):.1f}s" repeatCount="indefinite"/></line>')
    body.append("".join(rain))

    # --- monogram artefact -------------------------------------------------------
    hexpts = " ".join(f"{CX+62*math.cos(math.radians(60*k-90)):.1f},{CY+62*math.sin(math.radians(60*k-90)):.1f}" for k in range(6))
    hexin = " ".join(f"{CX+52*math.cos(math.radians(60*k-90)):.1f},{CY+52*math.sin(math.radians(60*k-90)):.1f}" for k in range(6))
    rot = lambda a, b, dur: f'<animateTransform attributeName="transform" type="rotate" values="{a} {CX} {CY};{b} {CX} {CY}" dur="{dur}s" repeatCount="indefinite"/>'
    body.append(
        f'<g>'
        f'<circle cx="{CX}" cy="{CY}" r="132" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width="7" stroke-dasharray="1 8.2">{rot(0,360,120)}</circle>'
        f'<circle cx="{CX}" cy="{CY}" r="112" fill="none" stroke="{GOLD_HI}" stroke-opacity=".35"/>'
        f'<circle cx="{CX}" cy="{CY}" r="94" fill="none" stroke="{CYAN}" stroke-opacity=".75" stroke-width="1.6" stroke-dasharray="90 40 14 40" filter="url(#glow)">{rot(360,0,36)}</circle>'
        f'<g>{rot(0,360,14)}<circle cx="{CX+112}" cy="{CY}" r="3.4" fill="{GOLD_HI}" filter="url(#glow)"/></g>'
        f'<polygon points="{hexpts}" fill="url(#hexf)" stroke="{GOLD}" stroke-width="1.6"/>'
        f'<polygon points="{hexin}" fill="none" stroke="{GOLD_HI}" stroke-opacity=".28"/>'
        f'<text x="{CX}" y="{CY+24}" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="70" fill="{CREAM}" filter="url(#glow)">T</text>'
        f'<rect x="{CX-62}" y="{CY-70}" width="22" height="140" fill="#fff" opacity="0" transform="skewX(-20)"><animate attributeName="x" values="{CX-90};{CX+70}" dur="5s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.10;0" dur="5s" repeatCount="indefinite"/></rect>'
        f'</g>')
    # HUD callouts around the artefact
    body.append(f'<g font-family="{MONO}" font-size="10" letter-spacing="2" fill="{DIM}">'
                f'<line x1="{CX-176}" y1="{CY-84}" x2="{CX-140}" y2="{CY-84}" stroke="{GOLD}" stroke-opacity=".6"/><text x="{CX-182}" y="{CY-81}" text-anchor="end">FULL-STACK</text>'
                f'<line x1="{CX-176}" y1="{CY+70}" x2="{CX-140}" y2="{CY+70}" stroke="{CYAN}" stroke-opacity=".6"/><text x="{CX-182}" y="{CY+73}" text-anchor="end">MICROSERVICES</text></g>')

    # --- rails ----------------------------------------------------------------------
    body.append(f'<g font-family="{MONO}" font-size="11" letter-spacing="3" fill="{DIM}">'
                f'<circle cx="38" cy="31" r="3" fill="{GRN}"><animate attributeName="opacity" values="1;.25;1" dur="2.4s" repeatCount="indefinite"/></circle>'
                f'<text x="50" y="35">MINTHEP // PORTFOLIO</text><text x="{W-38}" y="35" text-anchor="end">UID 107271915 · 2022—2026</text></g>'
                f'<line x1="38" y1="48" x2="{W-38}" y2="48" stroke="{GOLD}" stroke-opacity=".28"/>')

    # --- type block (asymmetric, left) ---------------------------------------------
    nattr = f'font-family="{SANS}" font-weight="800" font-size="84" letter-spacing="2" fill="url(#nm)"'
    for ln, y, delay in (("MAI TẤN", 146, 0.15), ("THÉP", 226, 0.45)):
        cid = f"rv{delay}".replace(".", "")
        defs.append(f'<clipPath id="{cid}"><rect x="40" y="{y-80}" width="0" height="100"><animate attributeName="width" values="0;520" dur="1.1s" begin="{delay}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect></clipPath>')
        g = (f'<text x="56" y="{y}" {nattr} fill="{CYAN}" opacity=".6" style="mix-blend-mode:screen">{ln}<animateTransform attributeName="transform" type="translate" calcMode="discrete" values="0 0;0 0;6 0;-4 0;0 0;0 0" keyTimes="0;.9;.915;.93;.945;1" dur="7s" begin="2s" repeatCount="indefinite"/></text>')
        body.append(f'<g clip-path="url(#{cid})">{g.replace("fill=\"url(#nm)\" fill=\"" + CYAN + "\"", "fill=\"" + CYAN + "\"")}'
                    f'<text x="56" y="{y}" {nattr} filter="url(#glow)" opacity=".9">{ln}</text></g>')
    body.append(f'<text x="58" y="268" font-family="{SANS}" font-weight="300" font-size="19" letter-spacing="5" fill="{GOLD}">FULL-STACK SOFTWARE ENGINEER</text>'
                f'<line x1="58" y1="282" x2="330" y2="282" stroke="{GOLD}" stroke-opacity=".5"/><rect x="58" y="281" width="40" height="2" fill="{GOLD_HI}"><animate attributeName="x" values="58;290;58" dur="5s" repeatCount="indefinite"/></rect>')
    phrases = ["> from requirements to production_", "> maps · 3D digital twins · AI agents_", "> react · nestjs · flutter · postgis_"]
    CYC, SLOT = 15, 5
    for i, ph in enumerate(phrases):
        cw = len(ph) * 9.9; cid = f"tp{i}"
        defs.append(f'<clipPath id="{cid}"><rect x="58" y="298" height="24" width="0"><animate attributeName="width" values="0;{cw:.0f};{cw:.0f};0;0" keyTimes="0;.15;.30;.31;1" dur="{CYC}s" begin="{i*SLOT+1.2}s" repeatCount="indefinite"/></rect></clipPath>')
        body.append(f'<text x="58" y="316" font-family="{MONO}" font-size="16" fill="{CREAM}" clip-path="url(#{cid})" xml:space="preserve">{esc(ph)}</text>')
    body.append(f'<g font-family="{MONO}" font-size="11" letter-spacing="2">'
                f'<rect x="58" y="332" width="188" height="26" rx="13" fill="{GRN}" fill-opacity=".07" stroke="{GRN}" stroke-opacity=".6"/>'
                f'<circle cx="75" cy="345" r="3.5" fill="{GRN}"><animate attributeName="opacity" values="1;.2;1" dur="1.8s" repeatCount="indefinite"/></circle>'
                f'<text x="88" y="349" fill="{GRN}">OPEN TO WORK</text>'
                f'<rect x="256" y="332" width="170" height="26" rx="13" fill="none" stroke="{GOLD}" stroke-opacity=".5"/><text x="271" y="349" fill="{GOLD}">HÀ NỘI · REMOTE</text></g>')

    # --- bottom rail: marquee -------------------------------------------------------
    S = "TYPESCRIPT  //  REACT  //  NEXT.JS  //  NESTJS  //  SPRING BOOT  //  FLUTTER  //  POSTGIS  //  THREE.JS  //  DOCKER  //  "
    S = S * 2; wt = len(S) * 10.2
    body.append(f'<line x1="38" y1="412" x2="{W-38}" y2="412" stroke="{GOLD}" stroke-opacity=".28"/>'
                f'<g font-family="{MONO}" font-size="12" letter-spacing="3" fill="{DIM}"><g><animateTransform attributeName="transform" type="translate" values="0 0;-{wt:.0f} 0" dur="46s" repeatCount="indefinite"/>'
                f'<text x="38" y="440" textLength="{wt:.0f}" lengthAdjust="spacing" xml:space="preserve">{S}</text><text x="{38+wt:.0f}" y="440" textLength="{wt:.0f}" lengthAdjust="spacing" xml:space="preserve">{S}</text></g></g>'
                f'<rect x="0" y="416" width="90" height="40" fill="url(#fadeL)"/><rect x="{W-90}" y="416" width="90" height="40" fill="url(#fadeR)"/>'
                f'<g font-family="{MONO}" font-size="11" letter-spacing="2" fill="{GOLD}"><text x="38" y="462" opacity=".0"></text></g>')
    # one slow scan line
    defs.append(f'<linearGradient id="sw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    body.append(f'<rect y="-90" width="{W}" height="90" fill="url(#sw)"><animate attributeName="y" values="-90;{H}" dur="9s" repeatCount="indefinite"/></rect>')
    body.append(corners(W, H, GOLD, 18, 12))
    return svg(W, H, "".join(body), "Mai Tan Thep — Full-stack software engineer", "".join(defs))


# ------------------------------------------------------------ section head ---


# ------------------------------------------------------------------ about ----
def about():
    W, H = 1000, 360
    lines = [
        (f'<tspan fill="{GRN}">thep@minthep</tspan><tspan fill="{DIM}">:</tspan><tspan fill="{CYAN}">~</tspan><tspan fill="{DIM}">$</tspan> <tspan fill="{TXT}">cat profile.json</tspan>'),
        f'<tspan fill="{DIM}">{{</tspan>',
        f'  <tspan fill="{MAG}">"name"</tspan>: <tspan fill="{GOLD}">"Mai Tấn Thép"</tspan>,   <tspan fill="{DIM}">// aka thepKz · hệ chơi 1 mình</tspan>',
        f'  <tspan fill="{MAG}">"role"</tspan>: <tspan fill="{GOLD}">"Full-Stack Software Engineer"</tspan>,',
        f'  <tspan fill="{MAG}">"base"</tspan>: <tspan fill="{GOLD}">"Hà Nội, Việt Nam"</tspan>,',
        f'  <tspan fill="{MAG}">"built"</tspan>: [<tspan fill="{GOLD}">"digital agri-extension + offline app"</tspan>, <tspan fill="{GOLD}">"3D digital twin"</tspan>, <tspan fill="{GOLD}">"AI agent desk"</tspan>],',
        f'  <tspan fill="{MAG}">"experience"</tspan>: <tspan fill="{GOLD}">"FPT Software · Korean Bridge Engineer"</tspan>,',
        f'  <tspan fill="{MAG}">"education"</tspan>: <tspan fill="{GOLD}">"FPT University · SE · GPA 8.1/10"</tspan>,',
        f'  <tspan fill="{MAG}">"languages"</tspan>: [<tspan fill="{GOLD}">"EN B2"</tspan>, <tspan fill="{GOLD}">"KR TOPIK II"</tspan>],',
        f'  <tspan fill="{MAG}">"status"</tspan>: <tspan fill="{GRN}">"open_to_work"</tspan>   <tspan fill="{DIM}">// remote worldwide</tspan>',
        f'<tspan fill="{DIM}">}}</tspan>',
    ]
    t = []
    for i, ln in enumerate(lines):
        y = 92 + i * 21
        t.append(f'<text x="34" y="{y}" font-family="{MONO}" font-size="15" fill="{TXT}" xml:space="preserve" opacity="0">{ln}'
                 f'<animate attributeName="opacity" from="0" to="1" dur=".25s" begin="{.35+i*.28:.2f}s" fill="freeze"/></text>')
    cursor = (f'<rect x="34" y="{92+len(lines)*21-14}" width="9" height="17" fill="{CYAN}">'
              f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect>')
    chrome = (f'<rect x="0" y="0" width="{W}" height="46" fill="#120f1e"/>'
              f'<circle cx="30" cy="23" r="6" fill="{MAG}"/><circle cx="52" cy="23" r="6" fill="{GOLD}"/><circle cx="74" cy="23" r="6" fill="{GRN}"/>'
              f'<text x="{W/2}" y="28" text-anchor="middle" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{DIM}">minthep://profile — zsh</text>'
              f'<line x1="0" y1="46" x2="{W}" y2="46" stroke="url(#edge)" stroke-opacity=".6"/>')
    return svg(W, H, chrome + "".join(t) + cursor + corners(W, H, CYAN), "About: profile.json in a terminal")


# ------------------------------------------------------------------ stack ----
STACK = [  # source of truth: minthep.com "Bộ kỹ năng"
    ("LANGUAGES", CYAN, ["TypeScript", "JavaScript", "Java", "Python", "Golang", "HTML/CSS"]),
    ("FRAMEWORKS", MAG, ["React", "Next.js", "Node.js", "Express", "NestJS", "Spring Boot", "ASP.NET", "Flutter", "Redux", "Three.js", "MapLibre", "Tailwind"]),
    ("DATA & CLOUD", GOLD, ["PostgreSQL + PostGIS", "MongoDB", "MySQL", "SQL Server", "Firebase", "Redis", "Cloudinary"]),
    ("DEVOPS & TOOLS", GRN, ["Docker", "GitHub Actions", "Vercel", "Netlify", "Render", "Postman", "Swagger", "Jira"]),
]




# ------------------------------------------------------------------ stats ----


# ---------------------------------------------------------------- cards ------
SITE = "https://minthep.com"
FEATURED = [  # source of truth: minthep.com "WORKS"  (name, tag, desc, chips, colour, link, repo)
    ("Khuyến nông số", "WEB · MOBILE · BẢN ĐỒ", ["Web quản trị và app di động cho", "Đề án 1 triệu héc-ta lúa."], ["Flutter", "NestJS", "PostGIS"], GOLD, SITE, None),
    ("Digital Twin toà nhà", "3D · IOT", ["Bản sao số toà nhà năm tầng,", "nối thiết bị thật."], ["Three.js", "IoT", "3D"], CYAN, SITE, None),
    ("VR360", "3D · TRẢI NGHIỆM", ["Tham quan không gian thật", "ngay trên trình duyệt."], ["3D", "Web", "Immersive"], VIO, SITE, None),
    ("Minte", "AI AGENT · SOLO", ["Bàn điều phối trợ lý AI", "có trí nhớ công ty."], ["AI Agent", "Solo", "Memory"], MAG, SITE, None),
    ("Website ICS", "NEXT.JS · DOANH NGHIỆP", ["Website năng lực an ninh mạng,", "dữ liệu và AI."], ["Next.js", "Enterprise", "SEO"], "#FF8A3D", SITE, None),
    ("TrustFundMe", "MICROSERVICES", ["Hệ thống thiện nguyện minh bạch."], ["Spring Cloud", "Eureka", "Team Lead"], GRN, "https://github.com/thepKz/trustfundme", "trustfundme"),
    ("Genkikoi", "FULL-STACK", ["Nền tảng chăm sóc và chữa bệnh", "cho cá Koi."], ["React", "Node", "MongoDB"], GOLD, "https://github.com/thepKz/genkikoi-fishcare-webapp", "genkikoi-fishcare-webapp"),
    ("Black Hole Magic", "NEXT.JS · MIGRATION", ["Website eSports chuyển lên", "Next.js 15."], ["Next.js 15", "App Router", "eSports"], CYAN, "https://github.com/thepKz/Black-Hole-Magic", "Black-Hole-Magic"),
]




# --------------------------------------------------------------- buttons -----


# ------------------------------------------------------------ divider/foot ---




# ------------------------------------------------------------- ornaments -----
import base64, textwrap


def coin(cx, cy, r, delay=0.0, flip=True, dur=5.0):
    """Cash coin (round, square hole) that floats and spins about its vertical axis."""
    k = r * .34
    flip_anim = (f'<animateTransform attributeName="transform" type="scale" values="1 1;.12 1;1 1;1 1" keyTimes="0;.18;.36;1" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>' if flip else "")
    return (f'<g transform="translate({cx} {cy})"><animateTransform attributeName="transform" additive="sum" type="translate" values="0 0;0 -9;0 0" dur="{dur+1.5}s" begin="-{delay}s" repeatCount="indefinite"/>'
            f'<g>{flip_anim}<circle r="{r}" fill="url(#gold)" stroke="{GOLD_HI}" stroke-width="1.2"/><circle r="{r*.82:.1f}" fill="none" stroke="{GOLD_LO}" stroke-width="1.2"/>'
            f'<rect x="{-k:.1f}" y="{-k:.1f}" width="{2*k:.1f}" height="{2*k:.1f}" fill="{BG}" stroke="{GOLD_LO}" stroke-width="1"/>'
            f'<path d="M{-r*.55:.1f} {-r*.55:.1f} A{r*.8:.1f} {r*.8:.1f} 0 0 1 {r*.2:.1f} {-r*.78:.1f}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.4"/></g></g>')


def sparkle(x, y, s=7, delay=0.0, col=GOLD_HI):
    return (f'<path d="M{x} {y-s} L{x+s*.25} {y-s*.25} L{x+s} {y} L{x+s*.25} {y+s*.25} L{x} {y+s} L{x-s*.25} {y+s*.25} L{x-s} {y} L{x-s*.25} {y-s*.25} Z" fill="{col}" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0" dur="2.8s" begin="{delay}s" repeatCount="indefinite"/></path>')


def foil_defs():
    return ""


# ------------------------------------------------------------------ donate ---
def donate():
    W, H = 1000, 540
    CX = 745
    b, defs = [], []
    defs.append(
        f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".30"/><stop offset=".7" stop-color="{GOLD}" stop-opacity=".06"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="vig2" cx=".74" cy=".45" r=".7"><stop offset="0" stop-color="#241a14"/><stop offset=".6" stop-color="#0c0910"/><stop offset="1" stop-color="#050408"/></radialGradient>'
        f'<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="qrclip"><rect x="0" y="0" width="300" height="318" rx="15"/></clipPath>')
    b.append(f'<rect width="{W}" height="{H}" fill="url(#vig2)"/>')
    # spotlight + floor
    b.append(f'<polygon points="{CX-20},0 {CX+20},0 {CX+260},470 {CX-260},470" fill="url(#cone)"><animate attributeName="opacity" values=".7;1;.7" dur="6s" repeatCount="indefinite"/></polygon>')
    b.append(f'<ellipse cx="{CX}" cy="472" rx="240" ry="30" fill="url(#floor)"/>')
    for i, (rx, ry) in enumerate(((90, 12), (160, 20), (230, 28))):
        b.append(f'<ellipse cx="{CX}" cy="472" rx="{rx}" ry="{ry}" fill="none" stroke="{GOLD}" stroke-opacity=".5"><animate attributeName="stroke-opacity" values=".06;.7;.06" dur="4.5s" begin="{i*.9}s" repeatCount="indefinite"/></ellipse>')
    # holo ring behind the slab
    b.append(f'<g><circle cx="{CX}" cy="262" r="238" fill="none" stroke="{GOLD}" stroke-opacity=".45" stroke-width="6" stroke-dasharray="1 9">'
             f'<animateTransform attributeName="transform" type="rotate" values="0 {CX} 262;360 {CX} 262" dur="150s" repeatCount="indefinite"/></circle>'
             f'<circle cx="{CX}" cy="262" r="214" fill="none" stroke="{CYAN}" stroke-opacity=".6" stroke-width="1.4" stroke-dasharray="110 50 16 50" filter="url(#glow)">'
             f'<animateTransform attributeName="transform" type="rotate" values="360 {CX} 262;0 {CX} 262" dur="60s" repeatCount="indefinite"/></circle></g>')
    # --- 3D slab -----------------------------------------------------------------
    bx, by, bw, bh = CX - 164, 96, 328, 346
    layers = []
    n = 16
    for i in range(n, 0, -1):
        t = i / n
        col = f"#{int(0x9C*(1-t)+0x24*t):02x}{int(0x6F*(1-t)+0x16*t):02x}{int(0x22*(1-t)+0x06*t):02x}"
        layers.append(f'<rect x="{bx+i*1.0:.1f}" y="{by+i*1.45:.1f}" width="{bw}" height="{bh}" rx="26" fill="{col}"/>')
    face = (f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="26" fill="url(#gold)"/>'
            f'<rect x="{bx+4}" y="{by+4}" width="{bw-8}" height="{bh-8}" rx="22" fill="none" stroke="{GOLD_HI}" stroke-opacity=".7"/>'
            f'<rect x="{bx+11}" y="{by+11}" width="{bw-22}" height="{bh-22}" rx="18" fill="#0a0710"/>')
    qr_b64 = base64.b64encode((ROOT / "data" / "donate-qr.png").read_bytes()).decode()
    img = (f'<g transform="translate({bx+14} {by+14})"><g clip-path="url(#qrclip)"><image href="data:image/png;base64,{qr_b64}" width="300" height="318" preserveAspectRatio="none"/>'
           f'<rect x="-120" y="-10" width="70" height="340" fill="url(#sheen)" transform="skewX(-18)" opacity=".7"><animate attributeName="x" values="-120;420" dur="5.5s" begin="1s" repeatCount="indefinite"/></rect></g></g>')
    # corner studs
    studs = "".join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{GOLD_HI}" stroke="{GOLD_LO}"/>' for x, y in ((bx+13, by+13), (bx+bw-13, by+13), (bx+13, by+bh-13), (bx+bw-13, by+bh-13)))
    b.append(f'<g transform="translate({CX} 270) skewY(-3) translate({-CX} -270)"><g>'
             f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="5s" repeatCount="indefinite"/>'
             f'{"".join(layers)}{face}{img}{studs}</g></g>')
    # coins + sparkles
    for (x, y, r, dl) in ((556, 150, 22, 0), (948, 190, 18, 1.2), (584, 430, 17, 2.1), (934, 410, 24, .6), (824, 58, 15, 1.7)):
        b.append(coin(x, y, r, dl))
    for (x, y, s, dl) in ((600, 80, 8, 0), (900, 120, 6, .9), (520, 300, 6, 1.7), (970, 300, 7, 2.2), (700, 40, 5, 1.2), (880, 480, 6, .4)):
        b.append(sparkle(x, y, s, dl))
    # scan prompt under the slab
    b.append(f'<g font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD_HI}"><rect x="{CX-86}" y="490" width="172" height="28" rx="14" fill="{BG}" fill-opacity=".85" stroke="{GOLD}" stroke-opacity=".7"/>'
             f'<text x="{CX+8}" y="508" text-anchor="middle">SCAN TO TIP</text>'
             f'<path d="M{CX-66} 505 l5 -7 l5 7" fill="none" stroke="{GOLD}" stroke-width="1.6"><animate attributeName="opacity" values="1;.2;1" dur="1.4s" repeatCount="indefinite"/></path></g>')
    # --- copy -------------------------------------------------------------------------
    b.append(f'<text x="56" y="78" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD}">ỦNG HỘ  ·  DONATE</text>'
             f'<line x1="56" y1="92" x2="150" y2="92" stroke="{GOLD}"/>'
             f'<text x="56" y="146" font-family="{SANS}" font-weight="800" font-size="38" fill="{CREAM}">Mời mình một ly cà phê,</text>'
             f'<text x="56" y="192" font-family="{SANS}" font-weight="800" font-size="38" fill="url(#gold)">để dự án còn chạy tiếp.</text>')
    para = textwrap.wrap("Mã nguồn, bài viết và công cụ mình chia sẻ đều miễn phí. Nếu chúng giúp được bạn, một khoản ủng hộ nhỏ là động lực rất lớn để mình tiếp tục xây và chia sẻ.", 58)
    for i, ln in enumerate(para):
        b.append(f'<text x="56" y="{232+i*23}" font-family="{SANS}" font-size="15" fill="{WARM}">{esc(ln)}</text>')
    steps = ["Mở MoMo hoặc app ngân hàng hỗ trợ VietQR", "Quét mã QR bên cạnh", "Nhập số tiền tuỳ tâm — cảm ơn bạn!"]
    y0 = 232 + len(para) * 23 + 24
    for i, st in enumerate(steps):
        y = y0 + i * 46
        b.append(f'<circle cx="74" cy="{y}" r="15" fill="{GOLD}" fill-opacity=".1" stroke="{GOLD}"/>'
                 f'<text x="74" y="{y+5}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{GOLD_HI}">{i+1}</text>'
                 f'<text x="104" y="{y+5}" font-family="{SANS}" font-size="16" fill="{CREAM}">{esc(st)}</text>')
        if i < len(steps) - 1:
            b.append(f'<line x1="74" y1="{y+16}" x2="74" y2="{y+30}" stroke="{GOLD}" stroke-opacity=".45"/>')
    cy = y0 + len(steps) * 46 + 4
    x = 58
    for t in ("MoMo", "VietQR", "napas 247"):
        w = len(t) * 9 + 30
        b.append(f'<rect x="{x}" y="{cy}" width="{w}" height="28" rx="14" fill="none" stroke="{GOLD}" stroke-opacity=".7"/><text x="{x+w/2}" y="{cy+18}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{GOLD_HI}">{t}</text>')
        x += w + 10
    return svg(W, H, "".join(b), "Donate: scan the VietQR code with MoMo or any banking app", "".join(defs))


# ------------------------------------------------------------ trajectory -----
TRAJ = [
    ("09/2022 — 05/2026", "FPT UNIVERSITY", "Kỹ thuật phần mềm (SE)", "GPA 8.1/10 · xếp loại Giỏi. Nền tảng kỹ thuật, 2 nhóm do mình dẫn dắt (Genkikoi, TrustFundMe).", CYAN),
    ("12/2024 — 07/2025", "FPT SOFTWARE", "Intern · Korean Bridge Engineer", "Dịch tài liệu kỹ thuật và đặc tả yêu cầu, tham gia quy trình Agile/Scrum, theo dõi task qua Jira.", MAG),
    ("01/2026 — 03/2026", "FPT SOFTWARE", "Fresher · Korean Bridge Engineer", "Tự phân tích và lập tài liệu yêu cầu, điều phối Scrum hằng ngày, báo cáo tiến độ qua Jira và Confluence.", GOLD),
    ("2026 — NAY", "DỰ ÁN DOANH NGHIỆP", "Kỹ sư phần mềm", "Web quản trị và app Flutter khuyến nông số, lớp 3D cho digital twin toà nhà, website năng lực công ty.", GRN),
]
CERTS = ["Generative AI Essentials · Microsoft & LinkedIn", "Scrum for Developers · LinkedIn", "English B2 · TOPIK II"]


def trajectory():
    W, H = 1000, 372
    b = []
    colw = 222; x0 = 34; ly = 78
    b.append(f'<line x1="{x0+10}" y1="{ly}" x2="{W-34}" y2="{ly}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="2"/>'
             f'<circle r="4" cy="{ly}" fill="{GOLD_HI}" filter="url(#glow)"><animate attributeName="cx" values="{x0+10};{W-34};{x0+10}" dur="9s" repeatCount="indefinite"/></circle>')
    for i, (date, org, role, desc, col) in enumerate(TRAJ):
        x = x0 + i * (colw + 14) + 10
        b.append(f'<g><circle cx="{x}" cy="{ly}" r="9" fill="{BG}" stroke="{col}" stroke-width="2"/><circle cx="{x}" cy="{ly}" r="3.5" fill="{col}"><animate attributeName="opacity" values="1;.3;1" dur="2.6s" begin="-{i*.6}s" repeatCount="indefinite"/></circle></g>'
                 f'<text x="{x-10}" y="{ly-26}" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{col}">{esc(date)}</text>'
                 f'<text x="{x-10}" y="{ly+38}" font-family="{SANS}" font-weight="800" font-size="16" letter-spacing="2" fill="{CREAM}">{esc(org)}</text>')
        for j, ln in enumerate(textwrap.wrap(role, 26)):
            b.append(f'<text x="{x-10}" y="{ly+62+j*19}" font-family="{SANS}" font-weight="600" font-size="14" fill="{col}">{esc(ln)}</text>')
        ry = ly + 62 + len(textwrap.wrap(role, 26)) * 19 + 8
        for j, ln in enumerate(textwrap.wrap(desc, 30)):
            b.append(f'<text x="{x-10}" y="{ry+j*20}" font-family="{SANS}" font-size="13" fill="{WARM}">{esc(ln)}</text>')
    # certs
    cy = 292
    b.append(f'<text x="44" y="{cy-14}" font-family="{MONO}" font-size="11" letter-spacing="4" fill="{GOLD}">CHỨNG CHỈ &amp; NGOẠI NGỮ</text><line x1="44" y1="{cy-6}" x2="{W-44}" y2="{cy-6}" stroke="{GOLD}" stroke-opacity=".3"/>')
    x = 44
    for c in CERTS:
        w = len(c) * 6.6 + 34
        b.append(f'<rect x="{x}" y="{cy+6}" width="{w:.0f}" height="30" rx="15" fill="{GOLD}" fill-opacity=".06" stroke="{GOLD}" stroke-opacity=".6"/>'
                 f'<circle cx="{x+16:.0f}" cy="{cy+21}" r="3" fill="{GOLD_HI}"/><text x="{x+28:.0f}" y="{cy+25}" font-family="{SANS}" font-size="12" fill="{CREAM}">{esc(c)}</text>')
        x += w + 10
    return svg(W, H, "".join(b), "Trajectory: education and experience timeline")


# ======================= v3: artistic lower sections ==========================
import math


def hexpts(cx, cy, r, rot=-90):
    return " ".join(f"{cx+r*math.cos(math.radians(60*k+rot)):.1f},{cy+r*math.sin(math.radians(60*k+rot)):.1f}" for k in range(6))


def sweep_defs(gid="nm", span=700, dur=7):
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{span}" y2="0"><stop offset="0" stop-color="{CREAM}"/><stop offset=".36" stop-color="{CREAM}"/>'
            f'<stop offset=".5" stop-color="{GOLD}"/><stop offset=".64" stop-color="{CREAM}"/><stop offset="1" stop-color="{CREAM}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="-{span} 0;{span} 0" dur="{dur}s" repeatCount="indefinite"/></linearGradient>')


# ------------------------------------------------------------ section head ---
def section(num, title, sub):
    W, H = 1000, 96
    defs = sweep_defs("nm", 800, 8)
    b = [f'<rect width="{W}" height="{H}" fill="url(#panel)"/>',
         f'<radialGradient id="hg" cx=".08" cy=".5" r=".6"><stop offset="0" stop-color="{GOLD}" stop-opacity=".18"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient><rect width="{W}" height="{H}" fill="url(#hg)"/>',
         f'<text x="{W-30}" y="88" text-anchor="end" font-family="{SANS}" font-weight="800" font-size="104" fill="none" stroke="{GOLD}" stroke-opacity=".22" stroke-width="1.2">{num}</text>',
         f'<circle cx="64" cy="48" r="38" fill="none" stroke="{GOLD}" stroke-opacity=".5" stroke-width="3" stroke-dasharray="1 7"><animateTransform attributeName="transform" type="rotate" values="0 64 48;360 64 48" dur="40s" repeatCount="indefinite"/></circle>',
         f'<polygon points="{hexpts(64,48,29)}" fill="#120d1a" stroke="url(#edge)" stroke-width="2"/>',
         f'<polygon points="{hexpts(64,48,23)}" fill="none" stroke="{GOLD_HI}" stroke-opacity=".3"/>',
         f'<text x="64" y="55" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="20" fill="{GOLD_HI}">{num}</text>',
         f'<text x="122" y="36" font-family="{MONO}" font-size="11" letter-spacing="4" fill="{GOLD}">// {esc(sub)}</text>',
         f'<text x="122" y="72" font-family="{SANS}" font-weight="800" font-size="32" letter-spacing="9" fill="url(#nm)" filter="url(#glow)">{esc(title)}</text>',
         f'<line x1="122" y1="84" x2="{W-60}" y2="84" stroke="{GOLD}" stroke-opacity=".28"/>',
         f'<rect x="122" y="83" width="56" height="2" fill="{GOLD_HI}"><animate attributeName="x" values="122;{W-120};122" dur="6s" repeatCount="indefinite"/></rect>',
         sparkle(W-70, 24, 6, 0.5)]
    return svg(W, H, "".join(b), f"{num} {title}", defs)


# ------------------------------------------------------------------ stack ----
def stack():
    W, X0, XMAX, LH = 1000, 232, 968, 46
    defs = (f'<linearGradient id="chip" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c1526"/><stop offset="1" stop-color="#0c0912"/></linearGradient>'
            f'<linearGradient id="shim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="spot" cx=".85" cy="0" r=".9"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>')
    y, bands = 22, []
    for gi, (label, col, items) in enumerate(STACK):
        x, row, pos = X0, 0, []
        for it in items:
            w = len(it) * 8.6 + 36
            if x + w > XMAX:
                x, row = X0, row + 1
            pos.append((it, x, row, w)); x += w + 12
        rows = row + 1; bh = rows * LH + 18
        bands.append(f'<rect x="16" y="{y}" width="{W-32}" height="{bh}" rx="14" fill="{col}" fill-opacity=".035" stroke="{col}" stroke-opacity=".2"/>'
                     f'<rect x="16" y="{y+14}" width="3" height="{bh-28}" fill="{col}"/>')
        cy0 = y + bh / 2
        bands.append(f'<polygon points="{hexpts(62,cy0,22)}" fill="#120d1a" stroke="{col}" stroke-width="1.6"/><text x="62" y="{cy0+5}" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="14" fill="{col}">{gi+1:02d}</text>'
                     f'<text x="98" y="{cy0-2}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{col}">{esc(label)}</text>'
                     f'<text x="98" y="{cy0+16}" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{WARM}">{len(items):02d} ITEMS</text>')
        for i, (it, cx, r, w) in enumerate(pos):
            cy = y + 9 + r * LH
            bands.append(f'<g><rect x="{cx:.0f}" y="{cy}" width="{w:.0f}" height="36" rx="18" fill="url(#chip)" stroke="{col}" stroke-opacity=".75"/>'
                         f'<path d="M{cx+14:.0f} {cy+1.5} H{cx+w-14:.0f}" stroke="#fff" stroke-opacity=".14"/>'
                         f'<circle cx="{cx+17:.0f}" cy="{cy+18}" r="3.2" fill="{col}"><animate attributeName="opacity" values="1;.25;1" dur="{2+(i%3)*.7:.1f}s" begin="-{i*.4:.1f}s" repeatCount="indefinite"/></circle>'
                         f'<text x="{cx+30:.0f}" y="{cy+23}" font-family="{MONO}" font-size="14" fill="{CREAM}">{esc(it)}</text></g>')
        y += bh + 12
    H = y + 10
    body = f'<rect width="{W}" height="{H}" fill="url(#spot)"/>' + "".join(bands) + \
        f'<rect x="-200" y="0" width="160" height="{H}" fill="url(#shim)" transform="skewX(-18)"><animate attributeName="x" values="-200;{W+120}" dur="7s" repeatCount="indefinite"/></rect>'
    return svg(W, H, body, "Tech stack: languages, frameworks, data and cloud, devops and tools", defs)


# ------------------------------------------------------------------ stats ----
def stats(d):
    from collections import Counter
    W, H = 1000, 560
    own = [r for r in d["repos"] if not r["fork"] and r["name"] != USER]
    allown = [r for r in d["repos"] if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in allown)
    yrs = datetime.date.today().year - int(d["user"]["created_at"][:4])
    tiles = [("REPOSITORIES", d["user"]["public_repos"], GOLD), ("STARS EARNED", stars, MAG),
             ("FOLLOWERS", d["user"]["followers"], CYAN), ("YEARS ON GITHUB", f"{yrs}+", GRN)]
    defs = (f'<radialGradient id="spot" cx=".3" cy="0" r=".9"><stop offset="0" stop-color="{GOLD}" stop-opacity=".14"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".55" stop-color="{GOLD}"/><stop offset="1" stop-color="{MAG}"/></linearGradient>')
    b = [f'<rect width="{W}" height="{H}" fill="url(#spot)"/>']
    for i, (lab, val, col) in enumerate(tiles):
        x = 30 + (i % 2) * 245; y = 30 + (i // 2) * 120
        b.append(f'<rect x="{x}" y="{y}" width="230" height="104" rx="12" fill="{col}" fill-opacity=".05" stroke="{col}" stroke-opacity=".6"/>'
                 f'<path d="M{x} {y+18} V{y} H{x+18}" fill="none" stroke="{col}" stroke-width="2.5"/>'
                 f'<circle cx="{x+190}" cy="{y+34}" r="20" fill="none" stroke="{col}" stroke-opacity=".5" stroke-width="2" stroke-dasharray="3 5"><animateTransform attributeName="transform" type="rotate" values="0 {x+190} {y+34};360 {x+190} {y+34}" dur="{14+i*4}s" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{x+190}" cy="{y+34}" r="4" fill="{col}" filter="url(#glow)"/>'
                 f'<text x="{x+22}" y="{y+64}" font-family="{SANS}" font-weight="800" font-size="46" fill="{col}" filter="url(#glow)">{val}</text>'
                 f'<text x="{x+22}" y="{y+89}" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{WARM}">{lab}</text>')
    rx = 548
    b.append(f'<text x="{rx}" y="48" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD}">RECENT SIGNAL // LAST PUSHES</text><line x1="{rx}" y1="62" x2="{W-30}" y2="62" stroke="{GOLD}" stroke-opacity=".4"/>')
    recent = sorted(own, key=lambda r: r["pushed_at"], reverse=True)[:6]
    b.append(f'<line x1="{rx+8}" y1="84" x2="{rx+8}" y2="{92+5*36}" stroke="{GOLD}" stroke-opacity=".3"/>')
    for i, r in enumerate(recent):
        y = 92 + i * 36; col = LANG_COLOR.get(r["language"], "#7a7390")
        b.append(f'<circle cx="{rx+8}" cy="{y-5}" r="5.5" fill="{BG}" stroke="{col}" stroke-width="2"/><circle cx="{rx+8}" cy="{y-5}" r="2" fill="{col}"><animate attributeName="opacity" values="1;.2;1" dur="2.4s" begin="-{i*.4:.1f}s" repeatCount="indefinite"/></circle>'
                 f'<text x="{rx+30}" y="{y}" font-family="{MONO}" font-size="15" fill="{CREAM}">{esc(r["name"][:24])}</text>'
                 f'<text x="{W-30}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{WARM}">{esc(r["language"] or "—")} · {r["pushed_at"][:10]}</text>')
    # repos created per year (real data)
    b.append(f'<text x="30" y="312" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD}">REPOS CREATED // PER YEAR</text><line x1="30" y1="324" x2="490" y2="324" stroke="{GOLD}" stroke-opacity=".4"/>')
    cy_ = Counter(int(r["created_at"][:4]) for r in allown if r.get("created_at"))
    if cy_:
        years = list(range(min(cy_), datetime.date.today().year + 1)); mx = max(cy_.values()); base = 500
        bw = min(70, 400 // len(years) - 16)
        for i, yr in enumerate(years):
            n = cy_.get(yr, 0); h = max(3, 130 * n / mx); x = 52 + i * (460 // len(years))
            b.append(f'<rect x="{x}" y="{base-130}" width="{bw}" height="130" rx="6" fill="{GOLD}" fill-opacity=".04"/>'
                     f'<rect x="{x}" y="{base-h:.0f}" width="{bw}" height="{h:.0f}" rx="6" fill="url(#bar)"><animate attributeName="height" values="0;{h:.0f}" dur="1.4s" begin="{i*.15}s" fill="freeze"/><animate attributeName="y" values="{base};{base-h:.0f}" dur="1.4s" begin="{i*.15}s" fill="freeze"/></rect>'
                     f'<text x="{x+bw/2}" y="{base-h-8:.0f}" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="14" fill="{GOLD_HI}">{n}</text>'
                     f'<text x="{x+bw/2}" y="{base+20}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{WARM}">{yr}</text>')
    # language donut (primary language by repo count)
    c = Counter(r["language"] for r in allown if r["language"]); tot = sum(c.values())
    b.append(f'<text x="{rx}" y="312" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD}">LANGUAGE SPECTRUM</text><line x1="{rx}" y1="324" x2="{W-30}" y2="324" stroke="{GOLD}" stroke-opacity=".4"/>')
    R, DCX, DCY = 64, rx + 86, 424; C = 2 * math.pi * R; cum = 0; segs = []
    for lang, n in c.most_common():
        L = C * n / tot; col = LANG_COLOR.get(lang, "#7a7390")
        segs.append(f'<circle cx="{DCX}" cy="{DCY}" r="{R}" fill="none" stroke="{col}" stroke-width="22" stroke-dasharray="{max(L-3,1):.1f} {C-max(L-3,1):.1f}" stroke-dashoffset="{-cum:.1f}"/>'); cum += L
    b.append(f'<g transform="rotate(-90 {DCX} {DCY})">{"".join(segs)}</g>'
             f'<circle cx="{DCX}" cy="{DCY}" r="43" fill="none" stroke="{GOLD}" stroke-opacity=".4" stroke-dasharray="2 5"><animateTransform attributeName="transform" type="rotate" values="0 {DCX} {DCY};360 {DCX} {DCY}" dur="30s" repeatCount="indefinite"/></circle>'
             f'<text x="{DCX}" y="{DCY+3}" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="26" fill="{CREAM}">{tot}</text><text x="{DCX}" y="{DCY+20}" text-anchor="middle" font-family="{MONO}" font-size="9" letter-spacing="2" fill="{WARM}">REPOS</text>')
    for i, (lang, n) in enumerate(c.most_common(8)):
        col = LANG_COLOR.get(lang, "#7a7390"); y = 352 + i * 24
        b.append(f'<rect x="{rx+190}" y="{y-9}" width="10" height="10" rx="2" fill="{col}"/><text x="{rx+208}" y="{y}" font-family="{MONO}" font-size="13" fill="{CREAM}">{esc(lang)}</text>'
                 f'<text x="{W-30}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{GOLD_HI}">{round(100*n/tot)}%</text>')
    b.append(f'<text x="{W-30}" y="{H-14}" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{WARM}">SYNCED {d.get("synced","")} · AUTO-UPDATED DAILY</text>')
    return svg(W, H, "".join(b), "GitHub stats for thepKz", defs)


# ---------------------------------------------------------------- glyphs -----
def glyph(kind, c):
    st = f'fill="{c}" fill-opacity=".10" stroke="{c}" stroke-width="2" stroke-linejoin="round"'
    if kind == "agri":
        return (f'<ellipse cx="0" cy="26" rx="14" ry="4" fill="none" stroke="{c}" stroke-opacity=".7"><animate attributeName="rx" values="8;26;8" dur="2.6s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".8;0;.8" dur="2.6s" repeatCount="indefinite"/></ellipse>'
                f'<path d="M0 -24 C-14 -24 -20 -12 -20 -5 C-20 8 0 24 0 24 C0 24 20 8 20 -5 C20 -12 14 -24 0 -24 Z" {st}/><circle cy="-6" r="6" fill="{c}"/>'
                f'<path d="M-30 20 q6 -12 10 -2 M30 20 q-6 -12 -10 -2" fill="none" stroke="{c}" stroke-opacity=".7"/>')
    if kind == "twin":
        return (f'<g opacity=".5" transform="translate(7 -7)"><polygon points="0,-22 20,-11 0,0 -20,-11" {st}/></g>'
                f'<polygon points="0,-22 20,-11 0,0 -20,-11" {st}/><polygon points="-20,-11 0,0 0,24 -20,13" {st}/><polygon points="20,-11 0,0 0,24 20,13" {st}/>'
                f'<circle cx="0" cy="0" r="3" fill="{c}"><animate attributeName="r" values="2;6;2" dur="2s" repeatCount="indefinite"/></circle>')
    if kind == "vr":
        return (f'<ellipse rx="32" ry="11" fill="none" stroke="{c}" stroke-opacity=".6" stroke-dasharray="4 5"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="12s" repeatCount="indefinite"/></ellipse>'
                f'<rect x="-24" y="-12" width="48" height="24" rx="11" {st}/><circle cx="-10" r="6" fill="{c}" fill-opacity=".35" stroke="{c}"/><circle cx="10" r="6" fill="{c}" fill-opacity=".35" stroke="{c}"/>')
    if kind == "ai":
        pts = [(-22, -14), (22, -14), (-22, 14), (22, 14)]
        ln = "".join(f'<line x1="0" y1="0" x2="{x}" y2="{y}" stroke="{c}" stroke-opacity=".6"/><circle cx="{x}" cy="{y}" r="4.5" {st}/>' for x, y in pts)
        return (ln + f'<circle r="9" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-width="2"><animate attributeName="r" values="8;12;8" dur="2s" repeatCount="indefinite"/></circle><circle r="3.5" fill="{c}"/>')
    if kind == "shield":
        return (f'<path d="M0 -26 L21 -17 V2 C21 15 10 23 0 27 C-10 23 -21 15 -21 2 V-17 Z" {st}/><rect x="-7" y="-3" width="14" height="11" rx="2" fill="{c}"/><path d="M-4 -3 v-4 a4 4 0 0 1 8 0 v4" fill="none" stroke="{c}" stroke-width="2"/>'
                f'<line x1="-16" x2="16" y1="-14" y2="-14" stroke="{c}" stroke-opacity=".8"><animate attributeName="y1" values="-14;18;-14" dur="3s" repeatCount="indefinite"/><animate attributeName="y2" values="-14;18;-14" dur="3s" repeatCount="indefinite"/></line>')
    if kind == "heart":
        return (f'<g><animateTransform attributeName="transform" type="scale" values="1;1.1;1" dur="1.6s" repeatCount="indefinite"/><path d="M0 22 C-32 2 -22 -24 -8 -19 C-3 -17 0 -13 0 -11 C0 -13 3 -17 8 -19 C22 -24 32 2 0 22 Z" {st}/>'
                f'<circle cy="-2" r="7" fill="url(#gold)" stroke="{GOLD_HI}"/><rect x="-2.6" y="-4.6" width="5.2" height="5.2" fill="{BG}"/></g>')
    if kind == "koi":
        return (f'<g><animateTransform attributeName="transform" type="translate" values="-3 0;3 0;-3 0" dur="2.4s" repeatCount="indefinite"/><ellipse cx="-4" rx="19" ry="10" {st}/>'
                f'<g><animateTransform attributeName="transform" type="rotate" values="-8 14 0;8 14 0;-8 14 0" dur="1.2s" repeatCount="indefinite"/><path d="M14 0 L32 -11 Q25 0 32 11 Z" {st}/></g>'
                f'<circle cx="-14" cy="-3" r="2.2" fill="{c}"/><path d="M-2 -10 q4 -8 10 -5 M-2 10 q4 8 10 5" fill="none" stroke="{c}"/></g>')
    if kind == "hole":
        return (f'<ellipse rx="30" ry="10" fill="none" stroke="{c}" stroke-opacity=".7" stroke-dasharray="6 4" transform="rotate(-18)"><animate attributeName="stroke-dashoffset" values="0;-40" dur="3s" repeatCount="indefinite"/></ellipse>'
                f'<ellipse rx="22" ry="7" fill="none" stroke="{GOLD}" stroke-opacity=".6" transform="rotate(-18)"/><circle r="11" fill="{BG}" stroke="{c}" stroke-width="2"/><circle r="11" fill="none" stroke="#fff" stroke-opacity=".25"/>'
                f'<path d="M-30 -18 q10 6 14 14" fill="none" stroke="{c}" stroke-opacity=".5"/>')
    return ""


GLYPHS = ["agri", "twin", "vr", "ai", "shield", "heart", "koi", "hole"]


def card(spec, d, idx):
    name, tag, desc, tags, col, link, repo = spec
    W, H = 490, 196
    r = next((x for x in d["repos"] if x["name"] == repo), {}) if repo else {}
    defs = (f'<radialGradient id="cg" cx=".86" cy=".3" r=".55"><stop offset="0" stop-color="{col}" stop-opacity=".28"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="shim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    b = [f'<rect width="{W}" height="{H}" fill="url(#cg)"/>',
         f'<text x="{W-18}" y="{H-14}" text-anchor="end" font-family="{SANS}" font-weight="800" font-size="86" fill="none" stroke="{col}" stroke-opacity=".16" stroke-width="1.2">{idx+1:02d}</text>',
         f'<rect x="0" y="0" width="{W}" height="4" fill="{col}"><animate attributeName="opacity" values=".35;1;.35" dur="3s" begin="-{idx*.5}s" repeatCount="indefinite"/></rect>',
         f'<g transform="translate({W-72} 66) scale(1.2)">{glyph(GLYPHS[idx], col)}</g>',
         f'<text x="26" y="44" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{col}">{idx+1:02d} // {esc(tag)}</text>',
         f'<text x="26" y="82" font-family="{SANS}" font-weight="800" font-size="24" fill="{CREAM}">{esc(name)}</text>']
    for i, ln in enumerate(desc):
        b.append(f'<text x="26" y="{110+i*21}" font-family="{SANS}" font-size="14" fill="{WARM}">{esc(ln)}</text>')
    x = 26
    for t in tags:
        w = len(t) * 7.4 + 22
        b.append(f'<rect x="{x}" y="156" width="{w:.0f}" height="24" rx="12" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".65"/><text x="{x+11}" y="172" font-family="{MONO}" font-size="11" fill="{col}">{esc(t)}</text>')
        x += w + 8
    if r:
        b.append(f'<text x="{W-24}" y="{H-24}" text-anchor="end" font-family="{MONO}" font-size="14" fill="{GOLD_HI}">★ {r.get("stargazers_count", 0)}</text>')
    else:
        b.append(f'<text x="{W-24}" y="{H-24}" text-anchor="end" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{WARM}">minthep.com ↗</text>')
    b.append(f'<rect x="-140" y="0" width="110" height="{H}" fill="url(#shim)" transform="skewX(-20)"><animate attributeName="x" values="-140;{W+80}" dur="6.5s" begin="{idx*.9:.1f}s" repeatCount="indefinite"/></rect>')
    return svg(W, H, "".join(b), f"Project: {name}", defs)


# --------------------------------------------------------------- buttons -----
def btn_icon(key, c):
    s = f'fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    return {"web": f'<circle r="8" {s}/><ellipse rx="3.6" ry="8" {s}/><line x1="-8" x2="8" {s}/>',
            "li": f'<text y="5" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="14" fill="{c}">in</text>',
            "fb": f'<text y="6" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="17" fill="{c}">f</text>',
            "ig": f'<rect x="-8" y="-8" width="16" height="16" rx="4.5" {s}/><circle r="3.6" {s}/><circle cx="5" cy="-5" r=".9" fill="{c}"/>',
            "mail": f'<rect x="-9" y="-6.5" width="18" height="13" rx="2.5" {s}/><path d="M-8 -5 L0 2 L8 -5" {s}/>'}[key]


def button(fname, label, sub, col):
    key = {"btn-web.svg": "web", "btn-linkedin.svg": "li", "btn-facebook.svg": "fb", "btn-instagram.svg": "ig", "btn-mail.svg": "mail"}[fname]
    W, H = 200, 60
    defs = '<linearGradient id="shim" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
    b = (f'<rect width="{W}" height="{H}" fill="{col}" fill-opacity=".06"/>'
         f'<circle cx="34" cy="30" r="20" fill="#120d1a" stroke="{col}" stroke-width="1.8"/><circle cx="34" cy="30" r="25" fill="none" stroke="{col}" stroke-opacity=".5" stroke-dasharray="2 5"><animateTransform attributeName="transform" type="rotate" values="0 34 30;360 34 30" dur="16s" repeatCount="indefinite"/></circle>'
         f'<g transform="translate(34 30)">{btn_icon(key, col)}</g>'
         f'<text x="68" y="28" font-family="{SANS}" font-weight="800" font-size="15" letter-spacing="3" fill="{col}">{esc(label)}</text>'
         f'<text x="68" y="45" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{WARM}">{esc(sub)}</text>'
         f'<rect x="-50" y="0" width="40" height="{H}" fill="url(#shim)" transform="skewX(-20)"><animate attributeName="x" values="-50;{W+40}" dur="4s" repeatCount="indefinite"/></rect>')
    return svg(W, H, b, f"{label} link", defs).replace('rx="14"', 'rx="12"')


# ------------------------------------------------------- divider / footer ----
def divider():
    W, H = 1000, 44
    defs = f'<linearGradient id="dl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GOLD}" stop-opacity="0"/><stop offset=".5" stop-color="{GOLD}" stop-opacity=".9"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
    b = [f'<line x1="30" y1="22" x2="{W-30}" y2="22" stroke="url(#dl)" stroke-width="1.4"/>',
         f'<circle r="3" cy="22" fill="{GOLD_HI}" filter="url(#glow)"><animate attributeName="cx" values="40;{W-40};40" dur="7s" repeatCount="indefinite"/></circle>']
    for dx in (70, 130, 190, 250):
        for sgn in (-1, 1):
            x = 500 + sgn * dx
            b.append(f'<path d="M{x} 17 L{x+5} 22 L{x} 27 L{x-5} 22 Z" fill="{BG}" stroke="{GOLD}" stroke-opacity="{.9 - dx/400:.2f}"/>')
    b.append(f'<circle cx="500" cy="22" r="19" fill="none" stroke="{GOLD}" stroke-opacity=".5" stroke-dasharray="2 4"><animateTransform attributeName="transform" type="rotate" values="0 500 22;360 500 22" dur="14s" repeatCount="indefinite"/></circle>')
    b.append(coin(500, 22, 11, 0, True, 6))
    out = svg(W, H, "".join(b), "divider", defs)
    out = out.replace(f'<rect width="{W}" height="{H}" fill="url(#panel)"/>', "").replace(f'<rect width="{W}" height="{H}" fill="url(#scan)"/>', "")
    i = out.index('<rect x=".75"'); j = out.index('</svg>')
    return out[:i] + out[j:]


def footer(d):
    import random
    rnd = random.Random(4)
    W, H = 1000, 230
    defs = (f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".26"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            + sweep_defs("nm", 800, 8))
    b = [f'<rect width="{W}" height="{H}" fill="#08060c"/>', f'<polygon points="486,0 514,0 700,{H} 300,{H}" fill="url(#cone)"><animate attributeName="opacity" values=".6;1;.6" dur="6s" repeatCount="indefinite"/></polygon>']
    x = 0
    while x < W:
        bw = rnd.randint(24, 54); bh = rnd.randint(24, 84)
        if 360 < x < 640:
            bh = int(bh * .35)
        b.append(f'<rect x="{x}" y="{H-bh}" width="{bw-2}" height="{bh}" fill="#0d0914"/>')
        for _ in range(rnd.randint(0, 3)):
            b.append(f'<rect x="{x+rnd.randint(3,max(4,bw-8))}" y="{H-rnd.randint(6,max(7,bh-4))}" width="2" height="2" fill="{rnd.choice([GOLD,GOLD,CYAN,MAG])}"><animate attributeName="opacity" values=".9;.1;.9" dur="{rnd.uniform(3,8):.1f}s" begin="-{rnd.uniform(0,7):.1f}s" repeatCount="indefinite"/></rect>')
        x += bw
    for _ in range(26):
        rx_ = rnd.uniform(0, W + 40); dur = rnd.uniform(1.8, 3.4)
        b.append(f'<line x2="-3" y2="{rnd.randint(10,20)}" stroke="{CYAN}" stroke-opacity="{rnd.uniform(.1,.22):.2f}"><animateTransform attributeName="transform" type="translate" values="{rx_:.0f} -20;{rx_-60:.0f} {H+10}" dur="{dur:.1f}s" begin="-{rnd.uniform(0,3):.1f}s" repeatCount="indefinite"/></line>')
    b.append(f'<ellipse cx="500" cy="{H-22}" rx="250" ry="14" fill="url(#floor)"/>')
    b.append(f'<text x="500" y="50" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="7" fill="{GOLD}">CONNECTION CLOSED  ·  THANKS FOR STOPPING BY</text>')
    b.append(f'<line x1="330" y1="66" x2="670" y2="66" stroke="{GOLD}" stroke-opacity=".5"/><path d="M500 60 l6 6 l-6 6 l-6 -6 Z" fill="{BG}" stroke="{GOLD}"/>')
    b.append(f'<text x="500" y="116" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="25" letter-spacing="5" fill="url(#nm)" filter="url(#glow)">MADE WITH CODE &amp; CAFFEINE</text>')
    b.append(f'<text x="500" y="148" text-anchor="middle" font-family="{SANS}" font-weight="300" font-size="15" letter-spacing="9" fill="{GOLD}">MAI TẤN THÉP  ·  2022 — {datetime.date.today().year}</text>')
    for (cx, cy, r, dl) in ((120, 104, 18, 0), (880, 104, 18, 1.1), (190, 158, 12, 2), (810, 158, 12, .6)):
        b.append(coin(cx, cy, r, dl))
    for (sx, sy, s, dl) in ((260, 60, 6, 0), (740, 70, 7, .8), (60, 90, 5, 1.6), (950, 100, 5, 2.2)):
        b.append(sparkle(sx, sy, s, dl))
    b.append(corners(W, H, GOLD, 18, 12))
    return svg(W, H, "".join(b), "Footer", defs)


# ------------------------------------------------------------------ main -----
if __name__ == "__main__":
    d = fetch_data()
    write("hero.svg", hero(d))
    for fn, num, title, sub in (("h-about.svg", "01", "WHOAMI", "IDENTITY MODULE"),
                                ("h-stack.svg", "02", "ARSENAL", "TECH STACK"),
                                ("h-work.svg", "03", "SELECTED WORK", "FEATURED BUILDS"),
                                ("h-path.svg", "04", "TRAJECTORY", "EDUCATION · EXPERIENCE"),
                                ("h-stats.svg", "05", "TELEMETRY", "LIVE FROM GITHUB API"),
                                ("h-support.svg", "06", "SUPPORT", "BUY ME A COFFEE"),
                                ("h-connect.svg", "07", "UPLINK", "OPEN CHANNELS")):
        write(fn, section(num, title, sub))
    write("trajectory.svg", trajectory())
    write("donate.svg", donate())
    write("about.svg", about())
    write("stack.svg", stack())
    write("stats.svg", stats(d))
    for i, spec in enumerate(FEATURED):
        write(f"card-{i+1}.svg", card(spec, d, i))
    for fn, lab, sub, col in (("btn-web.svg", "PORTFOLIO", "minthep.com", GOLD),
                              ("btn-linkedin.svg", "LINKEDIN", "in/thepmaitan26", CYAN),
                              ("btn-facebook.svg", "FACEBOOK", "thepp.tan", VIO),
                              ("btn-instagram.svg", "INSTAGRAM", "@thep.min11", MAG),
                              ("btn-mail.svg", "EMAIL", "send a signal", GRN)):
        write(fn, button(fn, lab, sub, col))
    write("divider.svg", divider())
    write("footer.svg", footer(d))
