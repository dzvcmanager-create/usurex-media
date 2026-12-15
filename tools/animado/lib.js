const P='#ED0A84',L='#C6EA12',K='#17131c',C='#F6F2EA',G='#b9b2a6';
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),pr=(t,a,d)=>cl((t-a)/d),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,out=x=>1-Math.pow(1-x,4);
const sp=(t,a,d=.7)=>{const u=(t-a)/d;return u<=0?0:u>=1?1:1-Math.exp(-6.5*u)*Math.cos(8.5*u)*(1-u)}; // resorte suave
const g=(tr,h,o=1)=>`<g transform="${tr}" opacity="${o}">${h}</g>`;
const T=(x,y,s,c,v,f='U',o='')=>`<text x="${x}" y="${y}" font-size="${s}" fill="${c}" style="font-family:${f}${f=='A'?';font-weight:400':''}" ${o}>${v}</text>`;
const sube=(t,a,h,dy=46)=>{const k=out(pr(t,a,.5));return k?g(`translate(0 ${(1-k)*dy})`,h,k):''};
const pop=(t,a,x,y,h,d=.7)=>{const k=sp(t,a,d);return t>a?g(`translate(${x} ${y}) scale(${Math.max(0,k)})`,h,cl((t-a)*9)):''};
const chip=(t,a,v,bg,c)=>sube(t,a,`<rect x="84" y="150" width="${(mc.font='800 36px I',mc.measureText(v).width+v.length+60)}" height="66" rx="33" fill="${bg}"/>`+T(114,195,36,c,v,'I','font-weight="800" letter-spacing="1"'));
const mc=document.createElement('canvas').getContext('2d'),W=(v,z)=>(mc.font=`400 ${z}px A`,mc.measureText(v).width);
// etiqueta colgante de precio
const tag=(x,y,r,bg,c,v,s=118,w=560,hl=0)=>g(`translate(${x} ${y}) rotate(${r} 0 -150)`,`<path d="M0 -330V-118" stroke="${K}" stroke-width="7" stroke-linecap="round"/><path d="M${-w/2+46} -85 h${w-92} a46 46 0 0 1 46 46 v118 a46 46 0 0 1 -46 46 h${-(w-92)} a46 46 0 0 1 -46 -46 v-118 a46 46 0 0 1 46 -46z" fill="#00000022" transform="translate(12 16)"/><path d="M${-w/2+46} -85 h${w-92} a46 46 0 0 1 46 46 v118 a46 46 0 0 1 -46 46 h${-(w-92)} a46 46 0 0 1 -46 -46 v-118 a46 46 0 0 1 46 -46z" fill="${bg}"/><circle cy="-52" r="15" fill="${K}"/><path d="M-13 -60 Q0 -130 0 -150 Q0 -130 13 -60" fill="none" stroke="${K}" stroke-width="7"/>`+T(0,76,s,c,v,'A','text-anchor="middle" font-weight="400"')+(hl?`<rect x="${-W(v,s)/2+W('$',s)-12}" y="${76-s*.87-16}" width="${W(v[1],s)+24}" height="${s*.87+32}" rx="20" fill="none" stroke="${P}" stroke-width="9" opacity="${hl}"/>`:''));
const ok=(x,y,k=1)=>g(`translate(${x} ${y}) scale(${k})`,`<circle r="50" fill="#1fa35b"/><path d="M-22 2 l15 17 l29 -34" stroke="#fff" stroke-width="13" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`),no=(x,y,k=1)=>g(`translate(${x} ${y}) scale(${k})`,`<circle r="50" fill="#e2304a"/><path d="M-18 -18 L18 18 M18 -18 L-18 18" stroke="#fff" stroke-width="13" stroke-linecap="round"/>`);
const bolas=(t,c)=>[0,1,2,3,4].map(i=>`<circle cx="${[930,120,1010,60,560][i]+Math.sin(t*.7+i)*26}" cy="${[360,900,1250,1600,1800][i]+Math.cos(t*.6+i*2)*30}" r="${[150,90,210,170,120][i]}" fill="${c}"/>`).join('');

