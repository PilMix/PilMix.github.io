/* La scène 3D : une seule toile pour tout le site.
   Les pochettes y vivent en continu. Sur l'accueil elles forment un anneau ; dans une page, celle qu'on a
   choisie se pose à l'emplacement prévu et son disque sort. Rien n'est rechargé entre les deux.
   Unité : 1 = 1 pixel à la profondeur zéro, ce qui permet de suivre exactement les éléments HTML. */
import {
  WebGLRenderer, Scene as Monde, PerspectiveCamera, OrthographicCamera, BoxGeometry, PlaneGeometry, Mesh, Group, ShaderMaterial,
  WebGLRenderTarget, CanvasTexture, DataTexture, Raycaster, Vector2, Color, LinearFilter, LinearMipmapLinearFilter,
  RedFormat, UnsignedByteType, DoubleSide, NoColorSpace, LinearSRGBColorSpace, ColorManagement
} from "./three.mini.js";
import POCHETTES from "./pochettes.js";

ColorManagement.enabled = false;
const BANDES = 32;
const TAU = Math.PI * 2;
const borne = (x, a, b) => Math.min(b, Math.max(a, x));
const mix = (a, b, t) => a + (b - a) * t;
const doux = t => t * t * t * (t * (t * 6 - 15) + 10);
const sortie = t => 1 - Math.pow(1 - t, 4);

/* ------------------------------------------------------------------ les dessins des pochettes
   Chaque pochette est tracée par le son : sp(x) donne la force de la bande x (0 = graves, 1 = aigus),
   b les graves, m les médiums, h les aigus, t le temps. c0 fond, c1 encre, c2 et c3 les deux autres couleurs. */
