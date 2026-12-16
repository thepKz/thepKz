"""Hero: a real rotating gold medallion (affine 3D), gyroscopic rings, parallax city, god-rays, bloom."""
import random
from kit import *


def hero(d):
    rnd = random.Random(23)
    W, H = 1000, 470
    CX, CY = 765, 214
    N, T = 72, 36                    # frames per cycle / seconds per cycle (coin turns twice per cycle)
    RAD, THICK, LAY = 84, 18, 9
    n_repos = d["user"]["public_repos"]
    stars = sum(r["stargazers_count"] for r in d["repos"] if not r["fork"])
    view = View(CX, CY)
    Lv = norm((-.4, -.55, .73)); Hv = norm(tuple(a + b for a, b in zip(Lv, (0, 0, 1))))
    css, defs, body = [], [], []

    # ---------------------------------------------------------------- coin frames
    rows = {k: [] for k in ("root", "axis", "dm", "dmB", "visF", "visB", "shF", "shB", "spF", "spB", "chA", "chB", "flare")}
    for i in range(N):
        yaw = 4 * math.pi * i / N
        pitch = -(0.20 + 0.05 * math.sin(6 * math.pi * i / N))
        R = lambda p: rx(ry(p, yaw), pitch)
        F = view.face((0, 0, THICK / 2), (1, 0, 0), (0, 1, 0), R)
        B = view.face((0, 0, -THICK / 2), (-1, 0, 0), (0, 1, 0), R)
        step = R((0, 0, -THICK / LAY)); s = F["s"]
        nzF = F["nrm"][2]
        rows["root"].append(f"transform:translate({n(F['e'],1)}px,{n(F['f'],1)}px)")
        rows["axis"].append(f"transform:translate(calc(var(--k)*{n(step[0]*s,3)}px),calc(var(--k)*{n(step[1]*s,3)}px))")
        rows["dm"].append(f"transform:{matrix(F, False)}")
        rows["dmB"].append(f"transform:{matrix(B, False)}")
        rows["visF"].append(f"opacity:{n(clamp((nzF+.03)/.08),2)}")
        rows["visB"].append(f"opacity:{n(clamp((-nzF+.03)/.08),2)}")
        rows["chA"].append(f"opacity:{1 if nzF >= 0 else 0}")
        rows["chB"].append(f"opacity:{0 if nzF >= 0 else 1}")
        nF, nB = R((0, 0, 1)), R((0, 0, -1))
        rows["shF"].append(f"opacity:{n(.62*(1-clamp(dot(nF,Lv))),2)}")
        rows["shB"].append(f"opacity:{n(.62*(1-clamp(dot(nB,Lv))),2)}")
        hF, hB = max(0, dot(nF, Hv)), max(0, dot(nB, Hv))
        rows["spF"].append(f"transform:translate({n(-RAD*1.25*math.sin(yaw),1)}px,0) skewX(-18deg);opacity:{n(.8*hF**14,2)}")
        rows["spB"].append(f"transform:translate({n(RAD*1.25*math.sin(yaw),1)}px,0) skewX(-18deg);opacity:{n(.8*hB**14,2)}")
        rows["flare"].append(f"opacity:{n(clamp(max(hF, hB)**70*1.4),2)}")
    for k, v in rows.items():
        kf, base = keyframes(f"c_{k}", v); css.append(kf); rows[k] = base
    css.append(f".root{{transform-box:view-box;transform-origin:0 0;{rows['root']};animation:c_root {T}s linear infinite}}")
    css.append(f".ax{{transform-box:view-box;transform-origin:0 0;{rows['axis']};animation:c_axis {T}s linear infinite}}")
    css.append(f".dm{{transform-box:view-box;transform-origin:0 0;{rows['dm']};animation:c_dm {T}s linear infinite}}")
    css.append(f".dmB{{transform-box:view-box;transform-origin:0 0;{rows['dmB']};animation:c_dmB {T}s linear infinite}}")
    css.append(f".capF{{transform-box:view-box;transform-origin:0 0;{rows['dm']};{rows['visF']};animation:c_dm {T}s linear infinite,c_visF {T}s linear infinite}}")
    css.append(f".capB{{transform-box:view-box;transform-origin:0 0;{rows['dmB']};{rows['visB']};animation:c_dmB {T}s linear infinite,c_visB {T}s linear infinite}}")
    for nm in ("chA", "chB", "flare"):
        css.append(f".{nm}{{{rows[nm]};animation:c_{nm} {T}s linear infinite}}")
    for nm in ("shF", "shB"):
        css.append(f".{nm}{{{rows[nm]};animation:c_{nm} {T}s linear infinite}}")
    for nm in ("spF", "spB"):
        css.append(f".{nm}{{transform-box:view-box;{rows[nm]};animation:c_{nm} {T}s linear infinite}}")

    # --------------------------------------------------------------- coin artwork
    ticks = 60; rt = RAD - 17; tc = 2 * math.pi * rt
    defs.append(
        f'<radialGradient id="coinG" cx=".34" cy=".28" r=".85"><stop offset="0" stop-color="{GOLD_HI}"/><stop offset=".42" stop-color="{GOLD}"/><stop offset="1" stop-color="#7a5518"/></radialGradient>'
        f'<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".34"/><stop offset=".55" stop-color="{GOLD}" stop-opacity=".08"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="band" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="flr" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="{GOLD_HI}" stop-opacity=".8"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="capClip"><circle r="{RAD}"/></clipPath>'
        f'<path id="arc" d="M-62 0 A62 62 0 1 1 62 0 A62 62 0 1 1 -62 0"/>')
    hexp = lambda r: " ".join(f"{r*math.cos(math.radians(60*k-90)):.1f},{r*math.sin(math.radians(60*k-90)):.1f}" for k in range(6))
    rim = (f'<circle r="{RAD}" fill="url(#coinG)"/><circle r="{RAD-3}" fill="none" stroke="#5b3d10" stroke-opacity=".65" stroke-width="1.5"/>'
           f'<circle r="{RAD-10}" fill="none" stroke="{GOLD_HI}" stroke-opacity=".55"/>'
           f'<circle r="{rt}" fill="none" stroke="#7a5518" stroke-width="6" stroke-dasharray="1.5 {tc/ticks-1.5:.2f}" stroke-opacity=".8"/>')
    front = (rim + f'<polygon points="{hexp(46)}" fill="#14101c" stroke="{GOLD_HI}" stroke-width="2.2"/><polygon points="{hexp(37)}" fill="none" stroke="{GOLD}" stroke-opacity=".5"/>'
             f'<text y="21" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="60" fill="{CREAM}">T</text>')
    back = (rim + f'<circle r="46" fill="none" stroke="#5b3d10" stroke-opacity=".7"/>'
            f'<text font-family="{SANS}" font-weight="700" font-size="10.5" letter-spacing="2.4" fill="#3a2608"><textPath href="#arc">AN KHANG · THỊNH VƯỢNG · PHÚ QUÝ · AN KHANG · THỊNH VƯỢNG · PHÚ QUÝ ·</textPath></text>'
            f'<rect x="-15" y="-15" width="30" height="30" fill="#14101c" stroke="#5b3d10" stroke-width="2"/><rect x="-15" y="-15" width="30" height="30" fill="none" stroke="{GOLD_HI}" stroke-opacity=".4" transform="scale(.8)"/>')
    sp = lambda c: f'<g clip-path="url(#capClip)"><rect class="{c}" x="-15" y="{-RAD-14}" width="30" height="{2*RAD+28}" fill="url(#band)"/></g>'
    capF = f'<g class="capF">{front}<circle r="{RAD}" fill="#000" class="shF"/>{sp("spF")}</g>'
    capB = f'<g class="capB">{back}<circle r="{RAD}" fill="#000" class="shB"/>{sp("spB")}</g>'
    edge = lambda k: f'<g class="ax" style="--k:{k}"><circle class="dm" r="{RAD}" fill="{"#C9953A" if k%2 else "#8f6620"}" stroke="{"#E3B964" if k%2 else "#6b4a14"}" stroke-width="1.4" vector-effect="non-scaling-stroke"/></g>'
    chainA = "".join(edge(k) for k in range(LAY - 1, -1, -1)) + f'<g class="ax" style="--k:0">{capF}</g>'
    chainB = "".join(edge(k) for k in range(0, LAY)) + f'<g class="ax" style="--k:{LAY}">{capB}</g>'
    coin_svg = f'<g class="root"><g class="chA">{chainA}</g><g class="chB">{chainB}</g></g>'

    # rings (3D gyroscope)
    pitch_r = -0.2
    c1, b1, f1 = gyro_ring("rA", view, 118, 1.20, 1, pitch_r, N, T, GOLD_HI, GOLD, 1.5, (0.0, math.pi))
    c2, b2, f2 = gyro_ring("rB", view, 144, 0.75, -1, pitch_r, N, T, CYAN, CYAN, 1.2, (0.0,))
    c3, b3, f3 = gyro_ring("rC", view, 170, 1.50, 2, pitch_r, N, T, GOLD, GOLD, 1.1, (math.pi / 2,))
    css += [c1, c2, c3]

    # ---------------------------------------------------------------- scene ----
    defs.append(
        f'<radialGradient id="vig" cx=".74" cy=".42" r=".8"><stop offset="0" stop-color="#241a2c"/><stop offset=".5" stop-color="#0d0912"/><stop offset="1" stop-color="#050408"/></radialGradient>'
        f'<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".34"/><stop offset=".7" stop-color="{GOLD}" stop-opacity=".05"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="fadeL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#07050b"/><stop offset="1" stop-color="#07050b" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fadeR" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#07050b"/><stop offset="1" stop-color="#07050b" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="520" y2="0"><stop offset="0" stop-color="{CREAM}"/><stop offset=".38" stop-color="{CREAM}"/><stop offset=".5" stop-color="#FFE9A8"/><stop offset=".62" stop-color="{CREAM}"/><stop offset="1" stop-color="{CREAM}"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" values="-640 0;640 0" dur="7s" begin="1.6s" repeatCount="indefinite"/></linearGradient>'
        f'<linearGradient id="ext" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f6620"/><stop offset="1" stop-color="#3a2608"/></linearGradient>')
    css.append("""
@keyframes pan1{0%{transform:translateX(-5px)}100%{transform:translateX(5px)}}
@keyframes pan2{0%{transform:translateX(-10px)}100%{transform:translateX(10px)}}
@keyframes pan3{0%{transform:translateX(-17px)}100%{transform:translateX(17px)}}
@keyframes sway{0%{transform:rotate(-2.4deg)}100%{transform:rotate(2.4deg)}}
@keyframes floatY{0%{transform:translateY(5px)}100%{transform:translateY(-6px)}}
@keyframes shadow{0%{transform:scale(.94,.94);opacity:.8}100%{transform:scale(1.06,1.06);opacity:.5}}
@keyframes mote{0%{transform:translate(0,0);opacity:0}20%{opacity:var(--o)}80%{opacity:var(--o)}100%{transform:translate(var(--dx),-110px);opacity:0}}
.pan1,.pan2,.pan3,.ray,.stage,.shadow{transform-box:view-box}
.pan1{animation:pan1 19s cubic-bezier(.45,0,.55,1) infinite alternate}
.pan2{animation:pan2 19s cubic-bezier(.45,0,.55,1) infinite alternate}
.pan3{animation:pan3 19s cubic-bezier(.45,0,.55,1) infinite alternate}
.ray{transform-origin:765px -12px;animation:sway 13s cubic-bezier(.45,0,.55,1) infinite alternate}
.stage{animation:floatY 6.5s cubic-bezier(.45,0,.55,1) infinite alternate}
.shadow{transform-origin:765px 372px;animation:shadow 6.5s cubic-bezier(.45,0,.55,1) infinite alternate}
""")
    body.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    body.append(ambient(W, H, "hero", .9))
    # god rays
    for i, (spread, dur, dl) in enumerate(((22, 13, 0), (44, 17, -4), (70, 21, -9))):
        body.append(f'<polygon class="ray" style="animation-duration:{dur}s;animation-delay:{dl}s" points="{CX-8},-12 {CX+8},-12 {CX+spread*3.6:.0f},408 {CX-spread*3.6:.0f},408" fill="url(#ray)" opacity="{.9-i*.22:.2f}"><animate attributeName="opacity" values="{.9-i*.22:.2f};{1-i*.2:.2f};{.9-i*.22:.2f}" dur="{7+i*2}s" repeatCount="indefinite"/></polygon>')

    # skylines (parallax: far / mid / near)
    def skyline(base, hmin, hmax, fill, seed, left_cap=None, win=0, a=-34, b=1034):
        r2 = random.Random(seed); x, out = a, []
        while x < b:
            bw = r2.randint(24, 58); bh = r2.randint(hmin, hmax)
            if left_cap and x < 560: bh = min(bh, left_cap)
            out.append(f'<rect x="{x}" y="{base-bh}" width="{bw-2}" height="{bh}" fill="{fill}"/>')
            for _ in range(r2.randint(0, win)):
                c = r2.choice([GOLD, GOLD, CYAN, MAG])
                out.append(f'<rect x="{x+r2.randint(3,max(4,bw-8))}" y="{base-r2.randint(5,max(6,bh-3))}" width="2" height="2" fill="{c}"><animate attributeName="opacity" values=".85;.12;.85" dur="{r2.uniform(3,8):.1f}s" begin="-{r2.uniform(0,7):.1f}s" repeatCount="indefinite"/></rect>')
            x += bw
        return "".join(out)
    body.append(f'<g class="pan1" opacity=".75">{skyline(408, 70, 170, "#150f26", 5, win=1)}</g>')
    body.append(f'<g class="pan2" opacity=".95">{skyline(408, 36, 105, "#0d0919", 12, left_cap=44, win=2)}</g>')
    body.append(f'<g class="pan3">{skyline(408, 14, 70, "#07050b", 9, left_cap=30, win=3)}'
                f'<text x="872" y="378" font-family="{SANS}" font-weight="800" font-size="11" letter-spacing="3" fill="{CYAN}" filter="url(#glow)">HÀ NỘI<animate attributeName="opacity" calcMode="discrete" values="1;1;.15;1;.4;1;1" keyTimes="0;.5;.52;.55;.58;.6;1" dur="7s" repeatCount="indefinite"/></text></g>')

    # stage floor
    body.append(f'<ellipse cx="{CX}" cy="372" rx="230" ry="30" fill="url(#floor)"/>')
    for i, (rxx, ryy) in enumerate(((84, 11), (146, 19), (208, 27))):
        body.append(f'<ellipse cx="{CX}" cy="372" rx="{rxx}" ry="{ryy}" fill="none" stroke="{CYAN if i==1 else GOLD}" stroke-opacity=".5"><animate attributeName="stroke-opacity" values=".05;.7;.05" dur="5s" begin="{i*1.1}s" repeatCount="indefinite"/></ellipse>')
    body.append("".join(f'<line x1="{CX+i*15}" y1="346" x2="{CX+i*46}" y2="404" stroke="{CYAN}" stroke-opacity=".2"/>' for i in range(-9, 10)))
    body.append(f'<ellipse class="shadow" cx="{CX}" cy="372" rx="92" ry="12" fill="#000" opacity=".6"/>')

    # rain: two depth layers
    for far, cnt, (lmin, lmax), (dmin, dmax), op in ((True, 30, (8, 14), (2.4, 3.8), (.08, .16)), (False, 16, (18, 30), (1.1, 1.8), (.14, .26))):
        for _ in range(cnt):
            x = rnd.uniform(0, W + 60); dur = rnd.uniform(dmin, dmax)
            body.append(f'<line x2="-{3 if far else 5}" y2="{rnd.randint(lmin,lmax)}" stroke="{CYAN}" stroke-opacity="{rnd.uniform(*op):.2f}" stroke-width="{.8 if far else 1.2}">'
                        f'<animateTransform attributeName="transform" type="translate" values="{x:.0f} -34;{x-80:.0f} {H+24}" dur="{dur:.1f}s" begin="-{rnd.uniform(0,4):.1f}s" repeatCount="indefinite" data-lin="1"/></line>')

    # centrepiece
    body.append(f'<circle cx="{CX}" cy="{CY}" r="210" fill="url(#halo)"><animate attributeName="opacity" values=".7;1;.7" dur="7s" repeatCount="indefinite"/></circle>')
    body.append(f'<g class="stage">{b1}{b2}{b3}{coin_svg}{f1}{f2}{f3}'
                f'<g class="flare" style="transform:translate({CX}px,{CY}px)"><ellipse rx="240" ry="3.5" fill="url(#flr)"/><ellipse rx="3.5" ry="62" fill="url(#flr)"/><circle r="34" fill="url(#flr)" opacity=".7"/></g></g>')
    # rising dust around the stage
    for _ in range(20):
        x = CX + rnd.uniform(-210, 210); y = rnd.uniform(250, 390); r_ = rnd.choice([1, 1.3, 1.7, 2.2])
        body.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r_}" fill="{GOLD_HI}" style="--dx:{rnd.randint(-20,20)}px;--o:{rnd.uniform(.5,.95):.2f};animation:mote {rnd.uniform(6,12):.1f}s cubic-bezier(.45,0,.55,1) {-rnd.uniform(0,10):.1f}s infinite"/>')

    # ------------------------------------------------------------- type block --
    NM = [("MAI TẤN", 146, .15), ("THÉP", 226, .45)]
    nattr = f'font-family="{SANS}" font-weight="800" font-size="84" letter-spacing="2"'
    face_g = []
    for ln, y, dl in NM:
        cid = f"rv{int(dl*100)}"
        defs.append(f'<clipPath id="{cid}"><rect x="30" y="{y-88}" width="0" height="130"><animate attributeName="width" values="0;560" dur="1.2s" begin="{dl}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect></clipPath>')
        ext = "".join(f'<text x="{56+i*.8:.1f}" y="{y+i*1.1:.1f}" {nattr} fill="url(#ext)">{ln}</text>' for i in range(7, 0, -1))
        chroma = "".join(f'<text x="56" y="{y}" {nattr} fill="{c}" opacity=".34" style="mix-blend-mode:screen"><animateTransform attributeName="transform" type="translate" calcMode="discrete" values="0 0;0 0;{dx} 0;{-dx*.7:.1f} 0;0 0;0 0" keyTimes="0;.9;.915;.93;.945;1" dur="7s" begin="2s" repeatCount="indefinite"/>{ln}</text>' for c, dx in ((CYAN, 6), (MAG, -6)))
        face_g.append(f'<g clip-path="url(#{cid})">{ext}{chroma}<text x="56" y="{y}" {nattr} fill="url(#nm)">{ln}</text></g>')
    body.append(f'<g filter="url(#bloom)">{"".join(face_g)}</g>')
    body.append(f'<text x="58" y="268" font-family="{SANS}" font-weight="300" font-size="19" letter-spacing="5" fill="{GOLD}">FULL-STACK SOFTWARE ENGINEER</text>'
                f'<line x1="58" y1="282" x2="330" y2="282" stroke="{GOLD}" stroke-opacity=".5"/><rect x="58" y="281" width="40" height="2" fill="{GOLD_HI}"><animate attributeName="x" values="58;290;58" dur="6s" repeatCount="indefinite"/></rect>')
    phrases = ["> from requirements to production_", "> maps · 3D digital twins · AI agents_", "> react · nestjs · flutter · postgis_"]
    for i, ph in enumerate(phrases):
        cw = len(ph) * 9.9; cid = f"tp{i}"
        defs.append(f'<clipPath id="{cid}"><rect x="58" y="298" height="24" width="0"><animate attributeName="width" values="0;{cw:.0f};{cw:.0f};0;0" keyTimes="0;.15;.30;.31;1" dur="15s" begin="{i*5+1.2}s" repeatCount="indefinite"/></rect></clipPath>')
        body.append(f'<text x="58" y="316" font-family="{MONO}" font-size="16" fill="{CREAM}" clip-path="url(#{cid})" xml:space="preserve">{esc(ph)}</text>')
    body.append(f'<g font-family="{MONO}" font-size="11" letter-spacing="2">'
                f'<rect x="58" y="332" width="188" height="26" rx="13" fill="{GRN}" fill-opacity=".07" stroke="{GRN}" stroke-opacity=".6"/>'
                f'<circle cx="75" cy="345" r="3.5" fill="{GRN}"><animate attributeName="opacity" values="1;.2;1" dur="2s" repeatCount="indefinite"/></circle><text x="88" y="349" fill="{GRN}">OPEN TO WORK</text>'
                f'<rect x="256" y="332" width="170" height="26" rx="13" fill="none" stroke="{GOLD}" stroke-opacity=".5"/><text x="271" y="349" fill="{GOLD}">HÀ NỘI · REMOTE</text></g>')

    # rails
    body.append(f'<g font-family="{MONO}" font-size="11" letter-spacing="3" fill="{WARM}">'
                f'<circle cx="38" cy="31" r="3" fill="{GRN}"><animate attributeName="opacity" values="1;.25;1" dur="2.6s" repeatCount="indefinite"/></circle>'
                f'<text x="50" y="35">MINTHEP // PORTFOLIO</text><text x="{W-38}" y="35" text-anchor="end">UID 107271915 · 2022—2026 · {n_repos} REPOS · {stars} ★</text></g>'
                f'<line x1="38" y1="48" x2="{W-38}" y2="48" stroke="{GOLD}" stroke-opacity=".3"/>')
    S = "TYPESCRIPT  //  REACT  //  NEXT.JS  //  NESTJS  //  SPRING BOOT  //  FLUTTER  //  POSTGIS  //  THREE.JS  //  DOCKER  //  " * 2; wt = len(S) * 10.2
    body.append(f'<line x1="38" y1="412" x2="{W-38}" y2="412" stroke="{GOLD}" stroke-opacity=".3"/>'
                f'<g font-family="{MONO}" font-size="12" letter-spacing="3" fill="{WARM}"><g><animateTransform attributeName="transform" type="translate" values="0 0;-{wt:.0f} 0" dur="52s" repeatCount="indefinite" data-lin="1"/>'
                f'<text x="38" y="440" textLength="{wt:.0f}" lengthAdjust="spacing" xml:space="preserve">{S}</text><text x="{38+wt:.0f}" y="440" textLength="{wt:.0f}" lengthAdjust="spacing" xml:space="preserve">{S}</text></g></g>'
                f'<rect x="0" y="416" width="90" height="40" fill="url(#fadeL)"/><rect x="{W-90}" y="416" width="90" height="40" fill="url(#fadeR)"/>')
    defs.append(f'<linearGradient id="sw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".07"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    body.append(f'<rect y="-90" width="{W}" height="90" fill="url(#sw)"><animate attributeName="y" values="-90;{H}" dur="10s" repeatCount="indefinite" data-lin="1"/></rect>')
    body.append(corners(W, H, GOLD, 18, 12))
    return svg(W, H, "".join(body), "Mai Tan Thep — Full-stack software engineer", "".join(defs), amb=False, css="".join(css), grain=True)