// personas: mismo dibujo limpio, distinto personaje
const CAR={pelo:'#5a2f1c',luz:'#73402a',piel:'#e9ab84',som:'#cf8a63',ropa:'#5b2a78',pl:'#d8d0c2',tipo:'mono'},CLI={pelo:'#1f1a1c',luz:'#352c2f',piel:'#c98a5f',som:'#a96c45',ropa:'#2f6fe0',pl:'#1f50ab',tipo:'corto'};
function persona(t,x,y,k,m,mx,my,c,hab=0){
 const bl=((t+.6)%2.9)<.13?.08:1,r=Math.sin(t*1.6)*1.6,b=Math.sin(t*2.1)*4,duda=m=='mal';
 const ojo=cx=>`<g transform="translate(${cx} -8) scale(1 ${bl})"><ellipse rx="21" ry="25" fill="#fff"/><circle cx="${mx*9}" cy="${my*9}" r="13.5" fill="${K}"/><circle cx="${mx*9+5}" cy="${my*9-5}" r="4.5" fill="#fff"/></g><path d="M${cx-23} -30 q23 -16 46 0" stroke="${K}" stroke-width="7" fill="none" stroke-linecap="round"/>`;
 const boca=hab?`<ellipse cy="92" rx="${24+6*hab}" ry="${5+20*hab}" fill="${K}"/>`:m=='feliz'?`<path d="M-42 74 q42 58 84 0z" fill="${K}"/><path d="M-32 78 q32 16 64 0 l-5 8 q-27 12 -54 0z" fill="#fff"/>`:duda?`<path d="M-30 100 q30 -26 60 0" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round"/>`:`<path d="M-30 82 q30 24 60 0" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round"/>`;
 const mono=c.tipo=='mono',lar=c.tipo=='lacio';
 return g(`translate(${x} ${y}) scale(${k})`,`<path d="M-250 800 C-250 330 -190 268 -70 246 L70 246 C190 268 250 330 250 800Z" fill="${c.ropa}"/>
 ${mono?`<path d="M-122 800 V372 q0 -26 26 -26 h192 q26 0 26 26 V800z" fill="${P}"/><path d="M-96 350 L-84 250 M96 350 L84 250" stroke="${P}" stroke-width="22"/><path d="M-60 440 h120 v64 q-60 34 -120 0z" fill="#b70766"/>`:`<path d="M-58 250 L0 330 L58 250" fill="none" stroke="${c.pl}" stroke-width="20" stroke-linejoin="round"/>`}
 <g transform="translate(0 ${b}) rotate(${r+(duda?4:0)} 0 160)">${lar?`<path d="M-146 -20 C-176 -190 -70 -230 0 -226 C86 -230 176 -180 150 -10 C150 70 172 130 184 196 C120 222 92 196 84 150 L-84 150 C-92 196 -120 222 -184 196 C-172 130 -150 70 -146 -20Z" fill="${c.pelo}"/>`:mono?`<circle cy="-226" r="66" fill="${c.pelo}"/><path d="M-136 10 C-160 -190 -70 -214 0 -212 C80 -214 160 -180 136 10Z" fill="${c.pelo}"/>`:`<path d="M-126 -10 C-146 -170 -70 -200 10 -198 C90 -200 146 -150 126 -10Z" fill="${c.pelo}"/>`}
 <path d="M-40 120 h80 v112 q-40 46 -80 0z" fill="${c.som}"/><circle cx="-114" cy="6" r="24" fill="${c.piel}"/><circle cx="114" cy="6" r="24" fill="${c.piel}"/><path d="M-112 -40 C-112 -150 112 -150 112 -40 C112 70 62 150 0 150 C-62 150 -112 70 -112 -40Z" fill="${c.piel}"/><ellipse cx="-70" cy="46" rx="22" ry="14" fill="#f0796c" opacity=".4"/><ellipse cx="70" cy="46" rx="22" ry="14" fill="#f0796c" opacity=".4"/>
 ${ojo(-48)}${ojo(48)}<path d="M-28 ${duda?-66:-56} L-72 ${duda?-48:-52} M28 ${duda?-66:-56} L72 ${duda?-48:-52}" stroke="${c.pelo}" stroke-width="${mono||lar?10:14}" stroke-linecap="round"/><path d="M-4 22 q12 14 -6 22" stroke="${c.som}" stroke-width="7" fill="none" stroke-linecap="round"/>${boca}
 ${mono||lar?`<path d="M-122 -10 C-140 -150 -50 -192 10 -188 C100 -190 138 -110 122 -10 C108 -70 80 -112 10 -118 C-50 -114 -104 -80 -122 -10Z" fill="${c.luz}"/>`:`<path d="M-120 -40 C-132 -160 -40 -196 30 -190 C108 -188 138 -120 120 -40 C112 -76 96 -100 70 -106 C10 -96 -60 -100 -92 -112 C-108 -96 -116 -70 -120 -40Z" fill="${c.luz}"/>`}</g>`)}
