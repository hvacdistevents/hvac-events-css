"""Confirmation hero: same animated hero without the invitation wording.
python3 gen_confirmation_hero.py -> confirmation-hero-2027-v2.gif"""
import cv2, numpy as np
from PIL import Image, ImageSequence, ImageDraw, ImageFont
FD='/usr/share/fonts/truetype/google-fonts/'
POP=FD+'Poppins-Bold.ttf'; LORA=FD+'Lora-Italic-Variable.ttf'; POPM=FD+'Poppins-Medium.ttf'
src=Image.open('confirmation-hero-2027.gif'); dur=src.info.get('duration',70)
frames=[np.asarray(f.convert('RGB')).copy() for f in ImageSequence.Iterator(src)]
stack=np.stack(frames)
persist=(stack.min(axis=3).min(axis=0)>105)             # text/logo bright in every frame
def zone_mask(x0,y0,x1,y1):
    m=np.zeros(persist.shape,np.uint8); m[y0:y1,x0:x1]=persist[y0:y1,x0:x1]
    return cv2.dilate(m*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
left=zone_mask(55,105,720,278)                          # title block + rule
free=zone_mask(850,238,1130,272)                        # "Free to attend."
vend=zone_mask(866,160,1075,185)                        # "Show-only vendor deals"
mask=cv2.bitwise_or(cv2.bitwise_or(left,free),vend)
def sp(d,x,y,t,f,fill,track):
    for c in t:
        d.text((x,y),c,font=f,fill=fill); x+=d.textlength(c,font=f)+track
out=[]
# smear zone: the old title left a soft halo to the right of the new text; fill it with a stronger, wider inpaint
smear=np.zeros(persist.shape,np.uint8); smear[128:205,440:700]=255
mask=cv2.bitwise_or(mask,smear)
for fr in frames:
    clean=cv2.cvtColor(cv2.inpaint(cv2.cvtColor(fr,cv2.COLOR_RGB2BGR),mask,9,cv2.INPAINT_TELEA),cv2.COLOR_BGR2RGB)
    im=Image.fromarray(clean); d=ImageDraw.Draw(im)
    d.text((60,108),"You’re registered for the",font=ImageFont.truetype(LORA,24),fill=(205,225,245))
    f=ImageFont.truetype(POP,43)
    d.text((60,137),"HVAC Distributors",font=f,fill=(255,255,255))
    d.text((60,183),"Annual Conference",font=f,fill=(255,255,255))
    d.text((60,229),"& Trade Show",font=ImageFont.truetype(LORA,30),fill=(150,200,240))
    a=np.asarray(im).copy()
    c0,c1=np.array([236,190,90]),np.array([120,185,240])
    for i in range(196): a[279:282,60+i]=(c0*(1-i/195)+c1*(i/195)).astype(np.uint8)
    im=Image.fromarray(a); d=ImageDraw.Draw(im)
    fb=ImageFont.truetype(POP,16)
    d.text((868,163),"Show-only deals",font=fb,fill=(255,255,255))
    fb2=ImageFont.truetype(POP,15); t="You’re registered."
    d.text((990-d.textlength(t,font=fb2)/2,245),t,font=fb2,fill=(255,255,255))
    out.append(im)
mont=Image.new('RGB',(1200,375*4))
for k,i in enumerate((0,12,24,35)): mont.paste(out[i],(0,375*k))
base=mont.quantize(colors=96,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
pal=[o.quantize(palette=base,dither=Image.Dither.NONE) for o in out]
W,H=960,300
sm=[o.resize((W,H),Image.LANCZOS) for o in out[::2]]
mont=Image.new('RGB',(W,H*4))
for k,i in enumerate((0,5,11,17)): mont.paste(sm[i],(0,H*k))
base=mont.quantize(colors=64,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
pal=[o.quantize(palette=base,dither=Image.Dither.NONE) for o in sm]
dur=dur*2
pal[0].save('confirmation-hero-2027-v2.gif',save_all=True,append_images=pal[1:],duration=dur,loop=0,optimize=False,disposal=1)
out[-1].save('/tmp/hero-new-last.png'); out[10].save('/tmp/hero-new-10.png')

import os,subprocess
os.makedirs('/tmp/hf',exist_ok=True)
for i,o in enumerate(sm): o.save(f'/tmp/hf/f{i:02d}.png')
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','7.14','-i','/tmp/hf/f%02d.png','-vf','split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle','-loop','0','confirmation-hero-2027-v2.gif'],check=True)
