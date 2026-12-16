import cv2, numpy as np, glob, math
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/google-fonts/'
W,H=3200,1100
L,R,DY=170,-170,50
# background: airflow streaks, cropped to banner ratio
bg=cv2.imread('airflow-bg-2027.jpg')
crop=bg[330:330+int(1728*H/W),:]
bgr=cv2.resize(crop,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
x=np.linspace(0,1,W)[None,:,None]
dark=np.clip(0.80-0.80*(x/0.66),0.0,0.80)+0.12   # strong left shade for text, light on right
base=np.array([40,20,8],np.float32)  # deep navy (BGR)
bgr=bgr*(1-dark)+base*dark
bgr=np.clip(bgr,0,255).astype(np.uint8)
# real logo, lifted from v8 as white-on-alpha
v8=cv2.imread('dealer-conference-banner-2027-v8.png')
x0,y0,x1,y1=150,92,560,205
lg=v8[y0:y1,x0:x1].astype(np.float32)
lum=lg.max(axis=2)
a=np.clip((lum-70)/150,0,1)
img=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)).convert('RGBA')
logo=np.dstack([np.full(a.shape+(3,),255,np.uint8),(a*255).astype(np.uint8)])
img.alpha_composite(Image.fromarray(logo,'RGBA'),(x0+L,y0+DY))
d=ImageDraw.Draw(img)
bold=ImageFont.truetype(F+'Poppins-Bold.ttf',104)
it=ImageFont.truetype(glob.glob(F+'Lora*Italic*')[0],64)
it2=ImageFont.truetype(glob.glob(F+'Lora*Italic*')[0],58)
d.text((160+L,318+DY),'You’re invited to the',font=it2,fill='white')
d.text((160+L,388+DY),'HVAC Distributors',font=bold,fill='white')
d.text((160+L,498+DY),'Annual Conference',font=bold,fill='white')
d.text((160+L,616+DY),'& Trade Show',font=it,fill=(150,205,240))
d.rectangle((160+L,712+DY,680+L,715+DY),fill=(232,185,80))
d.text((160+L,750+DY),'March 11–12, 2027',font=ImageFont.truetype(F+'Poppins-Bold.ttf',66),fill='white')
med=ImageFont.truetype(F+'Poppins-Medium.ttf',30)
x_=160+L
for ch in 'LANCASTER MARRIOTT AT PENN SQUARE · LANCASTER, PA':
    d.text((x_,860+DY),ch,font=med,fill=(235,240,248)); x_+=d.textlength(ch,font=med)+5.5
# pinwheel icons (4 blades), supersampled
def fan(cx,cy,r,col):
    S=4; L=Image.new('RGBA',(int(2*r*S),int(2*r*S)),(0,0,0,0)); g=ImageDraw.Draw(L); c=r*S
    for k in range(4):
        t=k*math.pi/2
        pts=[]
        for (u,v) in [(0,0),(0.95,-0.12),(1.0,0.10),(0.55,0.34)]:
            pts.append((c+(u*math.cos(t)-v*math.sin(t))*c*0.92, c+(u*math.sin(t)+v*math.cos(t))*c*0.92))
        g.polygon(pts,fill=col)
    g.ellipse((c-0.12*c,c-0.12*c,c+0.12*c,c+0.12*c),fill=(255,255,255,255))
    L=L.resize((int(2*r),int(2*r)),Image.LANCZOS)
    img.alpha_composite(L,(int(cx-r),int(cy-r)))
blue=(122,190,238,255); gold=(244,184,64,255)
bf=ImageFont.truetype(F+'Poppins-Bold.ttf',46)
for i,(t,col) in enumerate([('Economist keynote',blue),('Practical breakouts',gold),('Show-only deals',blue),('Dinner & dealer awards',gold)]):
    cy=298+DY+i*82
    fan(2262+R,cy,26,col)
    d.text((2318+R,cy-34),t,font=bf,fill='white')
# pill
pill=Image.new('RGBA',(W,H),(0,0,0,0)); pd=ImageDraw.Draw(pill)
pd.rounded_rectangle((2240+R,622+DY,3032+R,734+DY),radius=26,fill=(20,48,90,150),outline=(120,170,225,120),width=3)
img.alpha_composite(pill)
d=ImageDraw.Draw(img)
tw=d.textlength('Free to attend.',font=bf)
d.text((2636+R-tw/2,654+DY),'Free to attend.',font=bf,fill='white')
img.convert('RGB').save('dealer-conference-card-2027.png')