// REX: poses oficiales, la boca se mueve con su voz
const boca=t=>{for(const [a,e] of EN){const i=(t-a)*30;if(i>=0&&i<e.length-1){const n=i|0;return e[n]+(e[n+1]-e[n])*(i-n)}}return 0};
const REX=(t,p,x,y,k,rot=0)=>{const a=boca(t),h=p=='explica'?[501,279]:[570,251],im=n=>`<image href="rex/${n}.png" width="1199" height="1312"/>`;
 return g(`translate(${x} ${y+Math.sin(t*2.4)*8-a*12}) rotate(${rot+Math.sin(t*2)*1.4-a*2}) scale(${k})`,`<g transform="translate(-520 -600)">`+(p=='brazos'?im('brazos'):im(p+'_fondo')+`<g transform="rotate(${(1-a)*(p=='explica'?13:10)} ${h})">${im(p+'_mandibula')}</g>`+im(p+'_superior'))+'</g>')};
const entra=(t,a,b,d=.45)=>t<a||t>b+d?0:sp(t,a,.75)*(1-io(pr(t,b,d)));
const globo=(t,a,b,x,y,v,bg=K,c=L,s=46,cola=0)=>{const k=entra(t,a,b,.25);mc.font=`800 ${s}px I`;const w=mc.measureText(v).width+72;return k>0?g(`translate(${x} ${y}) scale(${Math.max(0,k)})`,`<rect x="0" y="${-s*1.15}" width="${w}" height="${s*2}" rx="${s*.8}" fill="${bg}"/><path d="M${w*.5+cola-26} ${s*.8} h56 l-30 40z" fill="${bg}"/>`+T(36,s*.3,s,c,v,'I','font-weight="800"')):''};
const X=(t,a,y,s,c,v)=>sube(t,a,T(84,y,Math.min(s,s*872/W(v,s)),c,v,'A')),Un=(t,a,y,s,c,v)=>{mc.font=`800 ${s}px U`;return sube(t,a,T(84,y,Math.min(s,s*872/mc.measureText(v).width),c,v))};

const LU={pelo:'#2b1c14',luz:'#45301f',piel:'#dd9f74',som:'#bd7c53',ropa:'#1fa79a',pl:'#127a70',tipo:'corto'};
const GEN=[CLI,{...CAR,ropa:'#ffb020',tipo:'lacio'},{...LU,pelo:'#6b3a1e',luz:'#87502c',ropa:'#8d5cf0',pl:'#6a3ecb'},{...CAR,pelo:'#191416',luz:'#33292d',piel:'#b97a52',som:'#985d3a',ropa:'#e8573f',tipo:'lacio'}];

