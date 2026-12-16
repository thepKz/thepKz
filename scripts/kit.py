"""SVG toolkit: document shell, ambient light + bokeh, travelling border light,
easing pass, bloom filters and a tiny orthographic 3D engine (affine faces driven by CSS matrices)."""
import math, re, random, zlib
from pathlib import Path
from xml.sax.saxutils import escape as esc
from theme import *

ROOT = Path(__file__).resolve().parent.parent
EASE = ".45 0 .55 1"          # one easing curve for every non-linear loop: weighted, never bouncy
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


# ------------------------------------------------------------------ filters ---
FILTERS = f'''
<filter id="glow" x="-30%" y="-60%" width="160%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceGraphic" stdDeviation="2" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="a"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="glow2" x="-40%" y="-80%" width="180%" height="260%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceGraphic" stdDeviation="5" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="14" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="a"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="bloom" x="-30%" y="-60%" width="160%" height="220%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceGraphic" stdDeviation="1.5" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="5" result="b"/><feGaussianBlur in="SourceGraphic" stdDeviation="14" result="c"/><feComponentTransfer in="c" result="c2"><feFuncA type="linear" slope="1.7"/></feComponentTransfer><feMerge><feMergeNode in="c2"/><feMergeNode in="b"/><feMergeNode in="a"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6"/></filter>
'''

GRADS = f'''
<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".5" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_LO}"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".3" stop-color="{GOLD}"/><stop offset=".55" stop-color="{GOLD_LO}"/><stop offset=".8" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD_HI}"/></linearGradient>
<linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
<radialGradient id="ambG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".16"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
<radialGradient id="ambC" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{CYAN}" stop-opacity=".07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="bk" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".95"/><stop offset=".45" stop-color="{GOLD}" stop-opacity=".45"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
'''

BASE_CSS = """
.amb *{transform-box:view-box}
@keyframes drift1{0%{transform:translate(0,0)}100%{transform:translate(70px,34px)}}
@keyframes drift2{0%{transform:translate(0,0)}100%{transform:translate(-60px,-28px)}}
@keyframes bk{0%{transform:translate(0,0) scale(.8);opacity:0}25%{opacity:var(--o)}75%{opacity:var(--o)}100%{transform:translate(var(--dx),-64px) scale(1.15);opacity:0}}
.d1{animation:drift1 24s cubic-bezier(.45,0,.55,1) infinite alternate}
.d2{animation:drift2 30s cubic-bezier(.45,0,.55,1) infinite alternate}
"""


def n(x, p=2):
    s = f"{x:.{p}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ------------------------------------------------------------ ambient layer ---
def ambient(w, h, key, density=1.0):
    r = random.Random(zlib.crc32(key.encode()))
    cnt = max(5, min(18, int(w * h / 38000 * density)))
    out = [f'<g class="amb"><circle class="d1" cx="{w*.16:.0f}" cy="{h*.1:.0f}" r="{max(w,h)*.5:.0f}" fill="url(#ambG)"/>'
           f'<circle class="d2" cx="{w*.88:.0f}" cy="{h*.95:.0f}" r="{max(w,h)*.45:.0f}" fill="url(#ambC)"/>']
    for _ in range(cnt):
        rad = r.choice([3, 4, 5, 7, 9, 12, 16]); o = rad < 9 and r.uniform(.28, .5) or r.uniform(.10, .2)
        out.append(f'<circle cx="{r.uniform(20,w-20):.0f}" cy="{r.uniform(h*.25,h-10):.0f}" r="{rad}" fill="url(#bk)" '
                   f'style="--dx:{r.randint(-26,26)}px;--o:{o:.2f};animation:bk {r.uniform(11,20):.1f}s cubic-bezier(.45,0,.55,1) {-r.uniform(0,18):.1f}s infinite"/>')
    out.append("</g>")
    return "".join(out)


