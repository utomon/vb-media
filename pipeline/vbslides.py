"""Virtual Binder carousel builder. 1080x1350, dark theme, purple glow.

Usage: python3 vbslides.py spec.json outdir
spec.json = {"footer": "...", "slides": [ {type: hook|detail|point|cta, ...}, ... ]}
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, M = 1080, 1350, 72
BG = (10, 10, 16)
PURPLE = (86, 43, 244)
LAV = (150, 120, 255)
WHITE = (255, 255, 255)
MUTE = (130, 130, 150)
GREEN = (61, 220, 132)
RED = (255, 92, 108)


def F(name, size):
    return ImageFont.truetype(os.path.join(HERE, "fonts", name), size)


XB, CSB, SEMI, MED = ("BarlowCondensed-ExtraBold.ttf", "BarlowCondensed-SemiBold.ttf",
                      "Barlow-SemiBold.ttf", "Barlow-Medium.ttf")


def tw(font, text, spacing=0):
    return font.getlength(text) + spacing * max(len(text) - 1, 0)


def text(im, xy, s, font, fill, spacing=0, anchor="ls"):
    d = ImageDraw.Draw(im)
    x, y = xy
    if anchor[0] == "r":
        x -= tw(font, s, spacing)
    elif anchor[0] == "m":
        x -= tw(font, s, spacing) / 2
    if spacing == 0:
        d.text((x, y), s, font=font, fill=fill, anchor="l" + anchor[1])
        return
    for ch in s:
        d.text((x, y), ch, font=font, fill=fill, anchor="l" + anchor[1])
        x += font.getlength(ch) + spacing


def canvas():
    im = Image.new("RGBA", (W, H), BG + (255,))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse((-300, 900, 700, 1700), fill=PURPLE + (110,))
    g.ellipse((300, 1050, 1400, 1800), fill=PURPLE + (60,))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    return Image.alpha_composite(im, glow)


def fit(name, s, size, maxw):
    while size > 40 and F(name, size).getlength(s) > maxw:
        size -= 6
    return F(name, size)


def grad_text(im, xy, s, font, c1=(190, 170, 255), c2=PURPLE, spacing=0):
    mask = Image.new("L", (W, H), 0)
    text(mask, xy, s, font, 255, spacing)
    bbox = mask.getbbox()
    if not bbox:
        return
    x0, _, x1, _ = bbox
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    for x in range(x0, x1 + 1):
        t = (x - x0) / max(x1 - x0, 1)
        gd.line((x, 0, x, H), fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    im.paste(grad, (0, 0), mask)


def chrome(im, idx, total):
    logo = Image.open(os.path.join(HERE, "assets", "logo.png")).convert("RGBA")
    logo.thumbnail((200, 80))
    im.alpha_composite(logo, (M, 62))
    text(im, (W - M, 112), f"{idx} / {total}", F(SEMI, 28), MUTE, 3, "rs")


def pill(im, xy, s, font=None, fill=(30, 24, 70), line=LAV, color=LAV):
    font = font or F(SEMI, 26)
    x, y = xy
    w = tw(font, s, 4) + 56
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, y, x + w, y + 56), 28, fill=fill, outline=(106, 80, 220), width=2)
    text(im, (x + 28, y + 28 + 2), s, font, color, 4, "lm")
    return w


def footer(im, s):
    text(im, (M, H - 62), s, F(MED, 24), (110, 110, 130))


def wrap(s, font, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if tw(font, t) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def hook(sp, idx, total, ft):
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 440
    for ln in sp["lines"]:
        text(im, (M, y), ln.upper(), F(XB, 130), WHITE); y += 122
    if sp.get("big"):
        grad_text(im, (M, 960), sp["big"].upper(), fit(XB, sp["big"].upper(), 330, W - 2 * M))
    chips = sp.get("chips", [])
    if chips:
        cw = (W - 2 * M - 30 * (len(chips) - 1)) / len(chips)
        d = ImageDraw.Draw(im)
        for i, (a, b) in enumerate(chips):
            x = M + i * (cw + 30)
            d.rounded_rectangle((x, 1010, x + cw, 1160), 22, fill=(32, 22, 100), outline=(106, 80, 220), width=2)
            text(im, (x + cw / 2, 1082), a.upper(), F(XB, 62), WHITE, 0, "mm")
            text(im, (x + cw / 2, 1128), b.upper(), F(SEMI, 22), LAV, 4, "mm")
    if sp.get("swipe"):
        text(im, (M, 1236), sp["swipe"].upper(), F(SEMI, 28), LAV, 4)
        d = ImageDraw.Draw(im)
        d.line((W - M - 64, 1226, W - M, 1226), fill=LAV, width=4)
        d.line((W - M - 22, 1210, W - M, 1226), fill=LAV, width=4)
        d.line((W - M - 22, 1242, W - M, 1226), fill=LAV, width=4)
    footer(im, ft); return im


def detail(sp, idx, total, ft):
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    grad_text(im, (M, 640), sp["big"].upper(), F(XB, 290))
    y = 770
    for ln in wrap(sp["title"].upper(), F(XB, 92), W - 2 * M)[:2]:
        text(im, (M, y), ln, F(XB, 92), WHITE); y += 94
    rows = sp.get("rows", [])[:5]
    top = 1260 - 82 * len(rows)
    d = ImageDraw.Draw(im)
    for i, (a, b) in enumerate(rows):
        yy = top + i * 82
        d.line((M, yy, W - M, yy), fill=(60, 55, 90), width=2)
        text(im, (M, yy + 52), a.upper(), F(SEMI, 27), MUTE, 6)
        text(im, (W - M, yy + 52), b, F(SEMI, 36), WHITE, 0, "rs")
    if rows:
        d.line((M, top + 82 * len(rows), W - M, top + 82 * len(rows)), fill=(60, 55, 90), width=2)
    footer(im, ft); return im


def point(sp, idx, total, ft):
    """Headline + short body paragraphs, optional stat line (label, value, 'up'|'down')."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 400
    for ln in sp["lines"]:
        text(im, (M, y), ln.upper(), F(XB, 120), WHITE); y += 112
    if sp.get("stat"):
        lab, val, tone = sp["stat"]
        col = GREEN if tone == "up" else RED if tone == "down" else LAV
        y += 30
        grad_text(im, (M, y + 200), val.upper(), F(XB, 230), (190, 170, 255) if col == LAV else col, col)
        text(im, (M, y + 250), lab.upper(), F(SEMI, 28), MUTE, 6)
        y += 300
    body_font = F(MED, 38)
    y += 40
    for para in sp.get("body", []):
        for ln in wrap(para, body_font, W - 2 * M):
            text(im, (M, y), ln, body_font, (205, 205, 220)); y += 54
        y += 22
    footer(im, ft); return im


