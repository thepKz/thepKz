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
TXT, DIM = "#E9E4F5", "#8A84A3"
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
                "repos": [{k: r.get(k) for k in ("name", "language", "stargazers_count", "fork", "pushed_at")}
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
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GOLD}"/><stop offset=".5" stop-color="{MAG}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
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
<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="url(#edge)" stroke-opacity=".55" stroke-width="1.5"/>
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
def section(num, title, sub):
    W, H = 1000, 64
    body = (f'<rect x="0" y="0" width="6" height="{H}" fill="url(#gold)"/>'
            f'<text x="30" y="40" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{MAG}">{num}</text>'
            f'<text x="78" y="41" font-family="{SANS}" font-weight="700" font-size="26" letter-spacing="6" fill="url(#gold)" filter="url(#glow)">{esc(title)}</text>'
            f'<text x="{W-26}" y="38" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{DIM}">{esc(sub)}</text>'
            f'<rect x="78" y="52" width="60" height="2" fill="{CYAN}"><animate attributeName="width" values="20;220;20" dur="4s" repeatCount="indefinite"/></rect>')
    return svg(W, H, body, f"{num} {title}")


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


def stack():
    W, X0, XMAX, LH = 1000, 200, 970, 46
    b, y = [], 20
    for label, col, items in STACK:
        # lay chips out with wrapping
        x, row, pos = X0, 0, []
        for it in items:
            w = len(it) * 8.6 + 34
            if x + w > XMAX:
                x, row = X0, row + 1
            pos.append((it, x, row, w)); x += w + 12
        rows = row + 1
        b.append(f'<text x="30" y="{y+36}" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{col}">{esc(label)}</text>'
                 f'<line x1="30" y1="{y+46}" x2="170" y2="{y+46}" stroke="{col}" stroke-opacity=".5"/>')
        for i, (it, cx, r, w) in enumerate(pos):
            cy = y + 10 + r * LH
            b.append(f'<g><rect x="{cx:.0f}" y="{cy}" width="{w:.0f}" height="36" rx="18" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".7"/>'
                     f'<circle cx="{cx+16:.0f}" cy="{cy+18}" r="3" fill="{col}"><animate attributeName="opacity" values="1;.25;1" dur="{2+(i%3)*.7:.1f}s" begin="-{i*.4:.1f}s" repeatCount="indefinite"/></circle>'
                     f'<text x="{cx+28:.0f}" y="{cy+23}" font-family="{MONO}" font-size="14" fill="{TXT}">{esc(it)}</text></g>')
        y += 10 + rows * LH + 14
    return svg(W, y + 6, "".join(b), "Tech stack: languages, frameworks, data and cloud, devops and tools")


