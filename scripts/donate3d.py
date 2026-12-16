"""Donate plaque: a thick gold slab that really turns (±15°) so the VietQR stays scannable."""
import base64, textwrap, random
from kit import *


def donate():
    W, H = 1000, 540
    CX, CY = 745, 262
    N, T, LAY, THICK = 72, 36, 24, 34
    BW, BH, RX = 328, 346, 26
    view = View(CX, CY)
    Lv = norm((-.4, -.55, .73)); Hv = norm(tuple(a + b for a, b in zip(Lv, (0, 0, 1))))
    rows = {k: [] for k in ("root", "axis", "dm", "sh", "sp")}
    for i in range(N):
        yaw = math.radians(15) * math.sin(2 * math.pi * 3 * i / N)
        pitch = -(math.radians(8) + math.radians(2.5) * math.sin(2 * math.pi * 6 * i / N))
        R = lambda p: rx(ry(p, yaw), pitch)
        F = view.face((0, 0, THICK / 2), (1, 0, 0), (0, 1, 0), R)
        step = R((0, 0, -THICK / LAY)); s = F["s"]
        rows["root"].append(f"transform:translate({n(F['e'],1)}px,{n(F['f'],1)}px)")
        rows["axis"].append(f"transform:translate(calc(var(--k)*{n(step[0]*s,3)}px),calc(var(--k)*{n(step[1]*s,3)}px))")
        rows["dm"].append(f"transform:{matrix(F, False)}")
        nF = R((0, 0, 1))
        rows["sh"].append(f"opacity:{n(.5*(1-clamp(dot(nF,Lv))),2)}")
        rows["sp"].append(f"transform:translate({n(-150*math.sin(yaw)*4.2,1)}px,0) skewX(-18deg);opacity:{n(.85*max(0,dot(nF,Hv))**10,2)}")
    css = []
    for k in rows:
        kf, base = keyframes(f"s_{k}", rows[k]); css.append(kf); rows[k] = base
    tb = "transform-box:view-box;transform-origin:0 0"
    css.append(f".sroot{{{tb};{rows['root']};animation:s_root {T}s linear infinite}}")
    css.append(f".sax{{{tb};{rows['axis']};animation:s_axis {T}s linear infinite}}")
    css.append(f".sdm{{{tb};{rows['dm']};animation:s_dm {T}s linear infinite}}")
    css.append(f".ssh{{{rows['sh']};animation:s_sh {T}s linear infinite}}")
    css.append(f".ssp{{{tb};{rows['sp']};animation:s_sp {T}s linear infinite}}")
    css.append("@keyframes sfloat{0%{transform:translateY(6px)}100%{transform:translateY(-7px)}}.sfloat{transform-box:view-box;animation:sfloat 6s cubic-bezier(.45,0,.55,1) infinite alternate}")
    css.append("@keyframes ssh2{0%{transform:scale(.95);opacity:.8}100%{transform:scale(1.05);opacity:.5}}.sshadow{transform-box:view-box;transform-origin:745px 474px;animation:ssh2 6s cubic-bezier(.45,0,.55,1) infinite alternate}")

    defs = [
        f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_HI}" stop-opacity=".32"/><stop offset=".7" stop-color="{GOLD}" stop-opacity=".06"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>',
        f'<radialGradient id="floor" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".5"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="vig2" cx=".74" cy=".45" r=".7"><stop offset="0" stop-color="#2a1d16"/><stop offset=".6" stop-color="#0c0910"/><stop offset="1" stop-color="#050408"/></radialGradient>',
        f'<radialGradient id="halo" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{GOLD}" stop-opacity=".30"/><stop offset=".6" stop-color="{GOLD}" stop-opacity=".07"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>',
        f'<linearGradient id="band" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
        f'<clipPath id="slabClip"><rect x="{-BW/2+11}" y="{-BH/2+11}" width="{BW-22}" height="{BH-22}" rx="18"/></clipPath>',
        f'<clipPath id="qrclip"><rect x="-150" y="-159" width="300" height="318" rx="15"/></clipPath>']
    b = [f'<rect width="{W}" height="{H}" fill="url(#vig2)"/>']
    b.append(f'<polygon points="{CX-20},0 {CX+20},0 {CX+270},478 {CX-270},478" fill="url(#cone)"><animate attributeName="opacity" values=".7;1;.7" dur="6s" repeatCount="indefinite"/></polygon>')
    b.append(f'<circle cx="{CX}" cy="{CY}" r="250" fill="url(#halo)"><animate attributeName="opacity" values=".7;1;.7" dur="7s" repeatCount="indefinite"/></circle>')
    b.append(f'<ellipse cx="{CX}" cy="476" rx="250" ry="30" fill="url(#floor)"/>')
    for i, (rxx, ryy) in enumerate(((90, 12), (165, 21), (240, 30))):
        b.append(f'<ellipse cx="{CX}" cy="476" rx="{rxx}" ry="{ryy}" fill="none" stroke="{GOLD}" stroke-opacity=".5"><animate attributeName="stroke-opacity" values=".05;.7;.05" dur="5s" begin="{i*1.1}s" repeatCount="indefinite"/></ellipse>')
    b.append(f'<ellipse class="sshadow" cx="{CX}" cy="474" rx="170" ry="14" fill="#000" opacity=".6"/>')

    # gyroscope rings behind the plaque (never in front of the QR)
    c1, b1, f1 = gyro_ring("dA", view, 240, 1.22, 1, -0.2, N, T, GOLD_HI, GOLD, 1.5, (0.0, math.pi))
    c2, b2, f2 = gyro_ring("dB", view, 214, 0.8, -1, -0.2, N, T, CYAN, CYAN, 1.2, (math.pi / 3,))
    css += [c1, c2]

    # slab layers
    qr_b64 = base64.b64encode((ROOT / "data" / "donate-qr.png").read_bytes()).decode()
    def layer(k):
        t = k / (LAY - 1)
        col = f"#{int(0xE0*(1-t)+0x4a*t):02x}{int(0xB0*(1-t)+0x30*t):02x}{int(0x5a*(1-t)+0x0c*t):02x}"
        return f'<g class="sax" style="--k:{k}"><rect class="sdm" x="{-BW/2}" y="{-BH/2}" width="{BW}" height="{BH}" rx="{RX}" fill="{col}"/></g>'
    face = (f'<g class="sdm"><rect x="{-BW/2}" y="{-BH/2}" width="{BW}" height="{BH}" rx="{RX}" fill="url(#gold)"/>'
            f'<rect x="{-BW/2+4}" y="{-BH/2+4}" width="{BW-8}" height="{BH-8}" rx="22" fill="none" stroke="{GOLD_HI}" stroke-opacity=".75"/>'
            f'<rect x="{-BW/2+11}" y="{-BH/2+11}" width="{BW-22}" height="{BH-22}" rx="18" fill="#0a0710"/>'
            f'<g clip-path="url(#qrclip)"><image href="data:image/png;base64,{qr_b64}" x="-150" y="-159" width="300" height="318" preserveAspectRatio="none"/></g>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="3.2" fill="{GOLD_HI}" stroke="{GOLD_LO}"/>' for x, y in ((-BW/2+13, -BH/2+13), (BW/2-13, -BH/2+13), (-BW/2+13, BH/2-13), (BW/2-13, BH/2-13)))
            + f'<rect x="{-BW/2}" y="{-BH/2}" width="{BW}" height="{BH}" rx="{RX}" fill="#000" class="ssh"/>'
            f'<g clip-path="url(#slabClip)"><rect class="ssp" x="-18" y="{-BH/2-10}" width="36" height="{BH+20}" fill="url(#band)"/></g></g>')
    slab = f'<g class="sroot">{"".join(layer(k) for k in range(LAY-1, -1, -1))}<g class="sax" style="--k:0">{face}</g></g>'
    b.append(f'<g class="sfloat">{b1}{b2}{f1}{f2}{slab}</g>')

    # coins + sparkles
    for (x, y, r, dl) in ((556, 150, 22, 0), (948, 190, 18, 1.2), (584, 430, 17, 2.1), (934, 410, 24, .6), (824, 58, 15, 1.7)):
        b.append(coin(x, y, r, dl))
    for (x, y, s_, dl) in ((600, 80, 8, 0), (900, 120, 6, .9), (520, 300, 6, 1.7), (970, 300, 7, 2.2), (700, 40, 5, 1.2), (880, 480, 6, .4)):
        b.append(sparkle(x, y, s_, dl))
    b.append(f'<g font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD_HI}"><rect x="{CX-86}" y="494" width="172" height="28" rx="14" fill="{BG}" fill-opacity=".85" stroke="{GOLD}" stroke-opacity=".7"/>'
             f'<text x="{CX+8}" y="512" text-anchor="middle">SCAN TO TIP</text><path d="M{CX-66} 509 l5 -7 l5 7" fill="none" stroke="{GOLD}" stroke-width="1.6"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></path></g>')

    # copy
    b.append(f'<text x="56" y="78" font-family="{MONO}" font-size="12" letter-spacing="4" fill="{GOLD}">ỦNG HỘ  ·  DONATE</text><line x1="56" y1="92" x2="150" y2="92" stroke="{GOLD}"/>'
             f'<text x="56" y="146" font-family="{SANS}" font-weight="800" font-size="38" fill="{CREAM}">Mời mình một ly cà phê,</text>'
             f'<text x="56" y="192" font-family="{SANS}" font-weight="800" font-size="38" fill="url(#gold)">để dự án còn chạy tiếp.</text>')
    para = textwrap.wrap("Mã nguồn, bài viết và công cụ mình chia sẻ đều miễn phí. Nếu chúng giúp được bạn, một khoản ủng hộ nhỏ là động lực rất lớn để mình tiếp tục xây và chia sẻ.", 58)
    for i, ln in enumerate(para):
        b.append(f'<text x="56" y="{232+i*23}" font-family="{SANS}" font-size="15" fill="{WARM}">{esc(ln)}</text>')
    steps = ["Mở MoMo hoặc app ngân hàng hỗ trợ VietQR", "Quét mã QR bên cạnh", "Nhập số tiền tuỳ tâm — cảm ơn bạn!"]
    y0 = 232 + len(para) * 23 + 24
    for i, st in enumerate(steps):
        y = y0 + i * 46
        b.append(f'<circle cx="74" cy="{y}" r="15" fill="{GOLD}" fill-opacity=".1" stroke="{GOLD}"/><text x="74" y="{y+5}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{GOLD_HI}">{i+1}</text>'
                 f'<text x="104" y="{y+5}" font-family="{SANS}" font-size="16" fill="{CREAM}">{esc(st)}</text>')
        if i < len(steps) - 1:
            b.append(f'<line x1="74" y1="{y+16}" x2="74" y2="{y+30}" stroke="{GOLD}" stroke-opacity=".45"/>')
    cy = y0 + len(steps) * 46 + 4; x = 58
    for t in ("MoMo", "VietQR", "napas 247"):
        w = len(t) * 9 + 30
        b.append(f'<rect x="{x}" y="{cy}" width="{w}" height="28" rx="14" fill="none" stroke="{GOLD}" stroke-opacity=".7"/><text x="{x+w/2}" y="{cy+18}" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{GOLD_HI}">{t}</text>')
        x += w + 10
    return svg(W, H, "".join(b), "Donate: scan the VietQR code with MoMo or any banking app", "".join(defs), css="".join(css), amb=True, grain=False)