const DEBUT = /* glsl */`
precision highp float;
varying vec2 v; uniform float t,b,m,h; uniform vec3 c0,c1,c2,c3; uniform sampler2D spec, txt;
float sp(float x){ return texture2D(spec, vec2(clamp(x,.01,.99),.5)).r; }
float plein(float d){ return clamp(.5 - d/max(fwidth(d),1e-5), 0., 1.); }
float px;   /* taille d'un pixel, dans un dessin de 100 de côté */
float hash(float n){ return fract(sin(n*127.1)*43758.5453); }
`;
const FIN = /* glsl */`
/* l'usure d'une pochette qui a vécu : le cercle marqué par le disque, les bords frottés, le grain de l'encre */
float point(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float bruit(vec2 p){ vec2 i=floor(p), f=fract(p); f*=f*(3.-2.*f); return mix(mix(point(i),point(i+vec2(1.,0.)),f.x),mix(point(i+vec2(0.,1.)),point(i+vec2(1.)),f.x),f.y); }
void user(inout vec3 c, vec2 u){ vec2 p=u*100.; float n=.5*bruit(p*.35+3.)+.3*bruit(p*1.6)+.2*bruit(p*5.5), a=length(p-vec2(50.5,49.5));
  float cercle=smoothstep(1.9,0.,abs(a-46.6))*smoothstep(.46,.74,n)+.5*smoothstep(1.2,0.,abs(a-44.2))*smoothstep(.55,.8,n);
  float q=min(min(p.x,100.-p.x),min(p.y,100.-p.y)), coin=length(max(abs(p-50.)-46.,0.)), bord=.8*smoothstep(.75,0.,q)*smoothstep(.52,.76,n)+smoothstep(3.6,5.6,coin)*smoothstep(.34,.6,n);
  c=mix(c,vec3(.93,.90,.84),clamp(cercle*.24+bord*.5,0.,.75)); c*=.965+.06*bruit(p*7.); }
void main(){ px=100.*fwidth(v.x); vec3 c = art(v); vec4 e = texture2D(txt, v); c = mix(c, e.rgb/max(e.a,.001), e.a); user(c,v); gl_FragColor = vec4(c,1.); }`;
const X = h => "vec3(" + [1, 3, 5].map(i => (parseInt(h.slice(i, i + 2), 16) / 255).toFixed(4)).join(",") + ")";
/* Les covers du site, tracées dans un carré de 100 sur 100 (y vers le bas). z(i,n) : force du son pour l'élément i sur n. */
const OUTILS = /* glsl */`
float boite(vec2 p, vec2 a, vec2 l, float r){ vec2 d=abs(p-a-l*.5)-l*.5+r; return length(max(d,0.))+min(max(d.x,d.y),0.)-r; }
float seg(vec2 p, vec2 a, vec2 b){ vec2 q=p-a, d=b-a; return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.)); }
float trait(vec2 p, float x, float X, float y, float e){ return seg(p,vec2(x,y),vec2(X,y))-e*.5; }
float ovale(vec2 p, vec2 r){ return (length(p/r)-1.)*min(r.x,r.y); }
vec2 tourne(vec2 p, vec2 c, float a){ float k=cos(a), l=sin(a); p-=c; return vec2(k*p.x+l*p.y,-l*p.x+k*p.y)+c; }
float z(float i, float n){ return sp((i+.5)/n); }
void pose(inout vec3 c, vec3 k, float d, float al){ c=mix(c,k,clamp(.5-d/px,0.,1.)*al); }
`;
const ARTS = {
  /* la carte d'étudiant et les sillons */
  presentation: OUTILS + `
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100.; vec3 c=${X("#3a3a3d")}, G=${X("#d6d6d2")}, F=c; float d=length(p-78.);
  for(int i=0;i<3;i++){ float f=float(i), r=18.+6.*f+.35*sin(t*.9-f*1.1)+3.2*z(f,5.); pose(c,G,abs(d-r)-.35-.9*z(f,5.),.35+.5*z(f,5.)); }
  pose(c,G,boite(p,vec2(14.,42.),vec2(56.,46.),4.),1.); pose(c,${X("#9b9b98")},boite(p,vec2(14.,42.),vec2(56.,9.),4.),1.);
  float s=-1.6*b; pose(c,F,length(p-vec2(31.,64.+s))-7.,1.); pose(c,F,max(ovale(p-vec2(31.,84.),vec2(12.,10.-s*.6)),p.y-84.),1.);
  pose(c,F,trait(p,49.,63.-7.*z(8.,20.),60.,2.4),1.); pose(c,F,trait(p,49.,60.-7.*z(11.,20.),67.,2.4),.7); pose(c,F,trait(p,49.,63.-8.*z(14.,20.),74.,2.4),.5);
  pose(c,G,d-4.-3.*b,1.); return c; }`,
  /* la fenêtre de code */
  realisations: OUTILS + `
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100.; vec3 c=${X("#f2b33d")}, J=c, B=${X("#2f5fb3")}, W=vec3(1.);
  pose(c,B,abs(boite(p,vec2(22.,32.)+vec2(1.,-1.)*(.35*sin(t*.7)+2.*b),vec2(66.,50.),3.))-1.,.55);
  pose(c,B,boite(p,vec2(12.,40.),vec2(68.,52.),3.),1.); pose(c,${X("#173a73")},boite(p,vec2(12.,40.),vec2(68.,9.),3.),1.);
  for(int i=0;i<3;i++) pose(c,J,length(p-vec2(18.+5.5*float(i),44.5))-1.6-.8*z(float(i)*3.,20.),1.);
  pose(c,J,trait(p,19.,44.+12.*z(2.,20.),57.,2.6),1.); pose(c,W,trait(p,25.,60.+12.*z(5.,20.),64.,2.6),1.); pose(c,W,trait(p,25.,52.+16.*z(8.,20.),71.,2.6),.75);
  pose(c,J,trait(p,19.,38.,78.,2.6),1.); pose(c,W,trait(p,44.,70.-18.*z(11.,20.),78.,2.6),.5);
  pose(c,J,boite(p,vec2(20.,83.),vec2(5.,2.4),.1),step(.4,fract(t*.75))); return c; }`,
  /* le réseau de neurones : des signaux y circulent */
  ia: OUTILS + `
vec2 noeud(int k, int i){ float f=float(i); return k==0?vec2(20.,46.+16.*f):(k==1?vec2(50.,40.+14.*f):vec2(80.,52.+20.*f)); }
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100.; vec3 c=${X("#7d1a1d")}, L=${X("#c9c3bd")}, W=${X("#eeeae6")}; if(p.y<30.) return c;
  for(int i=0;i<3;i++) for(int j=0;j<4;j++){ vec2 A=noeud(0,i),B=noeud(1,j); float n=float(i*4+j); pose(c,L,seg(p,A,B)-.4-.5*z(n,20.),.55); pose(c,W,length(p-mix(A,B,fract(t*.22+hash(n))))-.95-.9*z(n,20.),step(.55,hash(n+7.))); }
  for(int i=0;i<4;i++) for(int j=0;j<2;j++){ vec2 A=noeud(1,i),B=noeud(2,j); float n=float(12+i*2+j); pose(c,L,seg(p,A,B)-.4-.5*z(n,20.),.55); pose(c,W,length(p-mix(A,B,fract(t*.22+hash(n))))-.95-.9*z(n,20.),step(.55,hash(n+7.))); }
  float d=1e3, g=0.; for(int k=0;k<3;k++){ int N=k==0?3:(k==1?4:2); for(int i=0;i<4;i++){ if(i>=N) break; float q=length(p-noeud(k,i))-4.2-2.6*z(float(k*3+i),10.); if(q<d){ d=q; g=float(k*10+i); } } }
  pose(c,W,d-.9,1.); if(g!=20.) pose(c,mix(${X("#5e1214")},W,.6*b),d+.9,1.); return c; }`,
  /* six compétences, chacune avec sa jauge */
  apprentissage: OUTILS + `
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100.; vec3 c=${X("#1a0d0a")}; float i=clamp(floor((p.x-11.5)/13.),0.,5.), x=14.+13.*i;
  float n=i<1.?.55:(i<2.?.7:(i<3.?.62:(i<4.?.85:(i<5.?.5:.75)))); float s=z(i,7.); n=clamp(mix(n+.014*sin(t*1.1+i*1.7),.12+s,smoothstep(0.,.18,b+m)),.06,1.);
  pose(c,${X("#4a1a10")},boite(p,vec2(x,40.),vec2(8.,46.),1.5),1.); pose(c,${X("#e2431e")},boite(p,vec2(x,86.-46.*n),vec2(8.,46.*n),1.5),1.);
  pose(c,${X("#f3e3c0")},max(abs(p.y-90.)-.7,abs(p.x-50.)-40.),1.); return c; }`,
  /* le chemin en pointillés et le CV */
  parcours: OUTILS + `
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100.; vec3 c=${X("#6b2fa0")}, V=c, J=${X("#f7c948")}, R=${X("#f06aa6")};
  float k=mod(p.y-38.-t*2.2,5.); pose(c,J,max(abs(p.x-18.)-.8,max(abs(p.y-64.)-26.,abs(k-1.)-1.)),1.);
  for(int i=0;i<3;i++) pose(c,J,length(p-vec2(18.,40.+16.*float(i)))-3.-2.6*z(float(i)*2.,8.),1.);
  float d=length(p-vec2(18.,88.)); pose(c,vec3(1.),d-5.1-2.*b,1.); pose(c,R,d-3.7-2.*b,1.);
  vec2 q=tourne(p,vec2(64.),.0873+.012*sin(t*.8)+.07*b); pose(c,${X("#fbe7f1")},boite(q,vec2(40.,34.),vec2(46.,58.),2.),1.);
  pose(c,R,length(q-vec2(51.,46.))-6.-1.3*b,1.); pose(c,V,trait(q,61.,79.-6.*z(5.,20.),43.,2.6),1.); pose(c,${X("#c2457f")},trait(q,61.,74.-5.*z(7.,20.),50.,1.8),1.);
  pose(c,V,trait(q,46.,80.-14.*z(9.,20.),62.,1.6),.55); pose(c,V,trait(q,46.,76.-14.*z(11.,20.),68.,1.6),.55); pose(c,V,trait(q,46.,80.-14.*z(13.,20.),74.,1.6),.55); pose(c,V,trait(q,46.,70.-10.*z(15.,20.),80.,1.6),.55);
  return c; }`,
  /* musique, jeux, sport, voyage : chaque passion saute sur sa fréquence */
  passions: OUTILS + `
vec2 saut(vec2 p, float i){ p.y+=.45*sin(t*1.1+i*1.7)+5.*z(i*2.,11.); return p; }
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100., q; vec3 c=${X("#f28dbb")}, F=c, N=${X("#3a0f24")};
  if(p.y<64.&&p.x<50.){ q=saut(p,0.); float n=min(ovale(tourne(q,vec2(20.,57.),-.349)-vec2(20.,57.),vec2(4.6,3.6)),ovale(tourne(q,vec2(36.,53.),-.349)-vec2(36.,53.),vec2(4.6,3.6)));
    float a=(q.y-37.+(q.x-22.5)*.25)*.97; n=min(n,max(-a,min(max(a-4.9,abs(q.x-31.5)-9.),min(max(abs(q.x-23.5)-1.,q.y-56.4),max(abs(q.x-39.5)-1.,q.y-52.4))))); pose(c,N,n,1.); }
  if(p.y<60.&&p.x>50.){ q=saut(p,1.); pose(c,N,boite(q,vec2(56.,38.),vec2(34.,18.),9.),1.); pose(c,F,boite(q,vec2(61.5,45.8),vec2(8.,2.4),0.),1.); pose(c,F,boite(q,vec2(64.3,43.),vec2(2.4,8.),0.),1.);
    pose(c,F,length(q-vec2(80.,44.5))-1.8-z(9.,12.),1.); pose(c,F,length(q-vec2(84.5,49.))-1.8-z(10.,12.),1.); }
  if(p.y>58.&&p.x<50.){ q=tourne(saut(p,2.),vec2(27.,80.),t*.25+b); vec2 o=q-vec2(27.,80.); float d=length(o); pose(c,N,d-10.,1.);
    float a=mod(atan(o.x,-o.y)+.6283,1.2566)-.6283; vec2 e=d*vec2(sin(a),cos(a)); pose(c,F,max(max(d-9.99,3.6-e.y),abs(e.x)-.65),1.); float a2=mod(atan(o.x,-o.y),1.2566)-.6283; pose(c,F,d*cos(a2)-3.236,1.); }
  if(p.y>54.&&p.x>50.){ q=saut(p,3.); vec2 o=q-vec2(70.,80.); float d=length(o), w=4.4*cos(t*.5)*1.; pose(c,N,abs(d-10.)-1.,1.); pose(c,N,max(abs(length(o/vec2(max(abs(w),.6),10.))-1.)*max(abs(w),.6)-1.,d-10.),1.); pose(c,N,max(abs(o.y)-1.,abs(o.x)-10.),1.);
    q=saut(p,4.); o=q-vec2(83.,66.); float y=clamp(o.y/9.,0.,1.); pose(c,N,o.y<0.?length(o)-5.:max(abs(o.x)-5.*(1.-pow(y,1.7)),o.y-9.)*.8,1.); pose(c,F,length(o)-1.8-1.4*b,1.); }
  return c; }`,
  /* l'enveloppe et son étoile */
  contact: OUTILS + `
float etoile(vec2 p, float r){ const vec2 k=vec2(.809017,-.587785), l=vec2(-.809017,-.587785); p.x=abs(p.x); p-=2.*max(dot(k,p),0.)*k; p-=2.*max(dot(l,p),0.)*l; p.x=abs(p.x); p.y-=r; vec2 ba=.42*vec2(.587785,.809017)-vec2(0.,1.); float h=clamp(dot(p,ba)/dot(ba,ba),0.,r); return length(p-ba*h)*sign(p.y*ba.x-p.x*ba.y); }
vec3 art(vec2 u){ vec2 p=vec2(u.x,1.-u.y)*100.; vec3 c=${X("#c8161c")}, F=c; float d=boite(p,vec2(14.,44.),vec2(72.,46.),3.); pose(c,${X("#0c0c0d")},d,1.);
  float y=72.-9.*m; pose(c,F,max(min(seg(p,vec2(14.,46.),vec2(50.,y)),seg(p,vec2(86.,46.),vec2(50.,y)))-1.2-.6*b,d),1.);
  vec2 o=tourne(p,vec2(50.,72.),.06*sin(t*.9)+.25*m)-vec2(50.,72.); pose(c,vec3(1.),etoile(vec2(o.x,-o.y),10.+.25*sin(t*1.3)+5.*b),1.); return c; }`,
  introuvable: `
vec3 art(vec2 p){ vec2 q=p-vec2(.5,.39); q.x+=step(.39,p.y)*.07; float d=length(q),k=d/.03,w=fwidth(k),e=fract(k); vec3 c=mix(c0,c2,smoothstep(.5-w,.5+w,e)*(1.-smoothstep(1.-w,1.,e))); return mix(c0,c,plein(d-.33)); }`
};
const V_PLAN = `varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy*2.,0.,1.); }`;