# ------------------------------------------------------------------ stats ----
def stats(d):
    W, H = 1000, 430
    own = [r for r in d["repos"] if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in own)
    yrs = datetime.date.today().year - int(d["user"]["created_at"][:4])
    tiles = [("REPOSITORIES", d["user"]["public_repos"], GOLD), ("STARS EARNED", stars, MAG),
             ("FOLLOWERS", d["user"]["followers"], CYAN), ("YEARS ON GITHUB", f"{yrs}+", GRN)]
    b = []
    for i, (lab, val, col) in enumerate(tiles):
        x = 30 + (i % 2) * 245; y = 30 + (i // 2) * 120
        b.append(f'<rect x="{x}" y="{y}" width="230" height="104" rx="10" fill="{col}" fill-opacity=".05" stroke="{col}" stroke-opacity=".6"/>'
                 f'<path d="M{x} {y+16} V{y} H{x+16}" fill="none" stroke="{col}" stroke-width="2.5"/>'
                 f'<text x="{x+22}" y="{y+62}" font-family="{SANS}" font-weight="800" font-size="46" fill="{col}" filter="url(#glow)">{val}</text>'
                 f'<text x="{x+22}" y="{y+88}" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{DIM}">{lab}</text>')
    # recent signal
    rx = 540
    b.append(f'<text x="{rx}" y="50" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{GOLD}">RECENT SIGNAL // LAST PUSHES</text>'
             f'<line x1="{rx}" y1="62" x2="{W-30}" y2="62" stroke="{GOLD}" stroke-opacity=".4"/>')
    recent = sorted(own, key=lambda r: r["pushed_at"], reverse=True)[:6]
    for i, r in enumerate(recent):
        y = 92 + i * 36
        col = LANG_COLOR.get(r["language"], "#5B6478")
        b.append(f'<circle cx="{rx+8}" cy="{y-5}" r="5" fill="{col}"/>'
                 f'<text x="{rx+26}" y="{y}" font-family="{MONO}" font-size="15" fill="{TXT}">{esc(r["name"][:26])}</text>'
                 f'<text x="{W-30}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}">{esc(r["language"] or "—")} · {r["pushed_at"][:10]}</text>')
    # languages
    from collections import Counter
    c = Counter(r["language"] for r in own if r["language"])
    tot = sum(c.values())
    b.append(f'<text x="30" y="290" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{GOLD}">LANGUAGE SPECTRUM // BY REPO COUNT</text>')
    x = 30; bw = W - 60
    for lang, n in c.most_common():
        w = bw * n / tot
        col = LANG_COLOR.get(lang, "#5B6478")
        b.append(f'<rect x="{x:.1f}" y="304" width="{max(w-3,2):.1f}" height="16" rx="3" fill="{col}" filter="url(#glow)"/>')
        x += w
    x = 30; y = 354
    for lang, n in c.most_common():
        col = LANG_COLOR.get(lang, "#5B6478")
        lab = f"{lang} {round(100*n/tot)}%"
        if x + len(lab) * 8.4 + 40 > W - 30:
            x = 30; y += 28
        b.append(f'<circle cx="{x+6}" cy="{y-4}" r="5" fill="{col}"/><text x="{x+20}" y="{y}" font-family="{MONO}" font-size="13" fill="{TXT}">{esc(lab)}</text>')
        x += len(lab) * 8.4 + 44
    b.append(f'<text x="{W-30}" y="{H-14}" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{DIM}">SYNCED {d.get("synced","")} · AUTO-UPDATED DAILY</text>')
    return svg(W, H, "".join(b), "GitHub stats for thepKz")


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


def card(spec, d, idx):
    name, tag, desc, tags, col, link, repo = spec
    W, H = 490, 176
    r = next((x for x in d["repos"] if x["name"] == repo), {}) if repo else {}
    b = [f'<rect x="0" y="0" width="{W}" height="4" fill="{col}"><animate attributeName="opacity" values=".4;1;.4" dur="3s" begin="-{idx*.5}s" repeatCount="indefinite"/></rect>',
         f'<text x="26" y="42" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{col}">{idx+1:02d} // {esc(tag)}</text>',
         f'<text x="26" y="76" font-family="{SANS}" font-weight="700" font-size="22" fill="{TXT}">{esc(name)}</text>']
    for i, ln in enumerate(desc):
        b.append(f'<text x="26" y="{102+i*20}" font-family="{SANS}" font-size="14" fill="{DIM}">{esc(ln)}</text>')
    x = 26
    for t in tags:
        w = len(t) * 7.4 + 20
        b.append(f'<rect x="{x}" y="138" width="{w:.0f}" height="22" rx="11" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".6"/>'
                 f'<text x="{x+10}" y="153" font-family="{MONO}" font-size="11" fill="{col}">{esc(t)}</text>')
        x += w + 8
    if r:
        b.append(f'<text x="{W-24}" y="153" text-anchor="end" font-family="{MONO}" font-size="14" fill="{GOLD}">★ {r.get("stargazers_count", 0)}</text>')
    else:
        b.append(f'<text x="{W-24}" y="153" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{DIM}">minthep.com ↗</text>')
    b.append(f'<rect x="-120" y="0" width="90" height="{H}" fill="#fff" opacity="0.06" transform="skewX(-20)"><animate attributeName="x" values="-120;{W+60}" dur="6s" begin="{idx*.8:.1f}s" repeatCount="indefinite"/></rect>')
    b.append(f'<path d="M{W-14} 14 L{W-14} 34 M{W-14} 14 L{W-34} 14" stroke="{col}" stroke-width="2" fill="none"/>')
    return svg(W, H, "".join(b), f"Project: {name}")


# --------------------------------------------------------------- buttons -----
def button(fname, label, sub, col):
    W, H = 188, 54
    b = (f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{col}" fill-opacity=".07" stroke="{col}" stroke-opacity=".8"/>'
         f'<path d="M1 18 V1 H18" fill="none" stroke="{col}" stroke-width="2.5"/><path d="M{W-1} {H-18} V{H-1} H{W-18}" fill="none" stroke="{col}" stroke-width="2.5"/>'
         f'<text x="{W/2}" y="25" text-anchor="middle" font-family="{SANS}" font-weight="700" font-size="15" letter-spacing="3" fill="{col}" filter="url(#glow)">{esc(label)}</text>'
         f'<text x="{W/2}" y="42" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{DIM}">{esc(sub)}</text>'
         f'<rect x="0" y="0" width="30" height="{H}" fill="{col}" opacity="0"><animate attributeName="x" values="-30;{W}" dur="3.5s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;.12;0" dur="3.5s" repeatCount="indefinite"/></rect>')
    return svg(W, H, b, f"{label} link").replace('rx="14"', 'rx="9"')


# ------------------------------------------------------------ divider/foot ---
def divider():
    W, H = 1000, 28
    b = (f'<line x1="40" y1="14" x2="{W-40}" y2="14" stroke="url(#edge)" stroke-opacity=".6"/>'
         f'<path d="M500 4 L510 14 L500 24 L490 14 Z" fill="{BG}" stroke="{GOLD}" stroke-width="1.5"/>'
         f'<circle cx="40" cy="14" r="3" fill="{CYAN}"><animate attributeName="cx" values="40;{W-40};40" dur="6s" repeatCount="indefinite"/></circle>')
    return svg(W, H, b, "divider").replace('stroke="url(#edge)" stroke-opacity=".55" stroke-width="1.5"/>', 'stroke="none"/>')


def footer(d):
    W, H = 1000, 130
    b = [f'<rect width="{W}" height="{H}" fill="url(#panel)"/>']
    for k, (col, amp, dur) in enumerate(((CYAN, 12, 5), (MAG, 9, 7), (GOLD, 6, 9))):
        d1 = "M0 70 " + " ".join(f"Q{x+25} {70-amp} {x+50} 70 T{x+100} 70" for x in range(0, W, 100))
        b.append(f'<path d="{d1}" fill="none" stroke="{col}" stroke-width="1.6" opacity=".7">'
                 f'<animateTransform attributeName="transform" type="translate" values="0 0;-100 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    b.append(f'<text x="500" y="36" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="5" fill="{DIM}">CONNECTION CLOSED  ·  THANKS FOR STOPPING BY</text>')
    b.append(f'<text x="500" y="112" text-anchor="middle" font-family="{SANS}" font-weight="700" font-size="16" letter-spacing="6" fill="url(#gold)">MADE WITH CODE &amp; CAFFEINE  ·  MAI TẤN THÉP  ·  2022—{datetime.date.today().year}</text>')
    b.append(corners(W, H, GOLD, 16, 10))
    return svg(W, H, "".join(b), "Footer")


# ------------------------------------------------------------------ main -----
if __name__ == "__main__":
    d = fetch_data()
    write("hero.svg", hero(d))
    for fn, num, title, sub in (("h-about.svg", "01", "WHOAMI", "IDENTITY MODULE"),
                                ("h-stack.svg", "02", "ARSENAL", "TECH STACK"),
                                ("h-stats.svg", "03", "TELEMETRY", "LIVE FROM GITHUB API"),
                                ("h-work.svg", "04", "SELECTED WORK", "FEATURED BUILDS"),
                                ("h-connect.svg", "05", "UPLINK", "OPEN CHANNELS")):
        write(fn, section(num, title, sub))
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
