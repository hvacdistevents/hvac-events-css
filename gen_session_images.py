"""Rebuild the session banner images with the updated titles (Dec 10, 2026,
per Elise's feedback). Run from the repo folder: python3 gen_session_images.py

The -v2 banners share one pixel-identical background, so the old title block is
replaced with clean background taken from the other banners (no smudging), then
the new title is set in Poppins Bold with the speaker line in Lora Italic.
The Amana and DDDP banners had their own background, so they are rebuilt on the
shared one with the same gold-ringed AC disc.
"""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

FD = '/usr/share/fonts/truetype/google-fonts/'
POP_B, POP_M, LORA_I = FD + 'Poppins-Bold.ttf', FD + 'Poppins-Medium.ttf', FD + 'Lora-Italic-Variable.ttf'
X0, MAXW = 110, 1010                  # left text edge and max text width (photo circles start ~x=1165)
ZONE = (95, 335, 1300, 705)           # title / rule / subtitle block (old text ran to x~1280 on some banners)
KICK = (95, 280, 1150, 335)           # "BREAKOUT A . FRIDAY . 10:30" strip
SHARED = ['recruiting', 'ai1', 'ai2', 'acquisitions', 'welcome', 'dinner', 'social',
          'keynote', 'breakfast', 'checkin', 'closing']

def load(n): return np.asarray(Image.open(f'session-{n}-v2.jpg').convert('RGB')).copy()

def clean_zone():
    stack = np.sort(np.stack([load(n) for n in SHARED]), axis=0)[3]   # 4th-darkest of 11 per pixel
    x0, y0, x1, y1 = ZONE
    z = stack[y0:y1, x0:x1].copy()
    sp = (z.max(axis=2) > 95).astype(np.uint8) * 255
    sp = cv2.dilate(sp, np.ones((7, 7), np.uint8))
    z = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(z, cv2.COLOR_RGB2BGR), sp, 4, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
    return z

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    return lines

def ring_geometry(a):
    """centre/outer radius of the gold ring in a shared-background banner (right side)."""
    sub = a[:, 1250:].astype(int)
    m = (sub[:, :, 0] > 215) & (sub[:, :, 1] > 150) & (sub[:, :, 1] < 215) & (sub[:, :, 2] < 120)
    ys, xs = np.nonzero(m)
    x0, x1, y0, y1 = xs.min() + 1250, xs.max() + 1250, ys.min(), ys.max()
    return (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2

def ac_disc(a, initials='AC'):
    img = Image.fromarray(a)
    cx, cy, ro = ring_geometry(a)
    ri = int(ro - 13)
    px = np.zeros((2 * ri, 2 * ri, 3), np.uint8)
    top, bot = np.array([13, 55, 106]), np.array([4, 27, 62])
    for y in range(2 * ri):
        px[y, :] = (top * (1 - y / (2 * ri)) + bot * (y / (2 * ri))).astype(np.uint8)
    fill = Image.fromarray(px)
    mask = Image.new('L', (8 * ri, 8 * ri), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 8 * ri - 1, 8 * ri - 1), fill=255)
    mask = mask.resize((2 * ri, 2 * ri), Image.LANCZOS)
    img.paste(fill, (int(cx - ri), int(cy - ri)), mask)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(POP_B, 170)
    sp = 12
    w = sum(d.textlength(c, font=f) for c in initials) + sp * (len(initials) - 1)
    x = cx - w / 2
    for c in initials:
        d.text((x, cy + 4), c, font=f, fill=(255, 255, 255), anchor='lm')
        x += d.textlength(c, font=f) + sp
    return np.asarray(img).copy()

