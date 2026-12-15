"""Convierte una pose de REX a dibujo animado: tintas planas, línea gruesa y trama."""
import cv2,numpy as np
def dibujo(a):
    H,W=a.shape[:2];b=a.copy()
    for _ in range(5): b=cv2.bilateralFilter(b,9,38,7)
    hsv=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(int);h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    col=cv2.morphologyEx(((s>95)&(v>55)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0
    g=cv2.medianBlur(cv2.cvtColor(b,cv2.COLOR_BGR2GRAY),5);g=cv2.GaussianBlur(g,(0,0),1.3).astype(float)
    base=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(float),(0,0),5)
    t=.55*g+.45*base
    tonos=np.array([[20,17,17],[74,66,66],[118,108,106],[168,158,155],[228,224,222]]);cortes=[20,47,80,122]
    n=sum((t>c).astype(int) for c in cortes);o=tonos[n].astype(float)
    yy,xx=np.mgrid[0:H,0:W];p=7;u=((xx+yy)%p-p/2)**2+((xx-yy)%p-p/2)**2
    o[(n==1)&(u<4.2)]=tonos[0];o[(n==2)&(u<2.4)]=tonos[1]
    o[g>172]=(246,248,248)                       # dientes, garras y X limpias
    lin=(g<cv2.GaussianBlur(g,(0,0),7)-17)&(g<95);lin=cv2.morphologyEx(lin.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3)))
    q,lab,st,_=cv2.connectedComponentsWithStats(lin,connectivity=8);lin=(st[lab,4]>70)&(lab>0);o[lin]=(14,12,12)
    lima=col&(h>22)&(h<48);rosa=col&((h>140)|(h<12));m=col&(h>=12)&(h<=22)
    for mk,t3 in((lima|m,[(10,74,60),(16,178,150),(18,234,198),(150,255,240)]),(rosa,[(48,0,84),(104,6,176),(132,10,237),(190,120,255)])):
        k=(v>85).astype(int)+(v>150)+((v>235)&(s<150));o[mk]=np.array(t3)[np.clip(k,0,3)][mk]
    o=cv2.GaussianBlur(cv2.medianBlur(o.astype(np.uint8),3),(0,0),.6);return o
if __name__=='__main__':
    import pathlib;O=pathlib.Path(__file__).parent;r=[cv2.resize(dibujo(cv2.imread(str(O/f'pose_{n}.png'))[...,:3])[:1290],(660,710),interpolation=cv2.INTER_AREA) for n in('brazos','explica','llamame')]
    cv2.imwrite('/tmp/claude-0/-home-claude-usurex-media/3371934d-8a13-51ae-a038-09bed72edd9c/scratchpad/d.png',np.hstack(r))