def cta(sp, idx, total, ft):
    im = canvas(); chrome(im, idx, total)
    y = 330
    for ln in sp.get("lines", ["Know what", "yours is"]):
        text(im, (M, y), ln.upper(), F(XB, 128), WHITE); y += 108
    grad_text(im, (M, y), sp.get("accent", "worth.").upper(), F(XB, 128))
    text(im, (M, 628), sp.get("sub", "Scan your binder. Track its value over time."), F(MED, 36), MUTE)
    badge = Image.open(os.path.join(HERE, "assets", "badge_blk.png")).convert("RGBA")
    bw = 340; bh = int(badge.height * bw / badge.width)
    badge = badge.resize((bw, bh), Image.LANCZOS)
    by = 660
    im.alpha_composite(badge, (M, by))
    text(im, (M + bw + 40, by + bh / 2 + 4), "LINK IN BIO", F(SEMI, 34), WHITE, 4, "lm")
    text(im, (M, by + bh + 52), "OR FOLLOW  @VIRTUALBINDER.APP", F(SEMI, 26), LAV, 4)
    for name, x, y0, rot in (("phone_scan.png", 20, 880, 6), ("phone_shelf.png", 520, 850, -6)):
        p = Image.open(os.path.join(HERE, "assets", name)).convert("RGBA")
        p.thumbnail((520, 900))
        p = p.rotate(rot, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(p, (x, y0))
    return im


def photo(sp, idx, total, ft):
    """Headline + framed photo (supplied by David) + credit + one short line."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 360
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), F(XB, 100), WHITE); y += 96
    top, fw, fh = y - 40, W - 2 * M, 560
    src = Image.open(os.path.abspath(sp["image"])).convert("RGBA")
    sc = max(fw / src.width, fh / src.height)
    src = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
    ox, oy = (src.width - fw) // 2, (src.height - fh) // 2
    src = src.crop((ox, oy, ox + fw, oy + fh))
    mask = Image.new("L", (fw, fh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, fw - 1, fh - 1), 28, fill=255)
    if sp.get("noborder"): mask = src.split()[3]  # cutout: use the image's own alpha
    im.paste(src, (M, top), mask)
    if not sp.get("noborder"):
        ImageDraw.Draw(im).rounded_rectangle((M, top, M + fw - 1, top + fh - 1), 28, outline=(106, 80, 220), width=3)
    if sp.get("credit"):
        text(im, (M, top + fh + 36), "Image: " + sp["credit"], F(MED, 22), (110, 110, 130))
    by = top + fh + 92
    for ln in wrap(sp.get("body", ""), F(MED, 34), W - 2 * M)[:2]:
        text(im, (M, by), ln, F(MED, 34), (205, 205, 220)); by += 46
    footer(im, ft); return im


def cardstat(sp, idx, total, ft):
    """Headline + full card photo (left, uncropped) + big stat and notes (right). sp: kicker, lines, image, credit, code, stat, body."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 360
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), F(XB, 100), WHITE); y += 96
    top, ch = y + 10, 630
    src = Image.open(os.path.abspath(sp["image"])).convert("RGBA")
    cw = int(src.width * ch / src.height)
    src = src.resize((cw, ch), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((M + 6, top + 14, M + cw + 6, top + ch + 14), 22, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), 18, fill=255)
    im.paste(src, (M, top), mask)
    x = M + cw + 44; maxw = W - M - x
    lab, val, tone = sp["stat"]
    col = GREEN if tone == "up" else RED if tone == "down" else LAV
    vf = fit(XB, val.upper(), 190, maxw)
    grad_text(im, (x, top + 170), val.upper(), vf, (190, 170, 255) if col == LAV else col, col)
    ly = top + 215
    for ln in wrap(lab.upper(), F(SEMI, 24), maxw):
        text(im, (x, ly), ln, F(SEMI, 24), MUTE, 4); ly += 34
    ly += 22
    for ln in wrap(sp.get("body", ""), F(MED, 32), maxw):
        text(im, (x, ly), ln, F(MED, 32), (205, 205, 220)); ly += 44
    cy = top + ch + 40
    text(im, (M, cy), sp.get("code", ""), F(SEMI, 26), LAV, 3)
    if sp.get("credit"):
        text(im, (W - M, cy), "Image: " + sp["credit"], F(MED, 22), (110, 110, 130), 0, "rs")
    footer(im, ft); return im


