// ===== VFX de cine para las animaciones USUREX =====
// Partículas deterministas (dependen solo de t), meteorito con estela y brasas, impacto con flash,
// onda expansiva, escombros y polvo, sacudón de cámara, grano de película real y transiciones con zoom + desenfoque + destello.
const Hs=(i,s=0)=>{const x=Math.sin(i*127.1+s*311.7)*43758.5453;return x-Math.floor(x)};
const lerp=(a,b,u)=>a+(b-a)*u, cl01=u=>Math.max(0,Math.min(1,u));
const VDEFS=`<svg width="0" height="0" style="position:absolute"><defs>
<radialGradient id="vMh"><stop offset="0" stop-color="#fff"/><stop offset=".22" stop-color="#fff6d2"/><stop offset=".5" stop-color="#ffb020" stop-opacity=".85"/><stop offset="1" stop-color="#ff4d00" stop-opacity="0"/></radialGradient>
<radialGradient id="vGlow"><stop offset="0" stop-color="#ffa23a" stop-opacity=".95"/><stop offset=".45" stop-color="#ff5a00" stop-opacity=".45"/><stop offset="1" stop-color="#ff3d00" stop-opacity="0"/></radialGradient>
<radialGradient id="vGlowP"><stop offset="0" stop-color="#ff5fb0" stop-opacity=".9"/><stop offset="1" stop-color="#ED0A84" stop-opacity="0"/></radialGradient>
<radialGradient id="vGlowL"><stop offset="0" stop-color="#e4ff6a" stop-opacity=".9"/><stop offset="1" stop-color="#C6EA12" stop-opacity="0"/></radialGradient>
<radialGradient id="vHumo"><stop offset="0" stop-color="#7a7280" stop-opacity=".5"/><stop offset=".6" stop-color="#4d4652" stop-opacity=".22"/><stop offset="1" stop-color="#3a343e" stop-opacity="0"/></radialGradient>
<radialGradient id="vBok"><stop offset="0" stop-color="#ffe2b0" stop-opacity=".9"/><stop offset="1" stop-color="#ffe2b0" stop-opacity="0"/></radialGradient>
<radialGradient id="vVig" cx=".5" cy=".46" r=".75"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".88"/></radialGradient>
<radialGradient id="vVela"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
<linearGradient id="vTr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff3d00" stop-opacity="0"/><stop offset=".6" stop-color="#ff7a1a" stop-opacity=".55"/><stop offset=".9" stop-color="#ffc061" stop-opacity=".95"/><stop offset="1" stop-color="#fff6d2"/></linearGradient>
<linearGradient id="vOro" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6d77a"/><stop offset=".35" stop-color="#9c7424"/><stop offset=".6" stop-color="#e8c25e"/><stop offset="1" stop-color="#6e4f14"/></linearGradient>
<linearGradient id="vBrillo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="vCera" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#cfc4b0"/><stop offset=".4" stop-color="#fbf6ec"/><stop offset="1" stop-color="#b9ad98"/></linearGradient>
<linearGradient id="vChat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0f241c"/><stop offset="1" stop-color="#081510"/></linearGradient>
<linearGradient id="vBeige" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e6dcc3"/><stop offset=".5" stop-color="#cbbf9f"/><stop offset="1" stop-color="#a39677"/></linearGradient>
<linearGradient id="vFoco" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4dc" stop-opacity=".55"/><stop offset="1" stop-color="#fff4dc" stop-opacity="0"/></linearGradient>
<linearGradient id="vBill" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5fbf7a"/><stop offset=".5" stop-color="#2f8a4c"/><stop offset="1" stop-color="#1d6136"/></linearGradient>
<linearGradient id="vGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe7a3"/><stop offset=".55" stop-color="#f2b53a"/><stop offset="1" stop-color="#b9781a"/></linearGradient>
<linearGradient id="vSweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<radialGradient id="vTeal"><stop offset="0" stop-color="#1fbf63" stop-opacity=".45"/><stop offset="1" stop-color="#0b3d2a" stop-opacity="0"/></radialGradient>
<radialGradient id="vRosa"><stop offset="0" stop-color="#ED0A84" stop-opacity=".55"/><stop offset="1" stop-color="#ED0A84" stop-opacity="0"/></radialGradient>
<radialGradient id="vAzul"><stop offset="0" stop-color="#6d7dff" stop-opacity=".45"/><stop offset="1" stop-color="#2b2f7a" stop-opacity="0"/></radialGradient>
<filter id="vSil"><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/></filter>
<filter id="vB3" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="vB8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="vB20" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="20"/></filter>
<filter id="vB45" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="45"/></filter>
<filter id="vZ1"><feGaussianBlur stdDeviation="5"/></filter><filter id="vZ2"><feGaussianBlur stdDeviation="12"/></filter><filter id="vZ3"><feGaussianBlur stdDeviation="24"/></filter>
<filter id="vW1"><feGaussianBlur stdDeviation="22 0"/></filter><filter id="vW2"><feGaussianBlur stdDeviation="55 0"/></filter>
<filter id="vSom" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="30"/></filter>
</defs></svg>`;
document.body.insertAdjacentHTML('afterbegin',VDEFS);

