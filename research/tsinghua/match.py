import cv2, numpy as np, pymupdf, glob, os
S='/src/compartilhado/iching/srcmat/'
d=pymupdf.open(S+'mawangdui-hi.pdf')
def zpage(p,dpi=100):
    pix=d[p-1].get_pixmap(dpi=dpi,colorspace=pymupdf.csGRAY)
    a=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
    return cv2.GaussianBlur(a,(5,5),0)
sift=cv2.SIFT_create(4000)
Z={p:sift.detectAndCompute(zpage(p),None) for p in range(14,26)}
fs=sorted(glob.glob(S+'web-found/mawangdui-hnmuseum/M_7209－*.JPG')+glob.glob(S+'web-found/mawangdui-hnmuseum/M_7209周易*.JPG'))
bf=cv2.BFMatcher()
for f in fs:
    im=cv2.imread(f,cv2.IMREAD_GRAYSCALE); im=cv2.resize(im,(1020,1360),interpolation=cv2.INTER_AREA)
    k,des=sift.detectAndCompute(im,None)
    res=[]
    for p,(kz,dz) in Z.items():
        m=bf.knnMatch(des,dz,k=2); g=[a for a,b in m if a.distance<0.75*b.distance]
        if len(g)<8: res.append((0,p)); continue
        src=np.float32([k[a.queryIdx].pt for a in g]); dst=np.float32([kz[a.trainIdx].pt for a in g])
        H,mask=cv2.findHomography(src,dst,cv2.RANSAC,5.0)
        res.append((int(mask.sum()) if mask is not None else 0,p))
    res.sort(reverse=True); print(os.path.basename(f),res[:3])