/* ------------------------------------------------------------------ matières */
const V_POCHETTE = /* glsl */`
uniform float pli; varying vec2 vUv; varying vec3 vN, vP; varying float vFace;
void main(){ vec3 p=position, n=normal; float a=p.x*pli;
  if(abs(pli)>.001){ float r=1./pli; float c=cos(a), s=sin(a); p=vec3(s*(r+p.z), p.y, c*(r+p.z)-r); n=vec3(n.x*c+n.z*s, n.y, -n.x*s+n.z*c); }
  vFace=normal.z; vUv=uv; vec4 q=modelViewMatrix*vec4(p,1.); vP=q.xyz; vN=normalize(mat3(modelViewMatrix)*n); gl_Position=projectionMatrix*q; }`;
const F_POCHETTE = /* glsl */`
precision highp float;
uniform sampler2D map; uniform vec2 vit; uniform vec2 souris; uniform vec3 tranche; uniform float fondu;
varying vec2 vUv; varying vec3 vN, vP; varying float vFace;
float gr(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){
  vec3 c; vec2 u=vUv;
  if(abs(vFace)>.5){
    float f=length(vit);
    if(f>.004){ c=vec3(0.); float s=0.; for(int i=0;i<8;i++){ float k=(float(i)+gr(gl_FragCoord.xy))/8.-.5; vec2 o=vit*k; float w=1.-abs(k);
        c.r+=texture2D(map,clamp(u+o*1.25,.002,.998)).r*w; c.g+=texture2D(map,clamp(u+o,.002,.998)).g*w; c.b+=texture2D(map,clamp(u+o*.75,.002,.998)).b*w; s+=w; } c/=s; }
    else c=texture2D(map,u).rgb;
    c+= (gr(floor(u*900.))-.5)*.022;
    vec2 e=min(u,1.-u); float bord=min(e.x,e.y); c=mix(c,c*1.12+.03,(1.-smoothstep(0.,.006,bord))*.6);
    c*=1.-.10*(1.-smoothstep(0.,.05,1.-u.x));
  } else c=mix(tranche,vec3(1.),.25);
  vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 L=normalize(vec3(souris.x*.55-.12,.38+souris.y*.35,1.)); vec3 V=normalize(-vP);
  float dif=max(dot(n,L),0.); c*=.40+.655*dif; float sp=pow(max(dot(reflect(-L,n),V),0.),46.); c+=sp*.16;
  gl_FragColor=vec4(c,fondu);
}`;
const V_SIMPLE = `varying vec2 vUv; varying vec3 vN, vP; void main(){ vUv=uv; vec4 q=modelViewMatrix*vec4(position,1.); vP=q.xyz; vN=normalize(mat3(modelViewMatrix)*normal); gl_Position=projectionMatrix*q; }`;
const V_DISQUE = /* glsl */`uniform float pli, sorti; varying vec2 vUv; varying vec3 vN, vP;
void main(){ vUv=uv; vec3 p=vec3(position.x*.965+sorti, position.y*.965, -.012), n=vec3(0.,0.,1.);
  if(abs(pli)>.001){ float r=1./pli, a=p.x*pli, c=cos(a), s=sin(a); p=vec3(s*(r+p.z), p.y, c*(r+p.z)-r); n=vec3(s,0.,c); }
  vec4 q=modelViewMatrix*vec4(p,1.); vP=q.xyz; vN=normalize(mat3(modelViewMatrix)*n); gl_Position=projectionMatrix*q; }`;