// grano de película real (4 placas de ruido que rotan a 24 fps) + viñeta
const granoCine=(t,o=.13)=>`<image href="vfx/grano${Math.floor(t*24)%4}.png" width="1080" height="1920" preserveAspectRatio="none" opacity="${o}" style="mix-blend-mode:overlay"/>`;
const vineta=(o=1)=>`<rect width="1080" height="1920" fill="url(#vVig)" opacity="${o}"/>`;

// polvo/bokeh flotando en la luz
const polvo=(t,n=26,c='url(#vBok)',seed=1)=>[...Array(n)].map((_,i)=>{const s=Hs(i,seed),x=(Hs(i,seed+2)*1180-50+Math.sin(t*.4+i)*40),y=((Hs(i,seed+3)*2100)-t*(18+s*30))%2100,r=4+Hs(i,seed+4)*16;
  return `<circle cx="${x}" cy="${(y+2100)%2100-90}" r="${r}" fill="${c}" opacity="${.25+.35*Math.sin(t*1.3+i)**2}"/>`}).join('');

// humo lento (capas grandes desenfocadas)
const humo=(t,n=8,y0=1300,seed=5,o=1)=>[...Array(n)].map((_,i)=>{const x=((Hs(i,seed)*1400+t*(12+Hs(i,seed+1)*20))%1500)-200,y=y0+Hs(i,seed+2)*500-t*6,r=260+Hs(i,seed+3)*260;
  return `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#vHumo)" opacity="${o*(.5+.4*Math.sin(t*.5+i))}"/>`}).join('');

// vela realista: cera con volumen, llama que titila con halo
const vela=(t,x,y,k=1,s=0)=>{const f=Math.sin(t*23+s)*.5+Math.sin(t*37+s*2)*.3,fl=1+f*.08;
  return g(`translate(${x} ${y}) scale(${k})`,`<circle cy="-30" r="${330+f*16}" fill="url(#vVela)"/>`+R(-26,0,52,210,10,'url(#vCera)')+`<ellipse cy="2" rx="26" ry="8" fill="#e9e1d1"/>`
   +`<path d="M0 -6 v-16" stroke="#2a221c" stroke-width="3"/><g transform="translate(${f*2} -20) scale(${1/fl} ${fl})"><path d="M0 -70 C18 -40 16 -12 0 0 C-16 -12 -18 -40 0 -70z" fill="#ffb84a" filter="url(#vB3)"/><path d="M0 -46 C9 -28 8 -10 0 -3 C-8 -10 -9 -28 0 -46z" fill="#fff3d0"/></g>`)};

