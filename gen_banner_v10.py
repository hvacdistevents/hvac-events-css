import cv2, numpy as np, glob, math
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/google-fonts/'
W,H=3200,1000
# --- foreground: transparent, text/logo/icons + left shade for legibility
x=np.linspace(0,1,W)[None,:]
a=np.clip(0.86-0.86*(x/0.60),0,0.86); a=np.repeat(a,H,axis=0)
fg=np.zeros((H,W,4),np.uint8); fg[...,0]=8; fg[...,1]=16; fg[...,2]=34; fg[...,3]=(a*255).astype(np.uint8)
img=Image.fromarray(fg,'RGBA')
v8=cv2.imread('dealer-conference-banner-2027-v8.png')
x0,y0,x1,y1=150,92,560,205
lum=v8[y0:y1,x0:x1].astype(np.float32).max(axis=2)
al=np.clip((lum-70)/150,0,1)
logo=np.dstack([np.full(al.shape+(3,),255,np.uint8),(al*255).astype(np.uint8)])
img.alpha_composite(Image.fromarray(logo,'RGBA'),(x0,y0))
d=ImageDraw.Draw(img)
bold=ImageFont.truetype(F+'Poppins-Bold.ttf',104)
lora=glob.glob(F+'Lora*Italic*')[0]
d.text((160,318),'You’re invited to the',font=ImageFont.truetype(lora,58),fill='white')
d.text((160,388),'HVAC Distributors',font=bold,fill='white')
d.text((160,498),'Annual Conference',font=bold,fill='white')
d.text((160,616),'& Trade Show',font=ImageFont.truetype(lora,64),fill=(150,205,240))
d.rectangle((160,712,680,715),fill=(232,185,80))
d.text((160,750),'March 11–12, 2027',font=ImageFont.truetype(F+'Poppins-Bold.ttf',66),fill='white')
med=ImageFont.truetype(F+'Poppins-Medium.ttf',30); x_=160
for ch in 'LANCASTER MARRIOTT AT PENN SQUARE · LANCASTER, PA':
    d.text((x_,860),ch,font=med,fill=(235,240,248)); x_+=d.textlength(ch,font=med)+5.5
def fan(cx,cy,r,col):
    S=4; L=Image.new('RGBA',(int(2*r*S),int(2*r*S)),(0,0,0,0)); g=ImageDraw.Draw(L); c=r*S
    for k in range(4):
        t=k*math.pi/2
        pts=[(c+(u*math.cos(t)-v*math.sin(t))*c*0.92, c+(u*math.sin(t)+v*math.cos(t))*c*0.92) for (u,v) in [(0,0),(0.95,-0.14),(1.0,0.12),(0.55,0.36)]]
        g.polygon(pts,fill=col)
    g.ellipse((c-0.12*c,c-0.12*c,c+0.12*c,c+0.12*c),fill=(255,255,255,255))
    L=L.resize((int(2*r),int(2*r)),Image.LANCZOS); img.alpha_composite(L,(int(cx-r),int(cy-r)))
blue=(122,190,238,255); gold=(244,184,64,255)
bf=ImageFont.truetype(F+'Poppins-Bold.ttf',46)
# soft panel behind the right-hand list so it reads over bright streaks
pan=Image.new('RGBA',(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pan)
pd.rounded_rectangle((2200,240,3060,590),radius=40,fill=(6,14,30,110))
pd.rounded_rectangle((2240,622,3032,734),radius=26,fill=(20,48,90,170),outline=(120,170,225,130),width=3)
img.alpha_composite(pan); d=ImageDraw.Draw(img)
for i,(t,col) in enumerate([('Economist keynote',blue),('Practical breakouts',gold),('Show-only deals',blue),('Dinner & dealer awards',gold)]):
    cy=298+i*82; fan(2262,cy,26,col); d.text((2318,cy-34),t,font=bf,fill='white')
tw=d.textlength('Free to attend.',font=bf); d.text((2636-tw/2,654),'Free to attend.',font=bf,fill='white')
img.save('banner-fg-2027.png',optimize=False)
# --- flowing layers: tile [A | flipH(A) | A] so a 2-tile shift loops seamlessly
bg=cv2.imread('airflow-bg-2027.jpg')
def layer(y0,name,q):
    s=cv2.resize(bg[y0:y0+540,:],(1600,500),interpolation=cv2.INTER_AREA)
    s=cv2.convertScaleAbs(s,alpha=1.15,beta=0)
    out=np.hstack([s,s[:,::-1],s])
    cv2.imwrite(name,out,[cv2.IMWRITE_JPEG_QUALITY,q])
layer(110,'flow-a-2027.jpg',72); layer(560,'flow-b-2027.jpg',68)