const F_DISQUE = /* glsl */`
precision highp float; uniform vec3 cire, etiq, encre; uniform sampler2D txt; uniform float angle, son; uniform vec2 souris; varying vec2 vUv; varying vec3 vN, vP;
void main(){ vec2 p=vUv*2.-1.; float r=length(p); float w=fwidth(r); float al=1.-smoothstep(1.-w*1.5,1.,r); if(al<.01) discard;
  float a=atan(p.y,p.x); vec3 c=cire;
  float sillon=.5+.5*sin(r*420.); float net=1.-smoothstep(.25,.9,fwidth(r*420.)/6.2832*2.); c*=1.-.20*sillon*net;
  float pl=smoothstep(.0,.006,abs(r-.52))*smoothstep(.0,.006,abs(r-.68))*smoothstep(.0,.006,abs(r-.83)); c*=mix(.62,1.,pl);
  float la=souris.x*.5+.75; float s1=pow(abs(cos(a-la)),34.), s2=pow(abs(cos(a-la-1.25)),60.); float tr=.88+.12*sin(a*3.+angle*1.+r*20.*son);
  float ref=(s1*.42+s2*.20)*smoothstep(.36,.46,r)*(1.-smoothstep(.95,1.,r)); c+=ref*tr*mix(vec3(1.),cire,.35);
  c*=1.-.35*smoothstep(.965,.99,r);
  float ca=cos(angle), sa=sin(angle); vec2 q=vec2(ca*p.x+sa*p.y,-sa*p.x+ca*p.y); float dans=1.-smoothstep(.345-w,.345+w,r);
  vec4 e=texture2D(txt,q/.345*.5+.5); vec3 lab=mix(etiq,e.rgb/max(e.a,.001),e.a); c=mix(c,lab,dans); c=mix(c,c*.6,(1.-smoothstep(0.,.008,abs(r-.35))));
  float trou=1.-smoothstep(.022-w,.022+w,r); al*=1.-trou*.999;
  vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; float dif=max(dot(n,normalize(vec3(-.1,.4,1.))),0.); c*=.45+.6*dif;
  gl_FragColor=vec4(c,al); }`;
const F_OMBRE = `precision highp float; uniform float force; uniform vec3 teinte; varying vec2 vUv; void main(){ vec2 p=abs(vUv*2.-1.); vec2 q=max(p-.52,0.)/.48; float d=1.-clamp(length(q),0.,1.); gl_FragColor=vec4(teinte,force*d*d*(3.-2.*d)); }`;

/* ------------------------------------------------------------------ textes et images des pochettes */
function police(px, large) { return `900 ${large ? "ultra-expanded " : ""}${px}px Anybody, sans-serif`; }
function ecrire(g, texte, x, y, l, px, lignesMax) {
  /* ajuste la taille pour tenir dans la largeur l, sur une ou plusieurs lignes ; renvoie le bas du texte */
  const mots = texte.split(" ");
  for (let taille = px; taille > 20; taille -= 4) {
    g.font = police(taille);
    if ("fontStretch" in g) g.fontStretch = "expanded";
    const lignes = []; let cours = "";
    for (const m of mots) { const e = cours ? cours + " " + m : m; if (g.measureText(e).width > l && cours) { lignes.push(cours); cours = m; } else cours = e; }
    lignes.push(cours);
    if (lignes.length <= lignesMax && lignes.every(z => g.measureText(z).width <= l)) {
      lignes.forEach((z, i) => g.fillText(z, x, y + i * taille * .98));
      return y + lignes.length * taille * .98;
    }
  }
  return y;
}
function toile(n) { const c = document.createElement("canvas"); c.width = c.height = n; return c; }
function texture(c, aniso) {
  const x = new CanvasTexture(c); x.colorSpace = NoColorSpace; x.generateMipmaps = true; x.minFilter = LinearMipmapLinearFilter; x.magFilter = LinearFilter; x.anisotropy = aniso; return x;
}