// meteorito: cabeza incandescente, estela con brasas y humo; t0→t1 de (x0,y0) a (x1,y1)
function meteoro(t,t0,t1,x0,y0,x1,y1,k=1){
  if(t<t0)return'';const D=t1-t0,u=cl01((t-t0)/D),e=u**1.6,pos=v=>{const w=cl01(v)**1.6;return [lerp(x0,x1,w),lerp(y0,y1,w)]};
  const ang=Math.atan2(y1-y0,x1-x0),deg=ang*180/Math.PI,[hx,hy]=pos(u),dist=Math.hypot(hx-x0,hy-y0),L=Math.min(dist,1100*k);let h='';
  // humo que queda en la estela
  for(let i=0;i<34;i++){const ts=t0+i/34*D;if(t<ts)continue;const ag=t-ts,lf=1.6+Hs(i,9)*1.2;if(ag>lf)continue;const [sx,sy]=pos((ts-t0)/D),q=ag/lf;
    h+=`<circle cx="${sx+Math.sin(i)*30*q}" cy="${sy-q*60}" r="${(30+q*170)*k}" fill="url(#vHumo)" opacity="${(1-q)*.8}"/>`}
  if(u<1){h+=g(`translate(${hx} ${hy}) rotate(${deg})`,`<path d="M0 ${-60*k} L${-L} -6 L${-L} 6 L0 ${60*k}Z" fill="url(#vTr)" filter="url(#vB20)" opacity=".8"/><path d="M0 ${-26*k} L${-L*.7} -2 L${-L*.7} 2 L0 ${26*k}Z" fill="url(#vTr)" filter="url(#vB3)"/>`
    +`<circle r="${210*k}" fill="url(#vGlow)" opacity=".75"/><circle r="${46*k}" fill="url(#vMh)"/><circle r="${14*k}" fill="#fff"/>`);}
  // brasas que se desprenden
  for(let i=0;i<90;i++){const ts=t0+i/90*D;if(t<ts||ts>t1)continue;const ag=t-ts,lf=.35+Hs(i,3)*.7;if(ag>lf)continue;const [sx,sy]=pos((ts-t0)/D),q=ag/lf,sp=120+Hs(i,4)*380,pa=ang+Math.PI+(Hs(i,5)-.5)*1.4;
    const x=sx+Math.cos(pa)*sp*ag,y=sy+Math.sin(pa)*sp*ag+300*ag*ag,c=q<.3?'#fff2c2':q<.65?'#ffa63a':'#ff4a12';
    h+=`<circle cx="${x}" cy="${y}" r="${(2+Hs(i,6)*6)*(1-q)*k}" fill="${c}" opacity="${1-q*.6}"/>`}
  return h;
}
// impacto: halo, onda expansiva, escombros incandescentes, chispas y polvo. (el flash va aparte con destello())
function impacto(t,ti,x,y,k=1){const ag=t-ti;if(ag<0||ag>3.2)return'';let h='';
  h+=`<circle cx="${x}" cy="${y}" r="${(260+ag*1100)*k}" fill="url(#vGlow)" opacity="${Math.max(0,1-ag/1.1)}"/>`;
  if(ag<.7)h+=`<circle cx="${x}" cy="${y}" r="${ag*1900*k}" fill="none" stroke="#ffe2b0" stroke-width="${40*(1-ag/.7)}" opacity="${1-ag/.7}" filter="url(#vB8)"/>`;
  for(let i=0;i<16;i++){const lf=2.2+Hs(i,21);if(ag>lf)continue;const q=ag/lf,a=Hs(i,22)*6.28,d=(120+Hs(i,23)*500)*k*(1-Math.exp(-ag*2));
    h+=`<circle cx="${x+Math.cos(a)*d}" cy="${y+Math.sin(a)*d*.4-ag*90}" r="${(120+q*320)*k}" fill="url(#vHumo)" opacity="${(1-q)*.45}"/>`}
  for(let i=0;i<70;i++){const a=-Math.PI*(.08+.84*Hs(i,11)),sp=(500+Hs(i,12)*1500)*k,lf=.6+Hs(i,13)*1.2;if(ag>lf)continue;const q=ag/lf,vx=Math.cos(a)*sp,vy=Math.sin(a)*sp,px=x+vx*ag,py=y+vy*ag+1600*ag*ag,c=q<.35?'#fff2c2':q<.7?'#ffa63a':'#ff4a12';
    h+=i%4?`<line x1="${px}" y1="${py}" x2="${px-vx*.025}" y2="${py-(vy+3200*ag)*.025}" stroke="${c}" stroke-width="${(3+Hs(i,14)*4)*(1-q)}" stroke-linecap="round"/>`
      :g(`translate(${px} ${py}) rotate(${ag*600*Hs(i,15)})`,`<path d="M-7 -5 L2 -9 L9 -3 L6 5 L-3 7 L-8 2z" fill="#2a1b14" stroke="#ff8a2a" stroke-width="1.6" transform="scale(${(.7+Hs(i,16)*1.1)*k})"/>`)}
  return h}
const destello=(t,ti,d=.22,c='#fff',m=1)=>{const ag=t-ti;return ag<0||ag>d?'':`<rect width="1080" height="1920" fill="${c}" opacity="${m*(1-ag/d)**1.5}"/>`};
// sacudón de cámara con ruido que decae
const temblor=(t,ti,d=.7,m=26)=>{const ag=t-ti;if(ag<0||ag>d)return [0,0,0];const f=(1-ag/d)**2*m;return [Math.sin(ag*83)*f+Math.sin(ag*131)*f*.5,Math.cos(ag*97)*f*.8,Math.sin(ag*61)*f*.04]};
// texto que entra con revelado por máscara (sube dentro de su caja) y leve escala
const revela=(t,a,y,s,c,v,al='l')=>{if(t<a)return'';const k=io(pr(t,a,.26)),w=Math.min(s,s*912/W(v,s));const x=al=='c'?540-W(v,w)/2:84;
  const id='m'+Math.round(a*1000)+Math.round(y);return `<clipPath id="${id}"><rect x="0" y="${y-w*1.05}" width="1080" height="${w*1.3}"/></clipPath><g clip-path="url(#${id})"><g transform="translate(0 ${(1-k)*w*1.1})">`+T(x,y,w,c,v,'A')+'</g></g>'};