def bars(sp, idx, total, ft):
    """Horizontal bar chart. sp: kicker, lines, rows [[name, pct, window, now_text]], note."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 360
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), F(XB, 100), WHITE); y += 96
    d = ImageDraw.Draw(im)
    rows = sp["rows"]; mx = max(r[1] for r in rows)
    top = y + 40; bw = W - 2 * M; rowh = 205
    for i, (name, pct, win, now) in enumerate(rows):
        ry = top + i * rowh
        text(im, (M, ry), name.upper(), F(XB, 54), WHITE)
        text(im, (W - M, ry), win.upper(), F(SEMI, 24), MUTE, 4, "rs")
        by = ry + 24; bh = 74
        d.rounded_rectangle((M, by, M + bw, by + bh), 16, fill=(24, 22, 40))
        fw = max(int(bw * pct / mx), 120)
        bar = Image.new("RGBA", (fw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(bar)
        for x in range(fw):
            t = x / max(fw - 1, 1)
            bd.line((x, 0, x, bh), fill=(int(40 + 21 * t), int(150 + 70 * t), int(100 + 32 * t), 255))
        m = Image.new("L", (fw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, bh - 1), 16, fill=255)
        im.paste(bar, (M, by), m)
        text(im, (M + 24, by + bh / 2 + 2), "+%d%%" % pct, F(XB, 56), (8, 30, 18), 0, "lm")
        text(im, (M, by + bh + 38), now, F(MED, 28), (205, 205, 220))
    text(im, (M, top + len(rows) * rowh + 6), sp.get("note", ""), F(MED, 24), (150, 150, 170))
    footer(im, ft); return im


def feature(sp, idx, total, ft):
    """Headline + short body + phone mockup bleeding off the bottom. sp: kicker, lines, body, phone (asset name), rot."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 405
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), F(XB, 118), WHITE); y += 108
    by = y + 14
    for ln in wrap(sp.get("body", ""), F(MED, 36), W - 2 * M)[:3]:
        text(im, (M, by), ln, F(MED, 36), (205, 205, 220)); by += 50
    ph = Image.open(os.path.join(HERE, "assets", sp["phone"])).convert("RGBA")
    pw = sp.get("pw", 640)
    ph = ph.resize((pw, int(ph.height * pw / ph.width)), Image.LANCZOS)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W / 2 - 380, by + 60, W / 2 + 380, by + 900), fill=PURPLE + (120,))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(120)))
    rot = sp.get("rot", 0)
    if rot:
        ph = ph.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(ph, ((W - ph.width) // 2, by + 50))
    return im


def _shot(name, hh):
    ph = Image.open(os.path.join(HERE, "assets", name)).convert("RGBA")
    return ph.resize((int(ph.width * hh / ph.height), hh), Image.LANCZOS)


def phones(sp, idx, total, ft):
    """Kicker + 2-line headline + 1 to 2 FULL phone screenshots (assets/shot_*.png), nothing bleeding off."""
    im = canvas(); chrome(im, idx, total)
    text(im, (M, 205), sp["kicker"].upper(), F(SEMI, 28), LAV, 5)
    y = 300
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), fit(XB, ln.upper(), 100, W - 2 * M), WHITE); y += 92
    top, hh = y - 36, sp.get("hh", 790)
    if sp.get("body"):
        y += 4
        for ln in wrap(sp["body"], F(MED, 32), W - 2 * M)[:2]:
            text(im, (M, y), ln, F(MED, 32), (205, 205, 220)); y += 44
        top = y - 8
    shots = [_shot(n, hh) for n in sp["shots"]]
    gap = 26
    tot = sum(a.width for a in shots) + gap * (len(shots) - 1)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((W / 2 - 420, top + hh * 0.35, W / 2 + 420, top + hh * 1.05), fill=PURPLE + (110,))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(130)))
    x = (W - tot) // 2
    for a in shots:
        im.alpha_composite(a, (x, top)); x += a.width + gap
    if not sp.get("nofooter"):
        footer(im, ft)
    return im