export default class Scene {
  constructor(options) {
    this.calme = options.calme; this.etat = "attente"; this.objets = {}; this.boucle = 0; this.sonActif = false;
    this.spectre = new Uint8Array(BANDES); this.lisse = new Float32Array(BANDES); this.niveau = { b: 0, m: 0, h: 0 };
    this.souris = new Vector2(); this.sourisCible = new Vector2(); this.rot = 0; this.rotCible = 0; this.temps = 4; this.base = options.base || "";
    const rendu = this.rendu = new WebGLRenderer({ antialias: true, alpha: true });
    rendu.outputColorSpace = LinearSRGBColorSpace; rendu.setClearColor(0x000000, 0);
    rendu.domElement.className = "toile"; rendu.domElement.setAttribute("aria-hidden", "true");
    document.body.prepend(rendu.domElement);
    rendu.domElement.addEventListener("webglcontextlost", e => { e.preventDefault(); this.perdue = true; this.surPerte && this.surPerte(); });
    this.petit = Math.min(innerWidth, innerHeight) < 600;
    this.monde = new Monde(); this.camera = new PerspectiveCamera(32, 1, 10, 9000);
    this.aniso = Math.min(8, rendu.capabilities.getMaxAnisotropy());
    this.plan = new PlaneGeometry(1, 1); this.rond = new PlaneGeometry(1, 1, 28, 1); this.boite = new BoxGeometry(1, 1, .014, 18, 1, 1);
    this.spec = new DataTexture(this.spectre, BANDES, 1, RedFormat, UnsignedByteType); this.spec.minFilter = this.spec.magFilter = LinearFilter; this.spec.unpackAlignment = 1; this.spec.needsUpdate = true;
    this.camPlan = new OrthographicCamera(-1, 1, 1, -1, 0, 1); this.mondePlan = new Monde(); this.quad = new Mesh(this.plan); this.quad.frustumCulled = false; this.mondePlan.add(this.quad);
    this.rayon = new Raycaster(); this.ancre = null; this.haut = 0;
    this.ordre = options.ordre;
    this.dimensionner();
    addEventListener("resize", () => { if (innerWidth !== this.L || Math.abs(innerHeight - this.H) > (matchMedia("(pointer: coarse)").matches ? 130 : 0)) this.dimensionner(); this.reveiller(); });
    addEventListener("pointermove", e => { if (e.pointerType === "touch") return; this.sourisCible.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); this.reveiller(); }, { passive: true });
    addEventListener("scroll", () => this.reveiller(), { passive: true });
    document.addEventListener("visibilitychange", () => this.reveiller());
  }

  dimensionner() {
    this.L = innerWidth; this.H = innerHeight; const dpr = this.dpr = Math.min(devicePixelRatio || 1, this.petit ? 2 : 1.75) * (this.finesse || 1);
    this.rendu.setPixelRatio(dpr); this.rendu.setSize(this.L, this.H); const c = this.camera; c.aspect = this.L / this.H;
    c.position.z = this.D = this.H / 2 / Math.tan(c.fov * Math.PI / 360); c.updateProjectionMatrix();
  }

  /* sur une machine qui peine, la toile est dessinée un peu moins finement plutôt que par à-coups */
  surveiller(ms) {
    if (ms > 200 || (this.finesse || 1) < .7) return; this.nImages = (this.nImages || 0) + 1; if (ms > 24) this.nLentes = (this.nLentes || 0) + 1;
    if (this.nImages < 90) return; if (this.nLentes > 50) { this.finesse = (this.finesse || 1) * .8; this.dimensionner(); } this.nImages = this.nLentes = 0;
  }

  /* ------------------------------ création d'une pochette */
  objet(cle) {
    if (this.objets[cle]) return this.objets[cle];
    const p = POCHETTES[cle]; if (!p) return null;
    const C = x => new Color(x); const o = this.objets[cle] = { cle, p, disque: 0, angle: Math.random() * 6, t: 1, duree: 1, mode: "repos", vit: new Vector2(), arc: 0, opacite: 1 };
    o.groupe = new Group(); o.groupe.visible = false;
    if (p.album) {
      const c = toile(1024), g = c.getContext("2d"); g.fillStyle = p.encre; g.textBaseline = "top";
      const bas = ecrire(g, p.titre, 60, 56, p.info ? 900 : 920, p.info ? 150 : 190, 1);
      if (p.info) { g.font = "600 45px Atkinson, sans-serif"; g.fillText(p.info, 64, bas + 16); g.textAlign = "right"; g.fillText(p.num, 960, bas + 16); g.textAlign = "left"; }
      o.txt = texture(c, this.aniso);
      const n = this.petit ? 640 : Math.min(1024, Math.max(640, Math.ceil(this.H * .84 * this.dpr / 128) * 128)); o.cible = new WebGLRenderTarget(n, n, { generateMipmaps: true, minFilter: LinearMipmapLinearFilter, magFilter: LinearFilter, depthBuffer: false });
      o.cible.texture.anisotropy = this.aniso; o.map = o.cible.texture; o.arrose = -1;
      o.art = new ShaderMaterial({ vertexShader: V_PLAN, fragmentShader: DEBUT + ARTS[cle] + FIN, depthTest: false, depthWrite: false,
        uniforms: { t: { value: 0 }, b: { value: 0 }, m: { value: 0 }, h: { value: 0 }, c0: { value: C(p.champ) }, c1: { value: C(p.encre) }, c2: { value: C(p.a1) }, c3: { value: C(p.a2) }, spec: { value: this.spec }, txt: { value: o.txt } } });
    } else {
      const n = this.petit ? 512 : 1024, c = toile(n), g = c.getContext("2d"), k = n / 1024; g.scale(k, k);
      const fond = () => { g.fillStyle = p.champ; g.fillRect(0, 0, 1024, 1024); g.fillStyle = p.encre; g.textBaseline = "top"; ecrire(g, p.titre, 52, 46, 920, 132, 2);
        if (!p.img) {
          const rond = (r, c) => { g.fillStyle = c; g.beginPath(); g.arc(512, 690, r, 0, TAU); g.fill(); };
          for (let r = 312; r > 150; r -= 31) { rond(r, p.encre); rond(r - 22, p.champ); }
          rond(150, p.a1); rond(18, p.champ);
        } };
      fond(); o.map = texture(c, this.aniso);
      if (p.img) {
        const im = new Image(); im.decoding = "async"; let fini; o.image = new Promise(r => (fini = r)); im.onerror = () => fini(); im.onload = () => {
          fond(); const X = 0, Y = 344, W = 1024, h = 680, r = Math.max(W / im.width, h / im.height); const [px, py] = (p.pos || "50% 50%").split(" ").map(s => parseFloat(s) / 100);
          const w = W / r, hh = h / r; g.drawImage(im, (im.width - w) * (isNaN(px) ? .5 : px), (im.height - hh) * (isNaN(py) ? .5 : py), w, hh, X, Y, W, h); o.map.needsUpdate = true; if (!this.perdue) this.rendu.initTexture(o.map); this.reveiller(); fini();
        }; im.src = this.base + "assets/img/" + p.img;
      }
    }
    const S = { value: this.souris };
    o.face = new Mesh(this.boite, new ShaderMaterial({ vertexShader: V_POCHETTE, fragmentShader: F_POCHETTE, side: DoubleSide, transparent: true, uniforms: { map: { value: o.map }, vit: { value: o.vit }, souris: S, tranche: { value: C(p.champ) }, fondu: { value: 1 }, pli: { value: 0 } } }));
    o.face.renderOrder = 3; o.face.userData.cle = cle;
    const e = toile(512), g = e.getContext("2d"); g.translate(256, 256); g.fillStyle = p.encre; g.textAlign = "center"; g.textBaseline = "middle";
    let px = 74; do { g.font = police(px); if ("fontStretch" in g) g.fontStretch = "expanded"; px -= 3; } while (g.measureText(p.titre).width > 390 && px > 22);
    g.fillText(p.titre, 0, -108); g.font = police(28); g.fillText("Valentin Boubil", 0, 112); g.globalAlpha = .9; g.lineWidth = 5; g.strokeStyle = p.encre; g.beginPath(); g.arc(0, 0, 232, 0, TAU); g.stroke();
    o.vinyle = new Mesh(this.rond, new ShaderMaterial({ vertexShader: V_DISQUE, fragmentShader: F_DISQUE, transparent: true, side: DoubleSide, uniforms: { cire: { value: C(p.a1) }, etiq: { value: C(p.champ) }, encre: { value: C(p.encre) }, txt: { value: texture(e, this.aniso) }, angle: { value: 0 }, son: { value: 0 }, pli: { value: 0 }, sorti: { value: 0 }, souris: S } }));
    o.vinyle.renderOrder = 2; o.vinyle.frustumCulled = o.face.frustumCulled = false;
    o.ombre = new Mesh(this.plan, new ShaderMaterial({ vertexShader: V_SIMPLE, fragmentShader: F_OMBRE, transparent: true, depthWrite: false, uniforms: { force: { value: .3 }, teinte: { value: C("#000") } } }));
    o.ombre.renderOrder = 1; o.ombre.scale.set(1.55, 1.55, 1); o.ombre.position.set(.03, -.09, -.16);
    o.groupe.add(o.ombre, o.vinyle, o.face); this.monde.add(o.groupe);
    o.pos = { x: 0, y: 0, z: 0, s: 300, rx: 0, ry: 0, rz: 0, d: 0, pli: 0 };
    return o;
  }

  /* prépare une pochette à l'avance, pour que le clic parte sans attendre */
  prete(cle) {
    if (this.perdue || this.objets[cle]) return; const o = this.objet(cle); if (!o) return;
    if (o.art) this.peindre(o, 0, 0, 0); else this.rendu.initTexture(o.map); this.rendu.initTexture(o.vinyle.material.uniforms.txt.value);
  }
  /* la pochette est-elle dessinée avec son image ? */
  image3d(cle) { this.prete(cle); const o = this.objets[cle]; return (o && o.image) || Promise.resolve(); }
  prechauffer() {
    const quand = window.requestIdleCallback || (f => setTimeout(f, 200)), file = this.ordre.filter(c => !this.objets[c]);
    const suivant = () => { const c = file.shift(); if (!c || this.perdue) return; this.prete(c); quand(suivant); }; quand(suivant);
  }

  /* ------------------------------ l'arrivée : l'affiche du concert prend la place de la pochette de devant, puis se retourne */
  poserAffiche() { const c = this.ordre[0], o = this.objet(c); this.affiche = true; this.tAnneau = -9; this.rot = this.rotCible; o.pos = this.cibleDe(o); return Object.assign(this.carre(c), { D: this.D }); }
  entrer() { this.affiche = true; this.tAnneau = -.42; this.rot = this.rotCible; }
  tranche() { return this.affiche ? Math.PI / 2 * (1 - sortie(borne((this.tAnneau + .42) / .8, 0, 1))) : 0; }

  /* ------------------------------ où doit être une pochette, maintenant */
  rect(el) { const r = el.getBoundingClientRect(); return { x: r.left + r.width / 2 - this.L / 2, y: this.H / 2 - (r.top + r.height / 2) + this.haut, l: r.width, h: r.height }; }
  cibleDe(o) {
    const t = this.temps, C = this.calme ? 0 : 1;
    if (o.mode === "anneau") {
      const n = this.ordre.length, i = this.ordre.indexOf(o.cle), a = (i / n) * TAU - this.rot, G = this.geo; const c = Math.cos(a), s = Math.sin(a);
      const ouvert = sortie(borne((this.tAnneau + (this.affiche ? .16 : 0) - i * .045) / 1.15, 0, 1)), tas = this.affiche ? 0 : 1 - ouvert;
      const avant = Math.pow(borne((c - .55) / .45, 0, 1), 2);
      const X = s * G.R * G.ecart * ouvert, Z = (c - 1) * G.R * ouvert - (1 - ouvert) * i * 12 - (this.affiche && i ? 2.4 * ouvert * (1 - ouvert) * G.S : 0), inc = G.inc;   /* elles passent derrière celle de devant */
      return { x: G.x + X, y: G.y - Z * Math.sin(inc) * .9 + Math.sin(t * .8 + i) * 4 * C * (this.affiche ? ouvert : 1) - tas * this.H * .12, z: Z * Math.cos(inc) + avant * G.S * .10, s: G.S * mix(.9, 1, avant),
        rx: -.05 * (1 - avant) + this.souris.y * -.06 * avant, ry: (a - s * .38) * ouvert + this.souris.x * .14 * avant - this.tranche(), rz: tas * (i - 3) * .07, d: avant * .0, pli: .5 * (1 - avant) * ouvert };
    }
    if (o.mode === "tete" || o.mode === "suite") {
      const el = this.emplacements && this.emplacements[o.mode]; if (!el) return o.pos;
      const r = this.rect(el), S = Math.min(r.h * .94, r.l / 1.40), sx = this.souris.x, sy = this.souris.y, d = .43;
      const f = o.mode === "suite" ? .55 + .45 * (o.sorti || 0) : 1;   /* au survol, le disque sort en douceur */
      return { x: r.x - S * .2 * f, y: r.y + Math.sin(t * .7) * 3 * C, z: 0, s: S, rx: -.06 - sy * .10 * C, ry: .2 + sx * .20 * C, rz: -.045, d: d * f, pli: 0 };
    }
    if (o.mode === "sortie") return Object.assign({}, o.pos, o.fin);
    return o.pos;
  }

  /* ------------------------------ ordres venus de la page */
  aller(o, mode, options = {}) {
    if (!o) return; if (o.mode !== mode || options.de) {
      if (options.de) Object.assign(o.pos, options.de);
      o.avant = Object.assign({}, o.pos); o.mode = mode; o.t = this.calme ? 1 : 0; o.duree = options.duree || 1.15; o.retard = options.retard || 0; o.arc = options.arc || 0; o.tour = options.tour || 0;
    }
    o.fin = options.fin || o.fin; o.groupe.visible = true; this.reveiller();
  }
  /* la mise en page vient de changer : les pochettes glissent vers leur nouvelle place */
  replacer() { for (const k in this.objets) { const o = this.objets[k]; if (o.groupe.visible && !o.hors && (o.mode === "tete" || o.mode === "suite" || o.mode === "anneau")) this.aller(o, o.mode, { duree: .8, de: Object.assign({}, o.pos) }); } }
  /* place une pochette là où se trouve un élément HTML (vignette d'une liste) */
  depuis(el) { const r = this.rect(el); return { x: r.x, y: r.y - this.haut, z: 0, s: Math.min(r.l, r.h), rx: 0, ry: 0, rz: 0, d: 0, pli: 0 }; }

  anneau(geo, dejaLa) {
    this.geo = geo; this.etat = "anneau"; this.affiche = false; this.emplacements = null; this.ancrer(null);
    for (const cle in this.objets) if (!this.ordre.includes(cle)) this.partir(this.objets[cle]);
    if (dejaLa === undefined) this.tAnneau = this.calme ? 9 : 0; else this.tAnneau = 9;
    this.ordre.forEach((cle, i) => {
      const o = this.objet(cle); if (o.mode === "anneau") return;
      const visible = o.groupe.visible && o.mode !== "sortie" && !o.hors;
      if (dejaLa === undefined) { o.mode = "anneau"; o.t = 1; o.groupe.visible = true; o.pos = this.cibleDe(o); }
      else { if (!visible) { const a = i / this.ordre.length * TAU - this.rot; const z = geo.R * (Math.cos(a) - 1); Object.assign(o.pos, { x: (Math.sin(a) < 0 ? -1 : 1) * (this.L / 2 + geo.S) * (this.D - z) / this.D, y: geo.y, z, s: geo.S * .9, rx: 0, ry: a, rz: .2, d: 0, pli: 0 }); } this.aller(o, "anneau", { duree: visible ? 1.2 : 1.35, retard: visible ? 0 : i * .035, arc: visible ? .18 : 0 }); }
    });
    this.reveiller();
  }
  /* une pochette quittée tombe derrière la page, jusque sous l'écran */
  partir(o) {
    if (!o.groupe.visible || o.mode === "sortie") return;
    if (o.hors) { o.groupe.visible = o.hors = false; o.mode = "repos"; return; }
    const p = o.pos, z = Math.min(p.z, 0) - 160; this.aller(o, "sortie", { duree: .8, fin: { x: p.x, y: -(this.H / 2 + p.s) * (this.D - z) / this.D, z, rx: p.rx - .35, rz: p.rz - .3, ry: p.ry, d: p.d }, de: Object.assign({}, p) });
  }
  /* nouvelle page : la pochette `cle` rejoint l'en-tête ; `origine` est l'élément cliqué, s'il existe */
  page(cle, emplacements, origine) {
    const vientDAnneau = this.etat === "anneau"; this.etat = "page"; this.emplacements = emplacements; const o = this.objet(cle);
    this.ancrer(null); this.ordonner = null; this.yVu = scrollY;
    let i = 0;
    for (const k in this.objets) {
      const x = this.objets[k]; if (x === o || !x.groupe.visible) continue;
      if (vientDAnneau && x.mode === "anneau") { const p = x.pos, s = p.x >= 0 ? 1 : -1; this.aller(x, "sortie", { duree: .68 + .02 * i++, fin: { x: s * (this.L / 2 + p.s) * (this.D - p.z) / this.D, y: p.y - this.H * .15, ry: p.ry + s * .9, rz: -s * .35, d: 0 }, de: Object.assign({}, p) }); }
      else this.partir(x);
    }
    if (!o) return;
    const visible = o.groupe.visible && o.mode !== "sortie" && !o.hors;
    if (visible) this.aller(o, "tete", { duree: 1.25, arc: .5, tour: 0, de: Object.assign({}, o.pos) });
    else if (origine) { this.aller(o, "tete", { duree: 1.2, arc: .42, de: origine }); if (!this.calme) { this.vol = o; document.documentElement.classList.add("vole"); } }
    else this.aller(o, "tete", { duree: 1.15, arc: 0, de: { x: this.L * .75, y: -this.H * .12, z: -350, s: 420, rx: .1, ry: -1.5, rz: .35, d: 0, pli: 0 } });
    this.poserSuite();
  }
  poserSuite() {
    const el = this.emplacements && this.emplacements.suite; if (!el) return; const o = this.objet(el.dataset.cle); if (!o || o.mode === "tete") return;
    this.suivante = o;
  }
  installer(cle, emplacements) {   /* premier affichage direct d'une page */
    this.etat = "page"; this.emplacements = emplacements; const o = this.objet(cle);
    if (o) { o.mode = "tete"; const c = this.cibleDe(o); this.aller(o, "tete", { duree: 1.25, de: Object.assign({}, c, { d: 0, ry: c.ry - .9, z: -260, y: c.y - 40 }) }); }
    this.poserSuite();
  }

  /* ------------------------------ la toile suit la page sans décalage : fixe pendant les voyages, posée dans la page ensuite */
  ancrer(y) {
    if (this.ancre === y) return; this.ancre = y;
    /* en se détachant, la toile change de repère : les pochettes gardent leur place à l'écran */
    if (y === null && this.haut) for (const k in this.objets) { const o = this.objets[k]; o.pos.y -= this.haut; if (o.avant) o.avant.y -= this.haut; }
    if (y === null) this.hautVu = 0;
    const s = this.rendu.domElement.style;
    if (y === null) { s.position = "fixed"; s.top = "0"; this.haut = 0; } else { s.position = "absolute"; s.top = y + "px"; }
  }

  /* ------------------------------ image par image */
  reveiller() { this.actifJusque = performance.now() + 700; if (!this.boucle && !this.perdue && !this.pause && !document.hidden) { this.dernier = 0; this.boucle = requestAnimationFrame(x => this.image(x)); } }
  image(maintenant) {
    this.boucle = 0; if (document.hidden || this.perdue) return;
    /* rien ne presse (léger flottement) : une image sur deux suffit ; au moindre geste, on revient à pleine cadence */
    if (!this.vif && this.dernier && maintenant - this.dernier < 28 && performance.now() > this.actifJusque) { this.boucle = requestAnimationFrame(x => this.image(x)); return; }
    if (this.vif && this.dernier) this.surveiller(maintenant - this.dernier);
    const dt = this.dernier ? Math.min(.05, (maintenant - this.dernier) / 1000) : .016; this.dernier = maintenant;
    const son = this.lireSon ? this.lireSon(this.spectre) : false; this.sonActif = son;
    if (!this.calme || son) this.temps += dt * (son ? 1.25 : 1);
    this.tAnneau += dt; if (this.affiche && this.tAnneau > 2) this.affiche = false;
    let b = 0, m = 0, h = 0;
    for (let i = 0; i < BANDES; i++) { const x = son ? this.spectre[i] / 255 : 0; this.lisse[i] += (x - this.lisse[i]) * (x > this.lisse[i] ? .45 : .12); this.spectre[i] = this.lisse[i] * 255; if (i < 6) b += this.lisse[i] / 6; else if (i < 18) m += this.lisse[i] / 12; else h += this.lisse[i] / 14; }
    if (this.calme) { b = m = h = 0; this.spectre.fill(0); }
    this.niveau.b = b; this.niveau.m = m; this.niveau.h = h; this.spec.needsUpdate = true;
    this.souris.lerp(this.sourisCible, 1 - Math.exp(-dt * 6));
    const dr = this.rotCible - this.rot; this.rot += dr * (1 - Math.exp(-dt * 9)); this.vRot = dr;

    let vol = this.etat === "anneau" && this.tAnneau < 2;
    for (const k in this.objets) if (this.objets[k].groupe.visible && this.objets[k].t < 1 && this.objets[k].mode !== "suite") vol = true;   /* la pochette de fin de page s'anime posée dans la page */
    const voyage = vol || this.etat === "anneau" || this.tAnneau < 2;
    this.vif = vol || son || Math.abs(dr) > .0005 || Math.abs(this.souris.x - this.sourisCible.x) + Math.abs(this.souris.y - this.sourisCible.y) > .004; this.tour3 = (this.tour3 || 0) + 1;
    /* sous l'anneau, la toile défile avec la page */
    if (this.etat === "anneau" && this.geo) { const f = this.geo.fin, d = scrollY > f; this.ancrer(d ? f : null); this.haut = d ? f - scrollY : 0; }
    const loin = this.etat === "anneau" && this.haut < -this.H * .88;
    /* accrochage de la toile à la page */
    if (this.etat === "page" && this.emplacements) {
      const y = scrollY;
      if (voyage) { if (this.ancre !== null) this.ancrer(null); this.haut = 0; }
      else {
        const T = this.emplacements.tete, S = this.emplacements.suite, rT = T && T.getBoundingClientRect(), rS = S && S.getBoundingClientRect();
        const bas = Math.max(0, document.documentElement.scrollHeight - this.H);
        if (rS && rS.top < this.H * 1.05 && rS.bottom > -50 && y > this.H * .2) this.ancrer(Math.round(borne(rS.top + y + rS.height / 2 - this.H / 2, 0, bas))); else if (rT && rT.bottom > -50) this.ancrer(0);
        this.haut = (this.ancre || 0) - y; /* position de la toile dans la fenêtre */
      }
    }
    /* une animation en cours suit la page : son point de départ défile avec elle */
    const glisse = scrollY - (this.yVu ?? scrollY) + this.haut - (this.hautVu || 0); this.yVu = scrollY; this.hautVu = this.haut;
    for (const k in this.objets) {
      const o = this.objets[k]; if (o.t < 1 && o.avant && (o.mode === "suite" || o.mode === "tete")) { o.avant.y += glisse; if (o.mode === "suite") this.vif = true; }
      const v = o.survol && o.mode === "suite" ? 1 : 0, e = v - (o.sorti || 0); if (Math.abs(e) > .001) { o.sorti = (o.sorti || 0) + e * (this.calme ? 1 : 1 - Math.exp(-dt * 6)); this.vif = true; } else o.sorti = v;
    }
    /* une vignette qui s'envole passe devant la feuille de lecture, puis reprend sa place */
    if (this.vol && (this.vol.t >= 1 || this.vol.mode !== "tete")) { this.vol = null; document.documentElement.classList.remove("vole"); }
    const visH = r => r && r.bottom > -80 && r.top < this.H + 80;
    if (this.suivante && this.etat === "page" && this.emplacements && this.emplacements.suite) {
      const v = visH(this.emplacements.suite.getBoundingClientRect()), o = this.suivante;
      if (v && !voyage && o.mode !== "tete" && (!o.groupe.visible || o.mode === "sortie") && o.t >= 1) { o.mode = "suite"; const c = this.cibleDe(o); this.aller(o, "suite", { duree: .9, de: Object.assign({}, c, { d: 0, ry: c.ry + .7, z: -200 }) }); }
      if (!v && o.mode === "suite" && o.t >= 1) o.groupe.visible = false;
    }
    let bouge = (voyage && !(this.calme && this.etat === "anneau")) || son || Math.abs(dr) > .0005; let vus = 0;
    for (const k in this.objets) {
      const o = this.objets[k], G = o.groupe; if (!G.visible) continue;
      if (o.mode === "tete" && o.t >= 1 && this.emplacements && this.emplacements.tete && !visH(this.emplacements.tete.getBoundingClientRect())) { G.position.y = 1e6; o.hors = true; continue; }
      o.hors = false;
      vus++;
      if (o.retard > 0) { o.retard -= dt; } else if (o.t < 1) o.t = Math.min(1, o.t + dt / o.duree);
      const c = this.cibleDe(o), px = o.pos.x, py = o.pos.y; let p = c;
      if (o.t < 1) {
        const e = doux(o.t), a = o.avant; p = {}; for (const q in c) p[q] = mix(a[q] ?? 0, c[q], e);
        const v = o.t * o.t * (3 - 2 * o.t); p.d = mix(a.d, c.d, doux(borne((o.t - .45) / .55, 0, 1))); p.z += Math.sin(v * Math.PI) * o.arc * this.D * .36; p.ry += (1 - e) * (o.tour || 0) * TAU;
        p.rz += Math.sin(v * Math.PI) * .10 * (o.arc ? 1 : 0); p.pli += Math.sin(v * Math.PI) * .45 * (o.arc ? 1 : 0);
      } else if (o.mode === "sortie") { G.visible = false; o.mode = "repos"; continue; }
      o.pos = p;
      G.position.set(p.x, p.y, p.z); G.scale.setScalar(p.s); G.rotation.set(p.rx, p.ry, p.rz);
      const vx = borne((p.x - px) / p.s, -.35, .35), vy = borne((p.y - py) / p.s, -.35, .35); const ancrage = this.etat === "page" && o.t >= 1 ? 0 : .9;
      o.vit.x += (vx * ancrage * Math.cos(p.ry) - o.vit.x) * .5; o.vit.y += (vy * ancrage - o.vit.y) * .5;
      o.face.material.uniforms.pli.value = p.pli;
      if (!this.calme || son) o.angle -= dt * (son ? 3.49 : p.d > .02 ? .35 : 0);
      const V = o.vinyle; V.visible = p.d > .004; V.material.uniforms.sorti.value = p.d; V.material.uniforms.pli.value = p.pli; V.material.uniforms.angle.value = o.angle; V.material.uniforms.son.value = b;
      o.ombre.material.uniforms.force.value = this.etat === "anneau" ? .12 : .26;
      if (o.art && (o.arrose < 0 || ((!this.calme || son) && Math.cos(p.ry) > .2 && this.auTour(o, p, son)))) this.peindre(o, b, m, h);
    }
    this.rendu.setRenderTarget(null); this.rendu.render(this.monde, this.camera);
    if (this.apres) this.apres(dt);
    /* repos : on arrête de dessiner quand plus rien n'est visible, ou en mouvement réduit */
    if (!this.boucle && !this.pause && ((!loin && (bouge || (vus && !this.calme))) || performance.now() < this.actifJusque)) this.boucle = requestAnimationFrame(x => this.image(x));
  }
  /* cadence du dessin des covers : 60 par seconde devant quand la musique joue, 30 au repos, moins sur les côtés */
  auTour(o, p, son) {
    const n = this.tour3 + Math.max(0, this.ordre.indexOf(o.cle)), devant = this.etat !== "anneau" || Math.abs(p.x - this.geo.x) < this.geo.S * .4;
    return devant ? son || !this.vif || n % 2 === 0 : n % (this.vif ? (son ? 3 : 6) : 3) === 0;
  }
  peindre(o, b, m, h) {
    const u = o.art.uniforms; u.t.value = this.temps; u.b.value = b; u.m.value = m; u.h.value = h; this.quad.material = o.art; this.rendu.setRenderTarget(o.cible); this.rendu.render(this.mondePlan, this.camPlan); o.arrose = 1;
  }
  /* quelle pochette est sous le pointeur ? */
  sous(x, y) {
    this.rayon.setFromCamera(new Vector2(x / this.L * 2 - 1, 1 - (y - this.haut) / this.H * 2), this.camera);
    const r = this.rayon.intersectObjects(Object.values(this.objets).filter(o => o.groupe.visible).map(o => o.face)); return r.length ? r[0].object.userData.cle : null;
  }
  /* le rectangle à l'écran de la pochette de devant (pour poser le vrai lien dessus) */
  carre(cle) { const o = this.objets[cle]; if (!o) return null; const k = this.D / (this.D - o.pos.z), s = o.pos.s * k; return { l: this.L / 2 + o.pos.x * k - s / 2, t: this.H / 2 - o.pos.y * k - s / 2, s }; }
}