def grain_def():
    p = ROOT / "data" / "grain.png"
    if not p.exists():
        return "", ""
    import base64
    b64 = base64.b64encode(p.read_bytes()).decode()
    return (f'<pattern id="grain" width="96" height="96" patternUnits="userSpaceOnUse"><image href="data:image/png;base64,{b64}" width="96" height="96"/></pattern>', "grain")


# ------------------------------------------------------------- easing pass ----
_ANIM = re.compile(r'<(animate|animateTransform)\b([^>]*?)/>')


def ease_pass(s):
    def fix(m):
        attrs = m.group(2)
        if any(k in attrs for k in ("calcMode", "keyTimes", "data-lin", 'type="rotate"', "stroke-dashoffset", " from=")):
            return m.group(0).replace(" data-lin=\"1\"", "")
        vm = re.search(r'values="([^"]*)"', attrs)
        if not vm:
            return m.group(0)
        k = len(vm.group(1).split(";"))
        if k < 2:
            return m.group(0)
        kt = ";".join(n(i / (k - 1), 4) for i in range(k)); ks = ";".join([EASE] * (k - 1))
        return f'<{m.group(1)}{attrs} calcMode="spline" keyTimes="{kt}" keySplines="{ks}"/>'
    return _ANIM.sub(fix, s).replace(' data-lin="1"', "")