// ---- piezas de escena ----
// rayos de luz girando detrás de un personaje
const rayos=(t,cx,cy,c='#ED0A84',n=14,o=.22)=>g(`translate(${cx} ${cy}) rotate(${t*12})`,[...Array(n)].map((_,i)=>`<path d="M0 0 L${Math.cos(i/n*6.283-.06)*1600} ${Math.sin(i/n*6.283-.06)*1600} L${Math.cos(i/n*6.283+.06)*1600} ${Math.sin(i/n*6.283+.06)*1600}Z" fill="${c}" opacity="${o*(.6+.4*Math.sin(t*2+i))}"/>`).join(''),1)+`<circle cx="${cx}" cy="${cy}" r="700" fill="url(#vRosa)"/>`;
// cono de foco con polvo
const foco=(t,x,y,ang,an=260,lar=1900,o=1)=>g(`translate(${x} ${y}) rotate(${ang})`,`<path d="M-30 0 L30 0 L${an} ${lar} L${-an} ${lar}Z" fill="url(#vFoco)" opacity="${o*(.85+.15*Math.sin(t*9))}" filter="url(#vB20)"/>`);
// destello de lente que barre en horizontal
const flare=(t,a,y,c='#ffd9f0')=>{const u=pr(t,a,.7);if(u<=0||u>=1)return'';const x=-200+u*1480;return `<ellipse cx="${x}" cy="${y}" rx="${700}" ry="10" fill="${c}" opacity="${Math.sin(u*Math.PI)*.8}" filter="url(#vB8)"/><circle cx="${x}" cy="${y}" r="90" fill="url(#vBok)" opacity="${Math.sin(u*Math.PI)}"/>`+[.3,.55,.8].map((k,i)=>`<circle cx="${x+(540-x)*k*2}" cy="${y+(960-y)*k*2}" r="${30+i*26}" fill="${c}" opacity="${Math.sin(u*Math.PI)*.12}"/>`).join('')};
// corte interno con asentamiento: zoom que se asienta + destello breve
const corte=(t,a,h,c='#fff')=>{if(t<a)return h;const k=1-pr(t,a,.28),z=1+.12*k*k;return g(`translate(540 960) scale(${z}) translate(-540 -960)`,h)+(t<a+.14?`<rect width="1080" height="1920" fill="${c}" opacity="${.7*(1-pr(t,a,.14))}"/>`:'')};
// texto con separación RGB (para gritos)
const grito=(t,a,y,s,c,v)=>{if(t<a)return'';const k=pr(t,a,.3),o=(1-k)*14+2;return g(`translate(${-o} 0)`,X(t,a,y,s,'#ff2d55',v),.55*(1-k*.5))+g(`translate(${o} 0)`,X(t,a,y,s,'#22d3ee',v),.45*(1-k*.5))+X(t,a,y,s,c,v)};
// teléfono con chat realista. msgs: [[t, 'i'|'d', texto, hora]]
function telefono(t,msgs){mc.font='600 34px I';let s=`<rect x="-292" y="-572" width="584" height="1144" rx="92" fill="#2a2a31"/><rect x="-282" y="-562" width="564" height="1124" rx="84" fill="#0a0a0d"/>`
  +`<clipPath id="vScr"><rect x="-266" y="-546" width="532" height="1092" rx="70"/></clipPath><g clip-path="url(#vScr)"><rect x="-266" y="-546" width="532" height="1092" fill="url(#vChat)"/>`
  +[...Array(9)].map((_,i)=>`<circle cx="${-200+(i*137)%420}" cy="${-300+(i*251)%900}" r="${40+i%3*20}" fill="#1a3a2c" opacity=".35"/>`).join('')
  +`<rect x="-266" y="-546" width="532" height="190" fill="#163126"/><circle cx="-190" cy="-410" r="36" fill="url(#vGlowP)"/><circle cx="-190" cy="-410" r="30" fill="#ff8a1f"/>`+T(-140,-418,32,'#eafff4','Clienta','I','font-weight="800"')+T(-140,-382,22,'#8fd6b3','en línea','I')+R(-70,-532,140,38,19,'#000');
  let y=-260;for(const [mt,lado,tx,hora] of msgs){const w=Math.min(400,mc.measureText(tx).width+70);
    if(lado=='d'&&t>mt-1&&t<mt){const x=230-150;s+=R(x,y-50,150,80,32,'#1a6b4e')+[0,1,2].map(j=>`<circle cx="${x+40+j*35}" cy="${y-10+Math.sin(t*14-j)*5}" r="9" fill="#bfeedd"/>`).join('');}
    if(t<mt){continue}const k=sp(t,mt,.45),x=lado=='d'?240-w:-240;
    s+=g(`translate(${x+(lado=='d'?w:0)} ${y}) scale(${k}) translate(${lado=='d'?-w:0} 0)`,R(0,-56,w,100,30,lado=='d'?'#1a6b4e':'#23323b')+T(30,4,34,'#f2f7f5',tx,'I','font-weight="600"')+T(w-86,34,18,'#a9c7bb',hora+(lado=='d'?' ✓✓':''),'I'));y+=150}
  return s+`<rect x="-266" y="-546" width="532" height="1092" fill="url(#vBrillo)" opacity=".5" transform="rotate(12)"/></g>`}