def cta_phone(sp, idx, total, ft):
    """Closing slide: text + badge on the left, one full phone on the right."""
    im = canvas(); chrome(im, idx, total)
    colw = 440
    y = 330
    for ln in sp.get("lines", ["Download", "it today"]):
        text(im, (M, y), ln.upper(), fit(XB, ln.upper(), 118, colw), WHITE); y += 104
    grad_text(im, (M, y), sp.get("accent", "Free.").upper(), F(XB, 118)); y += 40
    for ln in wrap(sp.get("sub", ""), F(MED, 32), colw):
        text(im, (M, y + 36), ln, F(MED, 32), MUTE); y += 44
    badge = Image.open(os.path.join(HERE, "assets", "badge_blk.png")).convert("RGBA")
    bw = 320; bh = int(badge.height * bw / badge.width)
    by = y + 80
    im.alpha_composite(badge.resize((bw, bh), Image.LANCZOS), (M, by))
    text(im, (M, by + bh + 56), "LINK IN BIO", F(SEMI, 36), WHITE, 5)
    text(im, (M, by + bh + 104), "@VIRTUALBINDER.APP", F(SEMI, 26), LAV, 4)
    hh = sp.get("hh", 840)
    ph = _shot(sp["shot"], hh)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((450, 500, 1150, 1300), fill=PURPLE + (110,))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(120)))
    im.alpha_composite(ph, (W - 24 - ph.width, 380))
    footer(im, ft); return im


