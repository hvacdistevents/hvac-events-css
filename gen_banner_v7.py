import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/google-fonts/'
src=cv2.imread('dealer-conference-banner-2027-v6.png')
H,W=src.shape[:2]
def mask_rect(x0,y0,x1,y1,thr=105):
    m=np.zeros((H,W),np.uint8)
    sub=src[y0:y1,x0:x1]
    lum=sub.max(axis=2)
    m[y0:y1,x0:x1]=(lum>thr).astype(np.uint8)*255
    return cv2.dilate(m,np.ones((13,13),np.uint8))
m0=None
m=mask_rect(150,385,1760,640)|mask_rect(1700,380,2050,560,78)|mask_rect(2296,425,2860,495,150)
big=np.zeros((H,W),np.uint8); big[395:600,1180:2190]=255
out=cv2.inpaint(src,m,9,cv2.INPAINT_TELEA)
# second pass: smooth the ghost zone, keep streak texture via heavy-radius inpaint then blend
o2=cv2.inpaint(out,big,25,cv2.INPAINT_TELEA)
al=cv2.GaussianBlur(big,(0,0),40).astype(np.float32)/255
al=np.clip(al*1.6,0,1)[...,None]
out=(o2*al+out*(1-al)).astype(np.uint8)
img=Image.fromarray(cv2.cvtColor(out,cv2.COLOR_BGR2RGB)).convert('RGB')
d=ImageDraw.Draw(img)
bold=ImageFont.truetype(F+'Poppins-Bold.ttf',104)
d.text((160,388),'HVAC Distributors',font=bold,fill='white')
d.text((160,498),'Annual Conference',font=bold,fill='white')

import glob
lf=[f for f in glob.glob(F+'Lora*Italic*')]
it=ImageFont.truetype(lf[0],64)
d.text((160,616),'& Trade Show',font=it,fill=(150,205,240))
sb=ImageFont.truetype(F+'Poppins-Bold.ttf',44)
d.text((2312,433),'Show-only deals',font=sb,fill='white')
img.save('dealer-conference-banner-2027-v7.png')