// monitor CRT con la página del 2005
function crt(t,a){const fl=.92+.08*Math.sin(t*50)*Math.sin(t*7),cx=-350,cy=-290;
  let s=`<rect x="-470" y="-420" width="940" height="820" rx="70" fill="url(#vBeige)"/><rect x="-470" y="-420" width="940" height="820" rx="70" fill="none" stroke="#7d7259" stroke-width="4"/>`
   +R(-410,-360,820,640,40,'#2d2b26')+`<clipPath id="vCrt"><rect x="-370" y="-320" width="740" height="560" rx="46"/></clipPath><g clip-path="url(#vCrt)" opacity="${fl}"><rect x="-370" y="-320" width="740" height="560" fill="#c0c0c0"/>`
   +R(-370,-320,740,52,0,'#000080')+T(-350,-284,26,'#fff','Mi Empresa - Internet Explorer','I')+cenU(0,-170,84,'#ff00ff','¡¡BIENVENIDOS!!',640)+cen(0,-100,32,'#0000ee','<<< haga click aqui >>>','I')
   +R(-140,-60,280,74,0,'#000')+cen(0,-4,54,'#00ff00','000123','A')+cen(0,60,28,'#17131c','Visitas desde 2005','I')+T(-370+((t-a)*260%740),140,36,'#ff0000','OFERTA!!! OFERTA!!!','U')+cen(0,205,30,'#555','página en construcción','I')
   +[...Array(56)].map((_,i)=>`<rect x="-370" y="${-320+i*10}" width="740" height="4" fill="#000" opacity=".12"/>`).join('')+`<ellipse cx="-120" cy="-180" rx="380" ry="200" fill="#fff" opacity=".1"/>`
   +g(`translate(${120+Math.sin(t*2)*40} ${40+Math.cos(t*1.6)*30})`,`<path d="M0 0 h26 l-13 22 l13 22 h-26 l13 -22z" fill="#fff" stroke="#000" stroke-width="2"/>`)+'</g>'
   +`<rect x="-370" y="-320" width="740" height="560" rx="46" fill="none" stroke="#000" stroke-width="18" opacity=".55" filter="url(#vB8)"/>`+R(-60,330,120,40,8,'#2fdc5c','opacity=".9"')+R(-140,400,280,70,10,'url(#vBeige)')+`<ellipse cy="490" rx="300" ry="40" fill="url(#vBeige)"/>`;
  return s}
// billete que cae girando en 3D
const billete3=(t,i,a,dep)=>{const ph=(t-a)*(1.2+Hs(i,30))+Hs(i,31)*6,u=((t-a)*(.35+Hs(i,32)*.3)+Hs(i,33))%1.2,x=Hs(i,34)*1080+Math.sin(ph)*80,y=-200+u*2100,k=(.6+Hs(i,35)*.8)*dep;
  return g(`translate(${x} ${y}) rotate(${Math.sin(ph*.7)*50+Hs(i,36)*90}) scale(${k} ${k*Math.cos(ph)})`,R(-110,-50,220,100,8,'url(#vBill)')+R(-98,-38,196,76,6,'none','stroke="#bfe8c9" stroke-width="3" opacity=".7"')+`<circle r="26" fill="#1d6136" opacity=".6"/>`+cen(0,14,40,'#e7f8ea','$','A'),dep<.8?.55:1)};

const cenU=(x,y,s,c,tx,mx)=>{mc.font=`800 ${s}px U`;const w=mc.measureText(tx).width;return T(x,y,Math.min(s,s*mx/w),c,tx,'U','text-anchor="middle"')};