# ---------------------------------------------------------------- document ----
def svg(w, h, body, title, extra_defs="", frame=True, amb=True, css="", grain=False, key=None):
    pat, _ = grain_def() if grain else ("", "")
    ambient_layer = ambient(w, h, key or title) if amb else ""
    border = ""
    if frame:
        dur = (2 * (w + h)) / 95
        border = (f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="url(#edge)" stroke-opacity=".9" stroke-width="1.6"/>'
                  f'<rect x="5" y="5" width="{w-10}" height="{h-10}" rx="10" fill="none" stroke="{GOLD}" stroke-opacity=".2"/>'
                  f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="{GOLD_HI}" stroke-opacity=".16" stroke-width="7" pathLength="100" stroke-dasharray="13 87" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="0;-100" dur="{dur:.0f}s" repeatCount="indefinite"/></rect>'
                  f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="#fff" stroke-opacity=".95" stroke-width="1.8" pathLength="100" stroke-dasharray="7 93" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="0;-100" dur="{dur:.0f}s" repeatCount="indefinite"/></rect>')
    grain_rect = f'<rect width="{w}" height="{h}" fill="url(#grain)" opacity=".07"/>' if pat else ""
    out = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>
{GRADS}{FILTERS}
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".03"/></pattern>
<clipPath id="round"><rect width="{w}" height="{h}" rx="14"/></clipPath>
{pat}{extra_defs}
<style>{BASE_CSS}{css}{REDUCED}</style>
</defs>
<g clip-path="url(#round)">
<rect width="{w}" height="{h}" fill="url(#panel)"/>
{ambient_layer}{body}{grain_rect}
<rect width="{w}" height="{h}" fill="url(#scan)"/>
</g>
{border}
</svg>
'''
    return ease_pass(out)


def corners(w, h, c=GOLD, s=22, m=14):
    p = []
    for x, y, dx, dy in ((m, m, 1, 1), (w-m, m, -1, 1), (m, h-m, 1, -1), (w-m, h-m, -1, -1)):
        p.append(f'<path d="M{x} {y+dy*s} V{y} H{x+dx*s}" fill="none" stroke="{c}" stroke-width="2" opacity=".9"/>')
    return "".join(p)


def coin(cx, cy, r, delay=0.0, flip=True, dur=5.0):
    k = r * .34
    flip_anim = (f'<animateTransform attributeName="transform" type="scale" values="1 1;.12 1;1 1;1 1" keyTimes="0;.18;.36;1" calcMode="spline" keySplines="{EASE};{EASE};0 0 1 1" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>' if flip else "")
    return (f'<g transform="translate({cx} {cy})"><animateTransform attributeName="transform" additive="sum" type="translate" values="0 0;0 -9;0 0" dur="{dur+1.5}s" begin="-{delay}s" repeatCount="indefinite"/>'
            f'<g>{flip_anim}<circle r="{r}" fill="url(#gold)" stroke="{GOLD_HI}" stroke-width="1.2"/><circle r="{r*.82:.1f}" fill="none" stroke="{GOLD_LO}" stroke-width="1.2"/>'
            f'<rect x="{-k:.1f}" y="{-k:.1f}" width="{2*k:.1f}" height="{2*k:.1f}" fill="{BG}" stroke="{GOLD_LO}" stroke-width="1"/>'
            f'<path d="M{-r*.55:.1f} {-r*.55:.1f} A{r*.8:.1f} {r*.8:.1f} 0 0 1 {r*.2:.1f} {-r*.78:.1f}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.4"/></g></g>')


def sparkle(x, y, s=7, delay=0.0, col=GOLD_HI):
    return (f'<path d="M{x} {y-s} L{x+s*.25} {y-s*.25} L{x+s} {y} L{x+s*.25} {y+s*.25} L{x} {y+s} L{x-s*.25} {y+s*.25} L{x-s} {y} L{x-s*.25} {y-s*.25} Z" fill="{col}" opacity="0">'
            f'<animate attributeName="opacity" values="0;1;0" dur="3.2s" begin="{delay}s" repeatCount="indefinite"/></path>')


# ================================================================ 3D engine ===
def rx(v, a):
    x, y, z = v; c, s = math.cos(a), math.sin(a)
    return (x, y * c - z * s, y * s + z * c)


def ry(v, a):
    x, y, z = v; c, s = math.cos(a), math.sin(a)
    return (x * c + z * s, y, -x * s + z * c)


def dot(a, b): return sum(p * q for p, q in zip(a, b))
def norm(v):
    m = math.sqrt(dot(v, v)) or 1
    return tuple(c / m for c in v)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))


class View:
    """Orthographic camera with a soft per-object perspective scale (keeps every face affine)."""
    def __init__(self, cx, cy, D=1100): self.cx, self.cy, self.D = cx, cy, D

    def face(self, O, u, v, R):
        Or, ur, vr = R(O), R(u), R(v)
        s = self.D / (self.D - Or[2])
        nz = R(tuple(a for a in (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])))
        return dict(a=ur[0]*s, b=ur[1]*s, c=vr[0]*s, d=vr[1]*s, e=self.cx+Or[0]*s, f=self.cy+Or[1]*s, z=Or[2], s=s, nrm=nz)


def matrix(fc, translate=True):
    e, f = (fc["e"], fc["f"]) if translate else (0, 0)
    return f'matrix({n(fc["a"],3)},{n(fc["b"],3)},{n(fc["c"],3)},{n(fc["d"],3)},{n(e,1)},{n(f,1)})'


def keyframes(name, props):
    """props: list (one entry per frame) of css declaration strings.  Returns (keyframes, first-frame base)."""
    N = len(props)
    body = "".join(f"{n(100*i/N,3)}%{{{p}}}" for i, p in enumerate(props)) + f"100%{{{props[0]}}}"
    return f"@keyframes {name}{{{body}}}", props[0]


def cls(name, kf_names, dur, base="", extra=""):
    anims = ",".join(f"{k} {dur}s linear infinite" for k in kf_names)
    return f".{name}{{transform-box:view-box;transform-origin:0 0;{base};animation:{anims};{extra}}}"


def unwrap(angles):
    out, prev, off = [], None, 0.0
    for a in angles:
        if prev is not None:
            d = a - prev
            while d > math.pi: off -= 2*math.pi; d -= 2*math.pi
            while d < -math.pi: off += 2*math.pi; d += 2*math.pi
        out.append(a + off); prev = a
    return out


def gyro_ring(uid, view, Rr, tilt, k, pitch, N, T, front_col, back_col, width, beads=(0.0,)):
    """A ring in true 3D: plane tilted by `tilt`, precessing k turns per cycle, seen from `pitch`.
    The half nearer the camera is drawn in front of the object, the far half behind (two dash-clipped copies)."""
    kfs, back, front = [], [], []
    mats, offs, bead_rows = [], [], {bi: [] for bi in range(len(beads))}
    tcs = []
    for i in range(N):
        psi = 2*math.pi*k*i/N
        R = lambda p: rx(ry(rx(p, tilt), psi), pitch)
        fc = view.face((0, 0, 0), (1, 0, 0), (0, 1, 0), R)
        mats.append(f'transform:{matrix(fc)}')
        uz = R((1, 0, 0))[2]; vz = R((0, 1, 0))[2]
        tcs.append(math.atan2(vz, uz))
        for bi, b0 in enumerate(beads):
            t = b0 + 2*math.pi*(3 if k >= 0 else -3)*i/N * (1 if bi % 2 == 0 else -1)
            P = R((Rr*math.cos(t), Rr*math.sin(t), 0)); s = view.D/(view.D-P[2])
            depth = clamp((P[2]+Rr)/(2*Rr)); op = .35 + .65*depth
            fr = clamp((P[2]+10)/20)
            bead_rows[bi].append((P[0]*s+view.cx, P[1]*s+view.cy, .7+.55*depth, op*fr, op*(1-fr)))
    tcs = unwrap(tcs)
    C = 2*math.pi*Rr
    offs_front = [f"stroke-dashoffset:{n(-((tc-math.pi/2)*Rr),1)}" for tc in tcs]
    offs_back = [f"stroke-dashoffset:{n(-((tc+math.pi/2)*Rr),1)}" for tc in tcs]
    css = []
    k1, b1 = keyframes(f"{uid}m", mats); css.append(k1)
    k2, b2 = keyframes(f"{uid}f", offs_front); css.append(k2)
    k3, b3 = keyframes(f"{uid}b", offs_back); css.append(k3)
    css.append(cls(f"{uid}M", [f"{uid}m"], T, b1))
    dash = f"stroke-dasharray:{n(math.pi*Rr,1)} {n(math.pi*Rr,1)}"
    css.append(f".{uid}F{{{b2};{dash};animation:{uid}f {T}s linear infinite}}.{uid}B{{{b3};{dash};animation:{uid}b {T}s linear infinite}}")
    sh = lambda col, op, c: f'<circle r="{Rr}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{width}" class="{uid}{c}"/>'
    back_el = f'<g class="{uid}M">{sh(back_col, .42, "B")}</g>'
    front_el = f'<g class="{uid}M">{sh(front_col, .95, "F")}</g>'
    bead_back, bead_front = [], []
    for bi, rows in bead_rows.items():
        tf = [f"transform:translate({n(x,1)}px,{n(y,1)}px) scale({n(sc,2)});opacity:{n(of,2)}" for x, y, sc, of, ob in rows]
        tb = [f"transform:translate({n(x,1)}px,{n(y,1)}px) scale({n(sc,2)});opacity:{n(ob,2)}" for x, y, sc, of, ob in rows]
        kf1, bs1 = keyframes(f"{uid}bf{bi}", tf); kf2, bs2 = keyframes(f"{uid}bb{bi}", tb)
        css += [kf1, kf2, cls(f"{uid}bf{bi}", [f"{uid}bf{bi}"], T, bs1), cls(f"{uid}bb{bi}", [f"{uid}bb{bi}"], T, bs2)]
        bead = (f'<circle r="11" fill="url(#bk)"/><circle r="2.4" fill="{GOLD_HI}"/>')
        bead_front.append(f'<g class="{uid}bf{bi}">{bead}</g>'); bead_back.append(f'<g class="{uid}bb{bi}">{bead}</g>')
    return "".join(css), back_el + "".join(bead_back), front_el + "".join(bead_front)
