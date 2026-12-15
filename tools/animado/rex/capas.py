"""Separa el REX oficial en fondo, mandíbula y dientes de arriba. Uso: python3 capas.py original.png"""
import cv2,numpy as np,sys,pathlib
O=pathlib.Path(__file__).parent;a=cv2.imread(sys.argv[1],-1);H,W=a.shape[:2];s=4
def poly(p,f=1.6):
    m=np.zeros((H*s,W*s),np.uint8);cv2.fillPoly(m,[np.int32(np.array(p)*s)],255);m=cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA);return cv2.GaussianBlur(m,(0,0),f).astype(float)/255
borde=[(838,420),(843,480),(843,545),(836,592),(815,622),(780,652),(740,674),(690,704),(655,732),(622,762),(602,786),(575,808),(540,826),(500,835),(460,829),(430,811),(408,782),(401,748),(400,712),(404,688),(412,664),(430,648),(440,628),(450,604),(460,578)]
arriba=[(470,566),(500,562),(530,545),(590,530),(640,530),(655,545),(645,588),(662,580),(702,538),(727,500),(762,468),(792,434),(815,418)]
j=poly(borde+arriba)
jaw=a.copy();jaw[...,3]=(a[...,3]*j).astype(np.uint8);cv2.imwrite(str(O/'mandibula.png'),jaw)
d=poly(borde+arriba,1.2);d=cv2.dilate(d,np.ones((5,5)))[...,None]
cu=np.roll(a[...,:3].astype(float),(-105,-75),(0,1))*.5 # textura del cuello, en sombra, bajo la mandíbula
xs=np.clip((np.arange(W)-615)/45,0,1)[None,:,None];ys=np.clip((np.arange(H)-520)/60,0,1)[:,None,None];re=cu*xs*ys+np.array([12,13,13])*(1-xs*ys)
b=a.astype(float);b[...,:3]=b[...,:3]*(1-d)+re*d;cv2.imwrite(str(O/'fondo.png'),b.astype(np.uint8))
labio=poly([(300,375),(842,375),(842,412),(800,412),(770,438),(735,456),(690,458),(655,448),(628,450),(605,480),(580,497),(540,505),(490,506),(430,500),(370,502),(340,520),(335,556),(316,540),(306,470)])
banda=poly([(336,500),(345,590),(364,606),(394,608),(424,606),(446,592),(462,576),(470,556),(492,564),(530,564),(566,548),(584,534),(602,508),(618,494),(630,470),(630,440),(336,440)],.8)
g=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY).astype(float)
t=cv2.dilate((np.clip((g-70)/50,0,1)*255).astype(np.uint8),np.ones((7,7)));t=cv2.GaussianBlur(t,(0,0),1.1)/255.
u=np.maximum(labio,banda*t);up=a.copy();up[...,3]=(a[...,3]*u).astype(np.uint8);cv2.imwrite(str(O/'superior.png'),up)
# rayos y anillo (para el parpadeo) y las X de los lentes
hsv=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2HSV);m=((hsv[...,1]>150)&(hsv[...,2]>150)).astype(np.uint8)*255
out=np.ones((H,W),np.uint8)*255;cv2.fillPoly(out,[np.int32([(300,180),(560,0),(960,0),(960,330),(1010,680),(1080,860),(1010,1010),(370,1020),(560,840),(400,790),(400,640),(330,560),(300,400)])],0)
r=a.copy();r[...,3]=cv2.GaussianBlur(cv2.bitwise_and(m,out),(0,0),1)*(a[...,3]>0);cv2.imwrite(str(O/'rayos.png'),r)
x=((g>165)&(hsv[...,1]<70)).astype(float)*np.maximum(poly([(350,285),(430,285),(430,375),(350,375)]),poly([(555,245),(670,245),(670,355),(555,355)]))
e=np.zeros((H,W,4),np.uint8);e[...,:3]=(255,255,255);e[...,3]=cv2.GaussianBlur((x*255).astype(np.uint8),(0,0),.8);cv2.imwrite(str(O/'equis.png'),e)