def draw_text(a, title, speaker, part=None):
    img = Image.fromarray(a)
    d = ImageDraw.Draw(img)
    manual = title.split('|')
    sizes = (76,) if part else (88, 78, 70, 64, 58, 52)
    for s in sizes:
        ft = ImageFont.truetype(POP_B, s)
        tl = []
        for seg in manual:
            tl += wrap(d, seg.strip(), ft, MAXW)
        if len(tl) <= (2 if (s >= 78 or part) else 3) and all(d.textlength(l, font=ft) <= MAXW for l in tl): break
    lh = int(s * 1.13)
    y = 345
    for ln in tl:
        d.text((X0, y), ln, font=ft, fill=(255, 255, 255)); y += lh
    y += 8
    if part:
        fp = ImageFont.truetype(POP_M, 32)
        for ln in wrap(d, part, fp, MAXW):
            d.text((X0, y), ln, font=fp, fill=(218, 236, 255)); y += 42
        y += 2
    arr = np.asarray(img).copy()
    c0, c1 = np.array([236, 190, 90]), np.array([120, 185, 240])
    for i in range(150):
        arr[y + 14:y + 20, X0 + i] = (c0 * (1 - i / 149) + c1 * (i / 149)).astype(np.uint8)
    img = Image.fromarray(arr)
    ImageDraw.Draw(img).text((X0, y + 38), speaker, font=ImageFont.truetype(LORA_I, 38), fill=(218, 232, 247))
    end = y + 88
    assert end < 740, f'text runs into the bottom bar ({end})'
    return img, s, len(tl), end

PHOTO = [  # (base, out, title, speaker, part)
 ('recruiting', 'recruiting', 'Winning the Talent War:|How to Find, Hire & Keep|Top Techs', 'Andrew Lane & Kent Keller · MANTEC', None),
 ('ai1', 'ai1', 'AI That Works as Hard as You Do', 'Brian Piper · Author and AI consultant', 'Part 1: Get the Most Out of Claude, ChatGPT, and Copilot'),
 ('ai2', 'ai2', 'AI That Works as Hard as You Do', 'Brian Piper · Author and AI consultant', 'Part 2: Put AI to Work: Real Use Cases for HVAC Business Owners'),
 ('acquisitions', 'acquisitions', 'Scaling Your Empire:|Smart Strategies for HVAC|Acquisitions & Expansion', 'Dillon Caraway · Live Oak Bank', None),
 ('welcome', 'welcome', 'Welcome Reception & Trade Show', 'Show-only deals from the brands you install', None),
]
AC = [  # (kicker donor, out, title, speaker)
 ('recruiting', 'amana-advantage', 'Next-Level Growth with the Amana® Advantage Dealer Program', 'Alicia Centeno · Daikin Amana Brand Dealer Development'),
 ('ai2', 'dddp', 'Next-Level Ductless Sales|with the Daikin Ductless|Design Pro Program', 'Alicia Centeno · Daikin Amana Brand Dealer Development'),
]

if __name__ == '__main__':
    cz = clean_zone()
    zx0, zy0, zx1, zy1 = ZONE
    kx0, ky0, kx1, ky1 = KICK
    for base, out, title, spk, part in PHOTO:
        a = load(base)
        zx1b = 1150 if base == 'recruiting' else zx1          # recruiting's photo circle starts at x~1165
        a[zy0:zy1, zx0:zx1b] = cz[:, :zx1b - zx0]
        if base == 'acquisitions':                              # its old kicker sat lower, inside the cleaned block
            a[ky0:ky1, kx0:kx1] = load('ai2')[ky0:ky1, kx0:kx1]
        img, s, n, end = draw_text(a, title, spk, part)
        img.save(f'session-{out}-v3.jpg', quality=92)
        print(out, s, n, end)
    for donor, out, title, spk in AC:
        a = load('dinner')
        a[ky0:ky1, kx0:kx1] = load(donor)[ky0:ky1, kx0:kx1]     # correct "BREAKOUT A/B" strip, same background
        a[zy0:zy1, zx0:zx1] = cz
        a = ac_disc(a)
        img, s, n, end = draw_text(a, title, spk)
        img.save(f'session-{out}-v3.jpg', quality=92)
        print(out, s, n, end)
