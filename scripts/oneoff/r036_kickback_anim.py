import cv2,numpy as np,sys,math,subprocess
R='/home/claude/reels-media/'
s=cv2.imread(R+'images/gemini/r036_kickback_start.jpg');e=cv2.imread(R+'images/gemini/r036_kickback_end.jpg')
S=cv2.imread('/tmp/r036/S.png',0);K=cv2.imread('/tmp/r036/K.png',0)
H,W=e.shape[:2]
hsv=cv2.cvtColor(e,cv2.COLOR_BGR2HSV)
PU=((hsv[...,0]>115)&(hsv[...,0]<165)&(hsv[...,1]>60)&(hsv[...,2]>35)).astype(np.uint8)*255
PU[:1250]=0;PU[1600:]=0;PU[:,700:]=0
PU=cv2.morphologyEx(PU,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
PU=cv2.dilate(PU,np.ones((3,3),np.uint8))
cv2.imwrite('/tmp/r036/PU.png',PU)
d=(cv2.absdiff(s,e).max(axis=2)>35).astype(np.uint8)*255
# base: end image, kicking leg -> start background
base=e.copy();base[K>0]=s[K>0]
# remove end cable: thin diff pixels along ankle->pulley corridor, outside S
cor=np.zeros((H,W),np.uint8);cv2.line(cor,(130,1925),(815,2118),255,40)
C=cv2.bitwise_and(d,cor);C[S>0]=0;C=cv2.dilate(C,np.ones((5,5),np.uint8))
# also remove start cable/strap remnants that came in with K (none expected)
base=cv2.inpaint(base,C,6,cv2.INPAINT_TELEA)
# leg layer from standing leg
core=cv2.erode(S,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
alpha=cv2.GaussianBlur(core,(5,5),0).astype(np.float32)/255
sil=cv2.dilate(core,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
leg=(e.astype(np.float32)*0.86)  # far leg slightly darker
# ankle strap on the copy
ys,xs=np.nonzero(S[2100:2170]);ay0=2112;ay1=2158
row=S[2135];xl=np.nonzero(row)[0];x0,x1=xl.min()+4,xl.max()-4
strap=np.zeros((H,W),np.uint8);cv2.rectangle(strap,(x0,ay0),(x1,ay1),255,-1);strap&=core
leg[strap>0]=(38,38,42)
cv2.line(leg,(x0,ay0+3),(x1,ay0+3),(80,80,85),2)
attach=np.array([x1-6,(ay0+ay1)/2])
pivot=np.array([368.0,1415.0]);dx,dy=34,-26
pulley=np.array([812.0,2118.0])
def frame(theta):
    out=base.astype(np.float32)
    M=cv2.getRotationMatrix2D((float(pivot[0]),float(pivot[1])),-theta,1.0)
    M[0,2]+=dx;M[1,2]+=dy
    w=lambda img,f=cv2.INTER_LINEAR:cv2.warpAffine(img,M,(W,H),flags=f)
    a=w(alpha);sl=w(sil.astype(np.float32)/255);L=w(leg)
    ap=M@np.array([attach[0],attach[1],1.0])
    # dark silhouette (outline) then leg
    out=out*(1-sl[...,None]*0.9)+np.array([20,20,24])*sl[...,None]*0.9
    out=out*(1-a[...,None])+L*a[...,None]
    o=out.astype(np.uint8)
    cv2.line(o,tuple(int(v) for v in ap),tuple(int(v) for v in pulley),(30,30,32),5,cv2.LINE_AA)
    cv2.line(o,tuple(int(v) for v in ap),tuple(int(v) for v in pulley),(70,70,75),2,cv2.LINE_AA)
    bp=ap+(pulley-ap)*0.07
    cv2.circle(o,tuple(int(v) for v in bp),11,(25,25,28),-1,cv2.LINE_AA)
    # standing leg back on top
    sa=cv2.GaussianBlur(S,(3,3),0).astype(np.float32)[...,None]/255
    sa=np.maximum(sa,cv2.GaussianBlur(PU,(3,3),0).astype(np.float32)[...,None]/255)
    o=(o*(1-sa)+e*sa).astype(np.uint8)
    return o,ap
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='test':
        tiles=[]
        for th in [0,10,20,32]:
            o,ap=frame(th);print(th,ap)
            tiles.append(cv2.resize(o[1300:2450,0:1000],(400,460)))
        cv2.imwrite('/tmp/r036/kb_test.jpg',np.hstack(tiles))
    else:
        fps=30;n=150;TH=float(sys.argv[2])
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',sys.argv[3]],stdin=subprocess.PIPE)
        for i in range(n):
            t=i/(n-1);t=t*t*(3-2*t)
            o,_=frame(TH*t)
            p.stdin.write(cv2.resize(o,(1080,1920),interpolation=cv2.INTER_AREA).tobytes())
        p.stdin.close();p.wait()
