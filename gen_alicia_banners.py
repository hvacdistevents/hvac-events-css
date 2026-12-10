"""Amana + DDDP session banners with Alicia Centeno's real photo in the gold ring
(replaces the 'AC' initials disc). Run from the repo folder: python3 gen_alicia_banners.py"""
import numpy as np
from PIL import Image, ImageDraw
import gen_session_images as g

PHOTO = 'alicia-centeno.jpg'
BOX = (110, 10, 950, 850)   # square crop centred on her face (source is 1080x1080)

def photo_disc(a):
    img = Image.fromarray(a)
    cx, cy, ro = g.ring_geometry(a)
    ri = int(ro - 13)
    ph = Image.open(PHOTO).convert('RGB').crop(BOX).resize((2 * ri, 2 * ri), Image.LANCZOS)
    mask = Image.new('L', (8 * ri, 8 * ri), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 8 * ri - 1, 8 * ri - 1), fill=255)
    mask = mask.resize((2 * ri, 2 * ri), Image.LANCZOS)
    img.paste(ph, (int(cx - ri), int(cy - ri)), mask)
    return np.asarray(img).copy()

cz = g.clean_zone()
zx0, zy0, zx1, zy1 = g.ZONE
kx0, ky0, kx1, ky1 = g.KICK
for donor, out, title, spk in g.AC:
    a = g.load('dinner')
    a[ky0:ky1, kx0:kx1] = g.load(donor)[ky0:ky1, kx0:kx1]
    a[zy0:zy1, zx0:zx1] = cz
    a = photo_disc(a)
    img, s, n, end = g.draw_text(a, title, spk)
    img.save(f'session-{out}-v4.jpg', quality=95, subsampling=0)
    print(out, s, n, end)