const v=i=>V[i][0],f=i=>V[i][1];
const habla=(t,i)=>t>v(i)&&t<f(i)?.35+.65*Math.abs(Math.sin(t*15)):0;
const bg=(t,c,c2)=>`<rect width="1080" height="1920" fill="${c}"/>${bolas(t,c2)}`,NO='#0c1030',WA='#1fbf63';
const R=(x,y,w,h,r,c,o='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}" ${o}/>`;
const cen=(x,y,s,c,tx,f='A',mx=0)=>T(x,y,mx?Math.min(s,s*mx/W(tx,s)):s,c,tx,f,'text-anchor="middle"');

const est=(t)=>[...Array(26)].map((_,i)=>`<circle cx="${(i*397)%1080}" cy="${(i*263)%1700}" r="${2+i%3}" fill="#fff" opacity="${.25+.35*Math.abs(Math.sin(t*1.5+i))}"/>`).join('');
// lo de escribir: texto en varias líneas dentro de una burbuja
const burb=(t,a,x,y,ls,mia,s=50,w0=0)=>{mc.font=`800 ${s}px I`;const w=w0||Math.max(...ls.map(l=>mc.measureText(l).width))+80,h=ls.length*s*1.32+54;return pop(t,a,mia?x:x,y,R(mia?-w:0,0,w,h,40,mia?'#c9f5a8':'#fff')+(mia?`<path d="M-30 ${h-10} h44 l-30 -44z" fill="#c9f5a8"/>`:`<path d="M30 ${h-10} h-44 l30 -44z" fill="#fff"/>`)+ls.map((l,i)=>T((mia?-w:0)+40,62+i*s*1.32,s,K,l,'I','font-weight="800"')).join(''),.6)};
const dorm=(t,x,y,k,c)=>g(`translate(${x} ${y}) scale(${k})`,R(-330,60,660,150,60,'#e9e4f5')+g(`translate(-70 60) rotate(-84) scale(.62 ${.62+.012*Math.sin(t*2)})`,(()=>{const p=persona(1.05,0,0,1,'normal',0,0,c);return p})().replace(/<g transform="translate\((-?48) -8\)[\s\S]*?<\/g><path d="M(-?\d+) -30 q23 -16 46 0"[^>]*\/>/g,(m,a)=>`<path d="M${+a-22} -4 q22 20 44 0" stroke="${K}" stroke-width="9" fill="none" stroke-linecap="round"/>`))+`<path d="M-20 ${130+Math.sin(t*2)*6} Q160 60 420 120 V330 H-40z" fill="#7a4fe0"/><path d="M-20 ${130+Math.sin(t*2)*6} Q160 60 420 120 v34 Q160 96 -24 ${170+Math.sin(t*2)*6}z" fill="#a58bf2"/>`+[0,1,2].map(i=>{const u=(t*.55+i/3)%1;return T(-120+u*90+Math.sin(u*6)*18,-110-u*190,60+u*50,'#fff','Z','A',`opacity="${Math.sin(u*Math.PI)*.9}"`)}).join(''));

const num=n=>'$'+String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g,'.');
const billete=(x,y,k,c='#1fa35b',o=1,r=0)=>g(`translate(${x} ${y}) rotate(${r}) scale(${k})`,R(-150,-62,300,124,18,c)+R(-136,-48,272,96,12,'none','stroke="#ffffff88" stroke-width="5"')+`<circle r="36" fill="#ffffffcc"/>`+cen(0,22,56,c,'$'),o);
const cora=(x,y,k,c=P,o=1)=>g(`translate(${x} ${y}) scale(${k})`,`<path d="M0 44 C-70 -6 -50 -54 -20 -50 Q-4 -48 0 -28 Q4 -48 20 -50 C50 -54 70 -6 0 44z" fill="${c}"/>`,o);
const seguir=(t,c,y)=>{const sg=t>c+.35;return pop(t,c-.35,500,y,g(`scale(${1-.1*Math.sin(cl((t-c-.35)/.25)*Math.PI)})`,R(-416,-66,832,132,66,sg?K:'#fff')+cen(0,20,54,sg?L:P,sg?'SIGUIENDO ✓':'+ SEGUIR','I').replace('font-family:I"','font-family:I;font-weight:800"')))};
const coment=(t,a,y,tx)=>{const n=Math.round(cl((t-a-.7)/1)*tx.length);return pop(t,a,84,y,`<rect y="-70" width="832" height="140" rx="70" fill="#fff"/><circle cx="74" r="44" fill="${L}"/><circle cx="74" cy="-10" r="15" fill="${K}"/><path d="M46 28 q28 -34 56 0z" fill="${K}"/>`+T(142,16,44,K,n?tx.slice(0,n):'Comenta aquí','I',`font-weight="800" opacity="${n?1:.45}"`))};
const firma=y=>T(84,y,34,'#ffd9ee','@billy.usurex · marketing pa’ no cagarla','I','font-weight="800"');
// cierre fijo: REX lanza un lápiz a la cámara
const cierre=(t,a)=>{const u=pr(t,a+.75,.55),z=u*u;return R(0,0,1080,1920,0,'#0d0d0c')+`<circle cx="540" cy="1230" r="${640+Math.sin(t*5)*20}" fill="${P}" opacity=".3"/><circle cx="540" cy="1230" r="440" fill="${P}" opacity=".4"/>`+Un(t,a-.15,330,72,'#fff','Y POR FAVOR,')+X(t,a+.5,560,230,L,'DEJA DE')+X(t,a+.7,800,260,P,'CAGARLA.')+sube(t,a+.2,T(84,892,40,'#fff','Marketing pa’ no cagarla · @billy.usurex','I','font-weight="800"'))+REX(t,'llamame',560,1600+(1-sp(t,a-.15,.6))*900,1.02)
 +(u>0&&u<1?g(`translate(${300+z*260} ${1380-Math.sin(u*Math.PI)*260+z*500}) rotate(${u*620}) scale(${.5+z*5})`,R(-120,-20,200,40,6,'#ffb020')+R(-150,-20,34,40,8,'#ff8fcb')+`<path d="M80 -20 L130 0 L80 20z" fill="#f3d3a6"/><path d="M114 -7 L130 0 L114 7z" fill="${K}"/>`):'')};
let E,SC,CO;
const correr=(e,s,c)=>{E=e;SC=s;CO=c};
function draw(t){let i=E.findIndex((e,k)=>t<E[k+1]);if(i<0)i=SC.length-1;let h=SC[i](t);const n=E[i+1];
 if(i<SC.length-1&&t>n-.26){const k=io(pr(t,n-.26,.26));h+=i%2?`<rect x="${1080-k*1140}" width="1200" height="1920" rx="60" fill="${CO[i]}"/>`:`<rect y="${1920-k*1980}" width="1080" height="2100" rx="60" fill="${CO[i]}"/>`}
 document.getElementById('s').innerHTML=h}