def cta_center(sp, idx, total, ft):
    """Closing slide, no phone: centred headline, big badge, link in bio."""
    im = canvas(); chrome(im, idx, total)
    cx = W // 2
    y = 410
    for ln in sp.get("lines", ["Download", "it today"]):
        text(im, (cx, y), ln.upper(), F(XB, 170), WHITE, 0, "ms"); y += 150
    f = F(XB, 170); s = sp.get("accent", "Free.").upper()
    grad_text(im, (cx - tw(f, s) / 2, y), s, f)
    for i, ln in enumerate(wrap(sp.get("sub", ""), F(MED, 38), 800)):
        text(im, (cx, y + 70 + 52 * i), ln, F(MED, 38), MUTE, 0, "ms")
    badge = Image.open(os.path.join(HERE, "assets", "badge_blk.png")).convert("RGBA")
    bw = 460; bh = int(badge.height * bw / badge.width)
    by = y + 190
    im.alpha_composite(badge.resize((bw, bh), Image.LANCZOS), (cx - bw // 2, by))
    text(im, (cx, by + bh + 80), "LINK IN BIO", F(SEMI, 46), WHITE, 6, "ms")
    text(im, (cx, by + bh + 135), "@VIRTUALBINDER.APP", F(SEMI, 30), LAV, 5, "ms")
    footer(im, ft); return im


def cover(sp, idx, total, ft):
    """Type-only cover with a big download call to action."""
    im = canvas(); chrome(im, idx, total)
    cx = W // 2
    f = F(SEMI, 28); label = sp["kicker"].upper(); w = tw(f, label, 5) + 56
    pill(im, (int(cx - w / 2), 215), label)
    y = 470
    for ln in sp["lines"][:2]:
        fo = fit(XB, ln.upper(), 210, W - 2 * M)
        text(im, (cx, y), ln.upper(), fo, WHITE, 0, "ms"); y += 165
    text(im, (cx, y + 10), sp.get("sub", ""), F(MED, 40), (205, 205, 220), 0, "ms")
    text(im, (cx, y + 62), sp.get("small", "").upper(), F(SEMI, 26), LAV, 5, "ms")
    badge = Image.open(os.path.join(HERE, "assets", "badge_blk.png")).convert("RGBA")
    bw = 560; bh = int(badge.height * bw / badge.width)
    by = y + 120
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((cx - bw / 2 - 20, by - 10, cx + bw / 2 + 20, by + bh + 10), 40, fill=PURPLE + (170,))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(40)))
    im.alpha_composite(badge.resize((bw, bh), Image.LANCZOS), (cx - bw // 2, by))
    text(im, (cx, by + bh + 78), "DOWNLOAD NOW · LINK IN BIO", F(SEMI, 40), WHITE, 5, "ms")
    sw = sp.get("swipe", "").upper(); f2 = F(SEMI, 28); x0 = cx - (tw(f2, sw, 5) + 60) / 2
    text(im, (x0, 1262), sw, f2, LAV, 5)
    d = ImageDraw.Draw(im); ax = x0 + tw(f2, sw, 5) + 18
    d.line((ax, 1250, ax + 40, 1250), fill=LAV, width=4); d.line((ax + 22, 1237, ax + 40, 1250), fill=LAV, width=4); d.line((ax + 22, 1263, ax + 40, 1250), fill=LAV, width=4)
    return im


def photocover(sp, idx, total, ft):
    """Clickbait cover: full-bleed topic image fading into the dark theme, huge headline. sp: image, lines (white), accent (gradient line), kicker (pill), swipe, focus (0-1 horizontal crop centre)."""
    im = canvas()
    ih = sp.get("img_h", 930)
    src = Image.open(os.path.abspath(sp["image"])).convert("RGBA")
    sc = max(W / src.width, ih / src.height) * sp.get("zoom", 1.0)
    src = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
    ox = int((src.width - W) * sp.get("focus", 0.5)); oy = int((src.height - ih) * sp.get("vfocus", 0.4))
    src = src.crop((ox, oy, ox + W, oy + ih))
    fade = Image.new("L", (W, ih), 255)
    fd = ImageDraw.Draw(fade)
    f0 = ih - 330
    for y in range(f0, ih):
        fd.line((0, y, W, y), fill=int(255 * (1 - ((y - f0) / 330)) ** 1.4))
    im.paste(src, (0, 0), fade)
    dark = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); dd = ImageDraw.Draw(dark)
    for y in range(200):
        dd.line((0, y, W, y), fill=(10, 10, 16, int(150 * (1 - y / 200))))
    im.alpha_composite(dark, (0, 0))
    logo = Image.open(os.path.join(HERE, "assets", "logo.png")).convert("RGBA")
    logo.thumbnail((200, 80)); im.alpha_composite(logo, (M, 62))
    if sp.get("kicker"):
        pill(im, (M, 190), sp["kicker"].upper())
    y = ih - 40
    for ln in sp["lines"][:2]:
        fo = fit(XB, ln.upper(), 150, W - 2 * M)
        text(im, (M, y + 140), ln.upper(), fo, WHITE); y += 130
    acc = sp["accent"].upper()
    fa = fit(XB, acc, 215, W - 2 * M)
    grad_text(im, (M, y + 172), acc, fa)
    if sp.get("swipe"):
        text(im, (M, 1290), sp["swipe"].upper(), F(SEMI, 28), LAV, 4)
        d = ImageDraw.Draw(im)
        d.line((W - M - 64, 1280, W - M, 1280), fill=LAV, width=4)
        d.line((W - M - 22, 1264, W - M, 1280), fill=LAV, width=4)
        d.line((W - M - 22, 1296, W - M, 1280), fill=LAV, width=4)
    return im


def _card_img(cw, ch, image):
    """Rounded card image (RGBA) at cw x ch. image 'PLACEHOLDER' or a missing file draws a dry-run frame."""
    if image and image != "PLACEHOLDER" and os.path.exists(image):
        src = Image.open(os.path.abspath(image)).convert("RGBA")
        sc = max(cw / src.width, ch / src.height)
        src = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
        ox, oy = (src.width - cw) // 2, (src.height - ch) // 2
        src = src.crop((ox, oy, ox + cw, oy + ch))
    else:
        src = Image.new("RGBA", (cw, ch), (28, 24, 60, 255))
        gd = ImageDraw.Draw(src)
        for yy in range(ch):
            t = yy / ch
            gd.line((0, yy, cw, yy), fill=(int(60 + 120 * t), int(40 + 60 * (1 - t)), int(150 + 90 * (1 - t)), 255))
        text(src, (cw // 2, ch // 2), "CARD", F(SEMI, max(18, cw // 12)), (235, 225, 255), 4, "mm")
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), max(8, cw // 22), fill=255)
    src.putalpha(mask)
    return src


def _place(im, card, cx, cy, angle=0, glow=(86, 43, 244)):
    """Composite a card centred at cx, cy with optional tilt, soft shadow and purple glow. No border."""
    if angle:
        card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - card.width / 2), int(cy - card.height / 2)
    alpha = card.split()[3]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 190), (x + 8, y + 22), alpha)
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    if glow:
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gl.paste(glow + (120,), (x, y), alpha)
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(36)))
    im.alpha_composite(card, (x, y))


