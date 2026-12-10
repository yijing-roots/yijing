import cv2, numpy as np, pymupdf, json, sys
S='/src/compartilhado/iching/srcmat/'
d=pymupdf.open(S+'mawangdui-hi.pdf')
MAP={'M_7209周易（展）－1.JPG':14,'M_7209周易（展）－2.JPG':15,'M_7209－11.JPG':16,'M_7209－3.JPG':17,'M_7209－10.JPG':18,'M_7209－8.JPG':19,'M_7209－1.JPG':20,'M_7209－12.JPG':21,'M_7209－9.JPG':22,'M_7209－5.JPG':23,'M_7209－2.JPG':24,'M_7209－7.JPG':25}
DPI=int(sys.argv[1]) if len(sys.argv)>1 else 120; SC=float(sys.argv[2]) if len(sys.argv)>2 else 0.3
sift=cv2.SIFT_create(8000); bf=cv2.BFMatcher()
out={}
for f,p in MAP.items():
    pix=d[p-1].get_pixmap(dpi=DPI,colorspace=pymupdf.csGRAY)
    z=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width); z=cv2.GaussianBlur(z,(5,5),0)
    im=cv2.imread(S+'web-found/mawangdui-hnmuseum/'+f,cv2.IMREAD_GRAYSCALE)
    H0,W0=im.shape; ims=cv2.resize(im,(int(W0*SC),int(H0*SC)),interpolation=cv2.INTER_AREA)
    ims=cv2.createCLAHE(2.0,(8,8)).apply(ims)
    kz,dz=sift.detectAndCompute(z,None); km,dm=sift.detectAndCompute(ims,None)
    m=bf.knnMatch(dz,dm,k=2); g=[a for a,b in m if a.distance<0.8*b.distance]
    src=np.float32([kz[a.queryIdx].pt for a in g]); src/= [pix.width,pix.height]
    dst=np.float32([km[a.trainIdx].pt for a in g])/SC
    H,mask=cv2.findHomography(src,dst,cv2.RANSAC,25.0)
    n=int(mask.sum()); err=None
    out[f]={'page':p,'H':H.tolist(),'inliers':n}
    print(f,p,len(g),n)
json.dump(out,open('/home/machina/.claude/jobs/093c431c/tmp/hn/hom.json','w'),ensure_ascii=False,indent=0)
