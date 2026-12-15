"""Recorta las poses de cuerpo entero y separa la mandíbula. Uso: python3 poses.py"""
import cv2,numpy as np,pathlib,sys
from dibujo import dibujo
D='--dibujo' in sys.argv;X='d_' if D else ''
O=pathlib.Path(__file__).parent;s=4
def poly(P,H,W,f):
    m=np.zeros((H*s,W*s),np.uint8);cv2.fillPoly(m,[np.int32(np.array(P)*s)],255);return cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=cv2.INTER_AREA),(0,0),f).astype(float)/255
J=[(838,420),(843,480),(843,545),(836,592),(815,622),(780,652),(740,674),(690,704),(655,732),(622,762),(602,786),(575,808),(540,826),(500,835),(460,829),(430,811),(408,782),(401,748),(400,712),(404,688),(412,664),(430,648),(440,628),(450,604),(460,578),(470,566),(500,562),(530,545),(590,530),(640,530),(655,545),(645,588),(662,580),(702,538),(727,500),(762,468),(792,434),(815,418)]
L=[(300,375),(842,375),(842,412),(800,412),(770,438),(735,456),(690,458),(655,448),(628,450),(605,480),(580,497),(540,505),(490,506),(430,500),(370,502),(340,520),(335,556),(316,540),(306,470)]
B=[(336,500),(345,590),(364,606),(394,608),(424,606),(446,592),(462,576),(470,556),(492,564),(530,564),(566,548),(584,534),(602,508),(618,494),(630,470),(630,440),(336,440)]
M={'explica':[[.644,0,-16.343],[0,.644,-4.144]],'llamame':[[.64,.142,-8.148],[-.142,.64,81.253]]}
JL=[(x/1.101+143.9,y/1.101) for x,y in [(464,264),(481,300),(490,350),(482,387),(455,417),(420,448),(388,480),(352,530),(331,566),(300,586),(263,588),(236,562),(226,525),(230,495),(238,470),(243,445),(255,418),(285,393),(330,370),(370,360),(380,384),(379,402),(400,372),(420,332),(442,296)]]
for n in('brazos','explica','llamame'):
    a=cv2.imread(str(O/f'pose_{n}.png'))[...,:3];H,W=a.shape[:2];v=a.max(2)
    z=cv2.morphologyEx((v>26).astype(np.uint8)*255,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)));z[-6:]=0;z[:2]=0
    k=cv2.copyMakeBorder(z,1,1,1,1,cv2.BORDER_CONSTANT,value=0);cv2.floodFill(k,None,(0,0),128);al=(k[1:-1,1:-1]!=128).astype(np.uint8)*255
    c,lab,st,_=cv2.connectedComponentsWithStats(al);al[np.isin(lab,[i for i in range(1,c) if st[i,4]<60])]=0
    al=cv2.GaussianBlur(al,(0,0),.9);o0=a;a=dibujo(a) if D else a;cut=np.dstack([a,al])
    if n=='brazos': cv2.imwrite(str(O/(X+'brazos.png')),cut);continue
    m=np.array(M[n]);t=lambda P:cv2.transform(np.float32([P]),m)[0]
    P=JL if n=='llamame' else t(J);j=poly(P,H,W,1.1);w=cut.copy();w[...,3]=(al*j).astype(np.uint8);cv2.imwrite(str(O/f'{X}{n}_mandibula.png'),w)
    d=cv2.dilate(poly(P,H,W,.9),np.ones((5,5)))
    x0,y0=t([(600,500)])[0];xx,yy=np.meshgrid(np.arange(W),np.arange(H));k=np.clip((xx-x0)/30,0,1)*np.clip((yy-y0)/40,0,1)
    cu=np.roll(a.astype(float),(-68,-48),(0,1))*.5;re=cu*k[...,None]+12*(1-k[...,None]);b=cut.copy();b[...,:3]=(a*(1-d[...,None])+re*d[...,None]).astype(np.uint8)
    # bajo el mentón queda aire: ahí el recorte se vacía para no dejar mancha
    aire=np.clip(cv2.GaussianBlur(cv2.dilate((d>.3).astype(np.uint8)*255,np.ones((19,19))),(0,0),1.5)/255.,0,1)*(xx<x0-6)*(yy>t([(500,640)])[0][1]);b[...,3]=(al*(1-aire)).astype(np.uint8);cv2.imwrite(str(O/f'{X}{n}_fondo.png'),b)
    g=cv2.cvtColor(o0,cv2.COLOR_BGR2GRAY).astype(float);e=cv2.GaussianBlur(cv2.dilate((np.clip((g-70)/50,0,1)*255).astype(np.uint8),np.ones((5,5))),(0,0),.8)/255.
    u=np.maximum(poly(t(L),H,W,1.1),poly(t(B),H,W,.6)*e);q=cut.copy();q[...,3]=(al*u).astype(np.uint8);cv2.imwrite(str(O/f'{X}{n}_superior.png'),q)
    print(n,'bisagra %',(t([(810,440)])[0]/[W,H]*100).round(1))