def pair(sp, idx, total, ft):
    """Two big cards side by side, straight, not overlapping, no frames. sp: kicker, lines (max 2), images [a, b], names [a, b], labels [a, b] (small, under the name), body (optional ONE short line under the headline), credit."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 350
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), F(XB, 84), WHITE); y += 84
    if sp.get("body"):
        text(im, (M, y + 22), wrap(sp["body"], F(MED, 32), W - 2 * M)[0], F(MED, 32), (205, 205, 220)); y += 50
    gap = 40
    cw = (W - 2 * M - gap) // 2; ch = int(cw * 1.395)
    if ch > 570: ch = 570; cw = int(ch / 1.395)
    cy = y + 30 + ch // 2
    imgs = sp.get("images") or [None, None]
    xs = (W // 2 - gap // 2 - cw // 2, W // 2 + gap // 2 + cw // 2)
    for i in range(2):
        _place(im, _card_img(cw, ch, imgs[i]), xs[i], cy, 0)
    ny = cy + ch // 2 + 62
    for i in range(2):
        nm = (sp.get("names") or ["", ""])[i]; lab = (sp.get("labels") or ["", ""])[i]
        if nm:
            text(im, (xs[i], ny), nm, fit(SEMI, nm, 34, cw), WHITE, 0, "ms")
        if lab:
            text(im, (xs[i], ny + 34), lab.upper(), F(SEMI, 22), LAV, 4, "ms")
    if sp.get("credit"):
        text(im, (W - M, H - 62), "Image: " + sp["credit"], F(MED, 22), (110, 110, 130), 0, "rs")
    footer(im, ft); return im


def grid(sp, idx, total, ft):
    """3x3 binder page: nine cards in pockets on a page panel. sp: kicker, images (9, row by row), credit (optional)."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 150), sp["kicker"].upper())
    gap, pad = 14, 20
    top, bottom = 228, 1262
    ch = (bottom - top - 2 * pad - 2 * gap) // 3; cw = int(ch / 1.395)
    gw = 3 * cw + 2 * gap; pw = gw + 2 * pad
    px = (W - pw) // 2 + 18  # leave room for the ring holes on the left
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((px, top, px + pw, bottom), 26, fill=(22, 18, 42), outline=(106, 80, 220), width=3)
    for hy in (top + (bottom - top) * k // 6 for k in (1, 3, 5)):
        d.ellipse((px - 46, hy - 14, px - 18, hy + 14), fill=(10, 10, 16), outline=(106, 80, 220), width=3)
    imgs = (sp.get("images") or []) + [None] * 9
    for i in range(9):
        r, c = divmod(i, 3)
        x0 = px + pad + c * (cw + gap); y0 = top + pad + r * (ch + gap)
        ImageDraw.Draw(im).rounded_rectangle((x0 - 5, y0 - 5, x0 + cw + 5, y0 + ch + 5), 14, fill=(34, 28, 64))
        _place(im, _card_img(cw, ch, imgs[i]), x0 + cw // 2, y0 + ch // 2, 0, glow=None)
    footer(im, ft); return im


def trio(sp, idx, total, ft):
    """One binder row told as a story: headline, 1 to 3 lines of story, three cards each with name, price and a small tag.
    sp: kicker, lines (max 2), body (story, max 3 wrapped lines), cards [[image, name, price, tag], x3]."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 350
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), fit(XB, ln.upper(), 84, W - 2 * M), WHITE); y += 84
    by = y + 22
    for ln in wrap(sp.get("body", ""), F(MED, 33), W - 2 * M)[:3]:
        text(im, (M, by), ln, F(MED, 33), (205, 205, 220)); by += 45
    gap = 30
    cw = (W - 2 * M - 2 * gap) // 3; ch = int(cw * 1.395)
    top = max(660, by + 15)  # push the cards down when the story runs to 3 lines
    for i, cd in enumerate((sp.get("cards") or [])[:3]):
        img, name, price, tag = (list(cd) + ["", "", "", ""])[:4]
        cx = M + cw // 2 + i * (cw + gap)
        _place(im, _card_img(cw, ch, img), cx, top + ch // 2, 0, glow=(70, 40, 200))
        ny = top + ch + 50
        text(im, (cx, ny), name, fit(SEMI, name, 30, cw), WHITE, 0, "ms")
        pf = fit(XB, price, 64, cw)
        pw_ = tw(pf, price)
        grad_text(im, (cx - pw_ / 2, ny + 66), price, pf, (190, 170, 255), (120, 90, 255))
        if tag:
            text(im, (cx, ny + 100), tag.upper(), fit(SEMI, tag.upper(), 20, cw), LAV, 3, "ms")
    footer(im, ft); return im


def stage(sp, idx, total, ft):
    """One step of an evolution line told as a story: headline, story line, one big card on the left,
    name, price and up to 3 short facts on the right. sp: kicker, lines (max 2), body (max 3 lines), image, name, price, price_label, facts [..3]."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 350
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), fit(XB, ln.upper(), 84, W - 2 * M), WHITE); y += 84
    by = y + 22
    for ln in wrap(sp.get("body", ""), F(MED, 33), W - 2 * M)[:3]:
        text(im, (M, by), ln, F(MED, 33), (205, 205, 220)); by += 45
    top = max(640, by + 15)
    ch = min(600, 1250 - top); cw = int(ch / 1.395)
    _place(im, _card_img(cw, ch, sp.get("image")), M + cw // 2, top + ch // 2, 0)
    x = M + cw + 48; mw = W - M - x
    name = sp.get("name", "")
    for i, ln in enumerate(wrap(name, F(SEMI, 42), mw)[:2]):
        text(im, (x, top + 70 + i * 50), ln, F(SEMI, 42), WHITE)
    ny = top + 70 + 50 * min(2, len(wrap(name, F(SEMI, 42), mw)))
    price = sp.get("price", "")
    pf = fit(XB, price, 130, mw)
    grad_text(im, (x, ny + 105), price, pf, (190, 170, 255), (120, 90, 255))
    text(im, (x, ny + 145), sp.get("price_label", "Market price").upper(), fit(SEMI, sp.get("price_label", "Market price").upper(), 20, mw), MUTE, 3)
    d = ImageDraw.Draw(im); fy = ny + 200
    for f in sp.get("facts", [])[:3]:
        d.line((x, fy - 34, W - M, fy - 34), fill=(60, 55, 90), width=2)
        text(im, (x, fy), f, fit(SEMI, f, 30, mw), (220, 215, 240)); fy += 62
    footer(im, ft); return im


def _badge(im, x, y, label):
    d = ImageDraw.Draw(im)
    f = F(XB, 40); w = int(tw(f, label)) + 30
    d.rounded_rectangle((x, y, x + w, y + 54), 16, fill=PURPLE + (255,))
    text(im, (x + w // 2, y + 28), label, f, WHITE, 0, "mm")


def ranking(sp, idx, total, ft):
    """Top 5 with thumbnails: #1 hero card + 4 smaller cards. sp: kicker, lines (max 2), rows [[name, sub, value, image], ...] (5), note (source and date of prices, REQUIRED)."""
    im = canvas(); chrome(im, idx, total)
    pill(im, (M, 190), sp["kicker"].upper())
    y = 350
    for ln in sp["lines"][:2]:
        text(im, (M, y), ln.upper(), F(XB, 84), WHITE); y += 84
    rows = sp["rows"][:5]
    name, sub, val = rows[0][0], rows[0][1], rows[0][2]
    img = rows[0][3] if len(rows[0]) > 3 else None
    hch = 300; hcw = int(hch / 1.395); top = y + 20
    _place(im, _card_img(hcw, hch, img), M + hcw // 2 + 8, top + hch // 2, -3)
    _badge(im, M, top - 6, "#1")
    x = M + hcw + 56; maxw = W - M - x
    vf = fit(XB, val.upper(), 190, maxw)
    grad_text(im, (x, top + 175), val.upper(), vf, (190, 170, 255), (120, 90, 255))
    ly = top + 232
    for ln in wrap(name, F(SEMI, 38), maxw)[:2]:
        text(im, (x, ly), ln, F(SEMI, 38), WHITE); ly += 46
    if sub:
        text(im, (x, ly + 2), sub.upper(), F(SEMI, 22), LAV, 4)
    sch = 225; scw = int(sch / 1.395)
    colw = (W - 2 * M) // 4; sy = top + hch + 50
    for i, r in enumerate(rows[1:5]):
        mx = M + colw * i + colw // 2
        simg = r[3] if len(r) > 3 else None
        _place(im, _card_img(scw, sch, simg), mx, sy + sch // 2, 0, glow=(70, 40, 200))
        _badge(im, mx - scw // 2 - 8, sy - 10, f"#{i + 2}")
        text(im, (mx, sy + sch + 48), r[2], F(XB, 52), WHITE, 0, "ms")
        text(im, (mx, sy + sch + 78), r[1].upper(), F(SEMI, 17), MUTE, 2, "ms")
    if sp.get("note"):
        text(im, (M, H - 108), sp["note"], F(MED, 24), (150, 150, 170))
    footer(im, ft); return im


BUILDERS = {"stage": stage, "trio": trio, "grid": grid, "pair": pair, "ranking": ranking, "photocover": photocover, "cover": cover, "cta_center": cta_center, "phones": phones, "cta_phone": cta_phone, "feature": feature, "photo": photo, "cardstat": cardstat, "bars": bars, "hook": hook, "detail": detail, "point": point, "cta": cta}


def build(spec, out):
    os.makedirs(out, exist_ok=True)
    slides = spec["slides"]; paths = []
    for i, sp in enumerate(slides, 1):
        im = BUILDERS[sp["type"]](sp, i, len(slides), spec.get("footer", "")).convert("RGB")
        p = os.path.join(out, f"slide_{i}.jpg"); im.save(p, quality=90, optimize=True, subsampling=0); paths.append(p)
    return paths


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    for p in build(spec, sys.argv[2]):
        print(p)
