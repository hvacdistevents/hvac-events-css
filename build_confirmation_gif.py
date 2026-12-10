import cv2, numpy as np, os, math, subprocess, shutil
SRC='/home/claude/hvac-events-css/dealer-conference-banner-2027-v6.png'
W,H=1200,375
N=36            # frames
FPS=15
big=cv2.imread(SRC)                       # 3200x1000 BGR
S=3200/1600.0                             # scale from 1600-wide coordinates
# ---- fan icons: lift them out, inpaint the hole, spin the sprite
icons=[(1131,148),(1131,189),(1131,230),(1131,271)]
base_big=big.copy()
sprites=[]
hsv=cv2.cvtColor(big,cv2.COLOR_BGR2HSV)
half=34
inp_mask=np.zeros(big.shape[:2],np.uint8)
for (cx,cy) in icons:
    cx,cy=int(cx*S),int(cy*S)
    box=big[cy-half:cy+half,cx-half:cx+half].copy()
    hb=hsv[cy-half:cy+half,cx-half:cx+half]
    # icon = bright or saturated pixels versus the dark navy field
    m=((hb[...,2]>175)|((hb[...,1]>110)&(hb[...,2]>110))).astype(np.uint8)*255
    yy,xx=np.mgrid[0:2*half,0:2*half]; m[((yy-half)**2+(xx-half)**2)>27**2]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    # keep only the blob nearest the center
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m)
    c=lab[half,half]
    if c==0:
        d=[(abs(st[i,0]+st[i,2]/2-half)+abs(st[i,1]+st[i,3]/2-half),i) for i in range(1,n)]
        c=min(d)[1]
    keep[lab==c]=255
    alpha=cv2.GaussianBlur(keep,(3,3),0)
    sprites.append((box,alpha,(cx,cy)))
    hole=np.zeros_like(inp_mask); hole[cy-half:cy+half,cx-half:cx+half]=cv2.dilate(keep,np.ones((7,7),np.uint8))
    inp_mask|=hole
base_big=cv2.inpaint(base_big,inp_mask,5,cv2.INPAINT_TELEA)
base=cv2.resize(base_big,(W,H),interpolation=cv2.INTER_AREA)
k=W/3200.0
def spin(box,alpha,ang):
    M=cv2.getRotationMatrix2D((half,half),ang,1.0)
    b=cv2.warpAffine(box,M,(2*half,2*half),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    a=cv2.warpAffine(alpha,M,(2*half,2*half),flags=cv2.INTER_CUBIC)
    return b,a
def paste(img,b,a,cx,cy):
    sz=max(2,int(round(2*half*k)))
    bs=cv2.resize(b,(sz,sz),interpolation=cv2.INTER_AREA).astype(np.float32)
    as_=cv2.resize(a,(sz,sz),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255.0
    x0=int(round(cx*k-sz/2)); y0=int(round(cy*k-sz/2))
    roi=img[y0:y0+sz,x0:x0+sz].astype(np.float32)
    img[y0:y0+sz,x0:x0+sz]=(roi*(1-as_)+bs*as_).astype(np.uint8)
# ---- airflow pulses (follow the banner's sweeping streaks)
SKY=np.array([238,195,140],np.float32)   # BGR
GOLD=np.array([106,175,212],np.float32)
curves=[]
rng=np.random.RandomState(7)
for i in range(11):
    y0=H*(0.78+0.30*rng.rand())
    x0=-40+rng.rand()*120
    rise=H*(0.55+0.35*rng.rand())
    curves.append(dict(y0=y0,x0=x0,L=W*(1.05+0.1*rng.rand()),rise=rise,ph=rng.rand(),spd=1 if i%3 else 1,col=GOLD if i%4==0 else SKY,w=0.07+0.05*rng.rand(),amp=0.55+0.35*rng.rand()))
def pt(c,t):
    x=c['x0']+t*c['L']
    y=c['y0']-c['rise']*(t**1.5)
    return x,y
def pulses(f):
    lay=np.zeros((H*2,W*2,3),np.float32)           # 2x supersample for smooth hairlines
    for c in curves:
        tc=((f/N)+c['ph'])%1.0*1.3-0.15
        pts=[]
        for t in np.linspace(max(0,tc-0.25),min(1,tc+0.25),48):
            x,y=pt(c,t); a=math.exp(-((t-tc)/c['w'])**2)*c['amp']
            pts.append((x*2,y*2,a))
        for (x1,y1,a1),(x2,y2,a2) in zip(pts[:-1],pts[1:]):
            a=(a1+a2)/2
            if a<0.03: continue
            col=tuple(float(v) for v in c['col']*a/255.0)
            cv2.line(lay,(int(x1),int(y1)),(int(x2),int(y2)),col,2,cv2.LINE_AA)
    lay=cv2.resize(lay,(W,H),interpolation=cv2.INTER_AREA)
    return lay
# glint along the gold rule + shine over the "Free to attend" pill
rule=(int(80*0.75),int(355*0.75),int(340*0.75))     # x0,y,x1 in 1200 space
pill=(int(1120*0.75),int(310*0.75),int(1520*0.75),int(367*0.75))
def glint(img,f):
    t=(f/N)
    # gold rule glint: sweeps left to right once per loop
    gx=rule[0]+(rule[2]-rule[0])*t
    for dx in range(-26,27):
        x=int(gx+dx)
        if rule[0]<=x<=rule[2]:
            a=math.exp(-(dx/11.0)**2)*0.9
            for dy in (-1,0,1):
                y=rule[1]+dy
                img[y,x]=np.clip(img[y,x].astype(np.float32)*(1-a)+np.array([255,245,225])*a,0,255).astype(np.uint8)
    # pill shine: diagonal sweep in the second half of the loop
    u=(t-0.45)/0.4
    if 0<=u<=1:
        x0,y0,x1,y1=pill
        cx=x0-30+(x1-x0+60)*u
        ys,xs=np.mgrid[y0:y1,x0:x1]
        d=(xs-cx)-(ys-y0)*0.6
        a=np.exp(-(d/16.0)**2)*0.28
        reg=img[y0:y1,x0:x1].astype(np.float32)
        reg=reg+(255-reg)*a[...,None]
        img[y0:y1,x0:x1]=np.clip(reg,0,255).astype(np.uint8)
    # soft breathing glow on the pill border
    br=0.5+0.5*math.sin(2*math.pi*t)
    x0,y0,x1,y1=pill
    cv2.rectangle(img,(x0,y0),(x1,y1),(int(140+60*br),int(120+50*br),int(60+30*br)),1,cv2.LINE_AA)
os.makedirs('frames',exist_ok=True)
for f in os.listdir('frames'): os.remove('frames/'+f)
for f in range(N):
    img=base.copy()
    lay=pulses(f)
    img=np.clip(img.astype(np.float32)+lay*255*0.75,0,255).astype(np.uint8)
    for i,(box,alpha,(cx,cy)) in enumerate(sprites):
        ang=-360.0*f/N*(1 if i%2==0 else -1)
        b,a=spin(box,alpha,ang)
        paste(img,b,a,cx,cy)
    glint(img,f)
    cv2.imwrite('frames/f%03d.png'%f,img)
print('frames done')
