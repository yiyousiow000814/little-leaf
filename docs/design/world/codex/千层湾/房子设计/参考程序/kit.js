import * as THREE from 'three';
export {THREE};


let seed=7;export const setSeed=s=>{seed=s};
export const R=()=>{seed=(seed*16807+11)%2147483647;return seed/2147483647};
export const rr=(a,b)=>a+(b-a)*R();
// ---------- 材料：全部用画布现画，贴图坐标单位是米 ----------
const cache={};
function tex(key,size,T,draw){
  if(cache[key])return cache[key];
  const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d');
  const old=seed;let h=7;for(const ch of key)h=(h*31+ch.charCodeAt(0))%2147483;seed=h+3;draw(g,size,size/T);seed=old;
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(1/T,1/T);t.anisotropy=8;
  return cache[key]=t;
}
const col=c=>new THREE.Color(c);
export function shade(c,k){const x=col(c);const h={};x.getHSL(h);x.setHSL(h.h,h.s,Math.min(1,Math.max(0,h.l*k)));return '#'+x.getHexString()}
const M=(o)=>new THREE.MeshStandardMaterial({roughness:.85,side:THREE.DoubleSide,...o});
const mats={};const memo=(k,f)=>mats[k]||(mats[k]=f());
export const flat=(c,o={})=>memo('f'+c+JSON.stringify(o),()=>M({color:c,...o}));
export const glow=(c,i=1)=>memo('g'+c+i,()=>M({color:c,emissive:c,emissiveIntensity:i}));
export const metal=(c,r=.35)=>memo('m'+c+r,()=>M({color:c,metalness:.75,roughness:r}));
export const glass=(c='#cfe6e4',o=.28)=>memo('gl'+c+o,()=>M({color:c,transparent:true,opacity:o,roughness:.08,metalness:.1,depthWrite:false}));
const wrapDraw=(g,S,f)=>{for(const dx of[-S,0,S])for(const dy of[-S,0,S]){g.save();g.translate(dx,dy);f();g.restore()}};
export const wood=(c,dir='v',w=.16,gap=.35)=>memo('w'+c+dir+w+gap,()=>M({map:tex('w'+c+dir+w+gap,512,w*8,(g,S)=>{
  const n=8,p=S/n;for(let i=0;i<n;i++){const k=rr(.86,1.12);g.fillStyle=shade(c,k);dir=='v'?g.fillRect(i*p,0,p,S):g.fillRect(0,i*p,S,p);
   for(let j=0;j<16;j++){g.strokeStyle=shade(c,rr(.7,1.15));g.globalAlpha=.35;g.lineWidth=rr(.5,2);const q=i*p+rr(2,p-2);g.beginPath();dir=='v'?(g.moveTo(q,0),g.bezierCurveTo(q+rr(-4,4),S/3,q+rr(-4,4),S*2/3,q,S)):(g.moveTo(0,q),g.bezierCurveTo(S/3,q+rr(-4,4),S*2/3,q+rr(-4,4),S,q));g.stroke()}
   g.globalAlpha=gap;g.fillStyle='#1c120a';dir=='v'?g.fillRect(i*p,0,3,S):g.fillRect(0,i*p,S,3);g.globalAlpha=1}})}));
export const plaster=(c,v=.06)=>memo('p'+c+v,()=>M({map:tex('p'+c+v,512,3,(g,S)=>{g.fillStyle=c;g.fillRect(0,0,S,S);for(let i=0;i<420;i++){const x=rr(0,S),y=rr(0,S),r=rr(8,70),k=rr(1-v,1+v);g.globalAlpha=.16;g.fillStyle=shade(c,k);wrapDraw(g,S,()=>{g.beginPath();g.ellipse(x,y,r,r*rr(.3,.8),rr(0,3),0,7);g.fill()})}g.globalAlpha=1})}));
export const brick=(c,m='#cbbfae',bw=.24,bh=.075,v=.16)=>memo('b'+c+m+bw+bh,()=>M({map:tex('b'+c+m+bw+bh,1024,bw*8,(g,S)=>{const px=S/(bw*8),W=bw*px,n=Math.round(S/(bh*px)/2)*2,Hh=S/n;g.fillStyle=m;g.fillRect(0,0,S,S);for(let j=0;j<n;j++)for(let i=0;i<8;i++){const x=i*W+(j%2)*W/2;g.fillStyle=shade(c,rr(1-v,1+v));for(const d of[0,-S])g.fillRect(x+d+2,j*Hh+2,W-4,Hh-4)}})}));
export const stones=(c,m,sz=.3,v=.12)=>memo('s'+c+m+sz,()=>M({map:tex('s'+c+m+sz,1024,sz*8,(g,S)=>{ // 不规则石块
  const n=8,p=S/n;const P=[];for(let j=0;j<n;j++)for(let i=0;i<n;i++)P.push([(i+rr(.15,.85))*p,(j+rr(.15,.85))*p,shade(c,rr(1-v,1+v))]);
  const im=g.createImageData(256,256),k=S/256;const mm=col(m).convertLinearToSRGB();const cc=P.map(q=>col(q[2]).convertLinearToSRGB());
  for(let y=0;y<256;y++)for(let x=0;x<256;x++){let a=1e9,b=1e9,w=0;P.forEach((q,i)=>{let dx=Math.abs(q[0]-x*k),dy=Math.abs(q[1]-y*k);dx=Math.min(dx,S-dx);dy=Math.min(dy,S-dy);const d=Math.hypot(dx,dy*1.25);if(d<a){b=a;a=d;w=i}else if(d<b)b=d});
   const e=Math.min(1,Math.max(0,(b-a)/(p*.16)));const s=cc[w],o=(y*256+x)*4,nz=(R()-.5)*.05+(1-Math.min(1,a/p))*.06;im.data[o]=255*(mm.r+(s.r-mm.r)*e+nz);im.data[o+1]=255*(mm.g+(s.g-mm.g)*e+nz);im.data[o+2]=255*(mm.b+(s.b-mm.b)*e+nz);im.data[o+3]=255}
  const t=document.createElement('canvas');t.width=t.height=256;t.getContext('2d').putImageData(im,0,0);g.imageSmoothingQuality='high';g.drawImage(t,0,0,S,S)})}));
export const thatch=(c)=>memo('t'+c,()=>M({roughness:1,map:tex('t'+c,512,1.6,(g,S)=>{g.fillStyle=shade(c,.8);g.fillRect(0,0,S,S);for(let i=0;i<5200;i++){const x=rr(0,S),y=rr(0,S),l=rr(14,46);g.strokeStyle=shade(c,rr(.55,1.3));g.lineWidth=rr(.8,2.2);wrapDraw(g,S,()=>{g.beginPath();g.moveTo(x,y);g.lineTo(x+rr(-3,3),y+l);g.stroke()})}g.globalAlpha=.28;g.fillStyle='#1d1208';for(let j=0;j<4;j++)g.fillRect(0,j*S/4,S,7);g.globalAlpha=1})}));
export const tiles=(c,w=.24,h=.2,v=.12)=>memo('ti'+c+w+h,()=>M({map:tex('ti'+c+w+h,512,w*6,(g,S)=>{const W=S/6,n=Math.round(w*6/h/2)*2,H=S/n;g.fillStyle=shade(c,.45);g.fillRect(0,0,S,S);for(let j=0;j<n;j++)for(let i=-1;i<7;i++){g.fillStyle=shade(c,rr(1-v,1+v));const x=(i+(j%2)*.5)*W;g.beginPath();g.roundRect(x+1,j*H,W-2,H-3,[0,0,W*.45,W*.45]);g.fill()}})}));
export const floorT=(a,b,s=.3)=>memo('fl'+a+b+s,()=>M({roughness:.6,map:tex('fl'+a+b+s,512,s*4,(g,S)=>{const p=S/4;for(let i=0;i<4;i++)for(let j=0;j<4;j++){g.fillStyle=shade((i+j)%2?a:b,rr(.94,1.06));g.fillRect(i*p,j*p,p,p);g.strokeStyle='rgba(0,0,0,.25)';g.strokeRect(i*p,j*p,p,p)}})}));
export const cloth=(a,b,w=.3)=>memo('c'+a+b+w,()=>M({map:tex('c'+a+b+w,256,w*2,(g,S)=>{g.fillStyle=a;g.fillRect(0,0,S,S);g.fillStyle=b;g.fillRect(0,0,S/2,S)})}));
export const nacre=()=>memo('nacre',()=>M({roughness:.25,metalness:.1,emissive:'#fff0dc',emissiveIntensity:.10,map:tex('nacre',1024,1.2,(g,S)=>{const n=8,p=S/n;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const cs=['#f3e9e2','#e6eeea','#f4dfe0','#e3e6f0','#f6efdc','#dfeceb'];const G=g.createLinearGradient(i*p,j*p,(i+1)*p,(j+1)*p);G.addColorStop(0,cs[Math.floor(rr(0,6))]);G.addColorStop(.5,'#fffaf3');G.addColorStop(1,cs[Math.floor(rr(0,6))]);g.fillStyle=G;g.fillRect(i*p,j*p,p,p);g.strokeStyle='#5c4938';g.lineWidth=7;g.strokeRect(i*p,j*p,p,p)}})}));
// 贝壳灰泥，嵌着冲过孔的贝壳片
export const shellwall=()=>memo('shw',()=>M({map:tex('shw',1024,2.4,(g,S)=>{g.fillStyle='#e3c0b2';g.fillRect(0,0,S,S);for(let i=0;i<700;i++){const x=rr(0,S),y=rr(0,S),r=rr(8,30);g.globalAlpha=.2;g.fillStyle=shade('#dcb6a6',rr(.9,1.08));wrapDraw(g,S,()=>{g.beginPath();g.arc(x,y,r,0,7);g.fill()})}g.globalAlpha=1;for(let i=0;i<150;i++){const x=rr(0,S),y=rr(0,S),r=rr(15,27),a=rr(0,6);const c=['#fbf3ea','#f0d6d2','#d9e3df','#efe2c4'][i%4];wrapDraw(g,S,()=>{g.save();g.translate(x,y);g.rotate(a);g.fillStyle='rgba(80,50,40,.3)';g.beginPath();g.ellipse(2,3,r,r*.8,0,0,7);g.fill();g.fillStyle=c;g.beginPath();g.ellipse(0,0,r,r*.8,0,0,7);g.fill();g.fillStyle='#8c7466';for(const[p,q]of[[-.35,-.2],[.3,-.25],[0,.33]]){g.beginPath();g.arc(p*r,q*r,r*.2,0,7);g.fill()}g.restore()})}})}));
// 招牌只画图案，不放任何文字（全球玩家都要看得懂）
const P2=6.2832,IC={
 sack(g){g.beginPath();g.moveTo(-.5,-.45);g.quadraticCurveTo(-1,.9,-.6,.9);g.lineTo(.6,.9);g.quadraticCurveTo(1,.9,.5,-.45);g.closePath();g.fill();g.beginPath();g.moveTo(-.3,-.55);g.lineTo(-.6,-.95);g.lineTo(.6,-.95);g.lineTo(.3,-.55);g.closePath();g.fill()},
 bottle(g){g.beginPath();g.roundRect(-.42,-.3,.84,1.2,.18);g.fill();g.fillRect(-.16,-.95,.32,.75)},
 basket(g){g.beginPath();g.moveTo(-.9,-.05);g.lineTo(.9,-.05);g.lineTo(.6,.85);g.lineTo(-.6,.85);g.closePath();g.fill();g.beginPath();g.arc(0,-.05,.62,Math.PI,P2);g.stroke()},
 lamp(g){g.fillRect(-.45,.65,.9,.22);g.beginPath();g.ellipse(0,.1,.42,.55,0,0,P2);g.fill();g.beginPath();g.arc(0,-.4,.4,Math.PI,P2);g.stroke()},
 fish(g){g.beginPath();g.ellipse(-.2,0,.72,.4,0,0,P2);g.fill();g.beginPath();g.moveTo(.35,0);g.lineTo(.95,-.45);g.lineTo(.95,.45);g.closePath();g.fill()},
 flat(g){g.beginPath();g.ellipse(-.15,0,.62,.62,0,0,P2);g.fill();g.beginPath();g.moveTo(.35,0);g.lineTo(.95,-.35);g.lineTo(.95,.35);g.closePath();g.fill()},
 squid(g){g.beginPath();g.moveTo(-1,0);g.quadraticCurveTo(-.5,-.55,.2,-.25);g.lineTo(.2,.25);g.quadraticCurveTo(-.5,.55,-1,0);g.fill();for(const y of[-.2,0,.2]){g.beginPath();g.moveTo(.2,y);g.quadraticCurveTo(.6,y*3,.95,y*1.6);g.stroke()}},
 boat(g){g.beginPath();g.moveTo(-1,.25);g.lineTo(1,.25);g.lineTo(.65,.8);g.lineTo(-.65,.8);g.closePath();g.fill();g.beginPath();g.moveTo(.02,-.95);g.lineTo(.02,.1);g.lineTo(.8,.1);g.closePath();g.fill()},
 sun(g){g.beginPath();g.arc(0,0,.42,0,P2);g.fill();for(let i=0;i<8;i++){const a=i*P2/8;g.beginPath();g.moveTo(Math.cos(a)*.6,Math.sin(a)*.6);g.lineTo(Math.cos(a)*.92,Math.sin(a)*.92);g.stroke()}},
 gear(g){g.beginPath();for(let i=0;i<48;i++){const r=(i>>1)%2?.92:.7,a=i*P2/48;g.lineTo(r*Math.cos(a),r*Math.sin(a))}g.closePath();g.moveTo(.3,0);g.arc(0,0,.3,0,P2,true);g.fill()},
 watch(g){g.beginPath();g.arc(0,.12,.72,0,P2);g.stroke();g.beginPath();g.moveTo(0,-.3);g.lineTo(0,.12);g.lineTo(.32,.3);g.stroke();g.fillRect(-.12,-.95,.24,.3)},
 flower(g){for(let i=0;i<6;i++){const a=i*P2/6;g.beginPath();g.ellipse(Math.cos(a)*.55,Math.sin(a)*.55,.4,.27,a,0,P2);g.fill()}g.save();g.fillStyle='#f0b93a';g.beginPath();g.arc(0,0,.27,0,P2);g.fill();g.restore()},
 chair(g){g.fillRect(-.5,-.95,.17,1.9);g.fillRect(-.5,.05,1.05,.17);g.fillRect(.38,.05,.17,.9);g.fillRect(-.5,-.8,.17,.1);g.fillRect(-.36,-.75,.12,.7)}};
export function pic(list,{w=1.6,h=.5,bg=null,fg='#fff',r=.36,vert=false}={}){
  const k=720/Math.max(w,h),c=document.createElement('canvas');c.width=w*k;c.height=h*k;const g=c.getContext('2d');if(bg){g.fillStyle=bg;g.fillRect(0,0,c.width,c.height)}
  const n=list.length,R0=(vert?Math.min(c.height/n,c.width):Math.min(c.width/n,c.height))*r;
  list.forEach((q,i)=>{const p=(i+.5)/n;g.save();g.translate(vert?c.width/2:c.width*p,vert?c.height*p:c.height/2);g.scale(R0,R0);const cl=Array.isArray(fg)?fg[i%fg.length]:fg;g.fillStyle=g.strokeStyle=cl;g.lineWidth=.16;g.lineCap='round';IC[q](g);g.restore()});
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return new THREE.MeshStandardMaterial({map:t,transparent:!bg,roughness:.7,side:THREE.DoubleSide})}
// 字放进牌面：先一行，太小就分两行，再缩小
export function fit(s,w,h,font){const g=(fit.c=fit.c||document.createElement('canvas').getContext('2d'));const f=`"Patua One","${font}","WenQuanYi Zen Hei",sans-serif`;g.font=`100px ${f}`;const m=x=>g.measureText(x).width/100;const one=Math.min(h*.86,w*.97/m(s));let best={size:one,lines:[s],font:f};const p=s.split(' ');for(let i=1;i<p.length;i++){const a=p.slice(0,i).join(' '),b=p.slice(i).join(' ');const z=Math.min(h*.47,w*.97/Math.max(m(a),m(b)));if(z>best.size*1.08)best={size:z,lines:[a,b],font:f}}return best}
// ---------- 店 ----------
// 坐标：u 从门面正中向右（站在街上看），v 从门面向屋里，z 向上。单位米。
export class Shop{
  constructor(d){Object.assign(this,d);this.g=new THREE.Group();this.L={};this.cut=null;this.items=[];this.layer='base';}
  add(o){(this.L[this.layer]||(this.L[this.layer]=(()=>{const x=new THREE.Group();x.name=this.layer;this.g.add(x);return x})())).add(o);o.traverse(m=>{if(m.isMesh){m.castShadow=!(m.material.transparent&&m.material.opacity<.6);m.receiveShadow=true}});return o}
  on(l,f){const o=this.layer;this.layer=l;f();this.layer=o}
  mesh(g,m,u,z,v){const x=new THREE.Mesh(g,m);x.position.set(u,z,-v);return this.add(x)}
  // 方块：u,v 是左前角，z 是底
  box(u,v,z,w,d,h,m,ry=0){const g=new THREE.BoxGeometry(w,h,d),a=g.attributes.uv,s=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];const ox=u*1.37+v*.73,oy=z;for(let i=0;i<24;i++){const f=s[i>>2|0];a.setXY(i,a.getX(i)*f[0]+ox,a.getY(i)*f[1]+oy)}const x=this.mesh(g,m,u+w/2,z+h/2,v+d/2);x.rotation.y=ry;return x}
  cyl(u,v,z,r,h,m,r2=r,n=20){const g=new THREE.CylinderGeometry(r2,r,h,n),a=g.attributes.uv;for(let i=0;i<a.count;i++)a.setXY(i,a.getX(i)*6.28*r,a.getY(i)*h);return this.mesh(g,m,u,z+h/2,v)}
  ball(u,v,z,r,m,sy=1,n=14){const x=this.mesh(new THREE.SphereGeometry(r,n=r<.06?Math.min(n,9):n,n*.7|0),m,u,z,v);x.scale.y=sy;return x}
  rod(a,b,r,m){const A=new THREE.Vector3(a[0],a[2],-a[1]),B=new THREE.Vector3(b[0],b[2],-b[1]),l=A.distanceTo(B);const x=new THREE.Mesh(new THREE.CylinderGeometry(r,r,l,r<.012?5:r<.05?7:12),m);x.position.copy(A).lerp(B,.5);x.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),B.sub(A).normalize());return this.add(x)}
  ring(u,v,z,r,t,m,axis='v'){const x=this.mesh(new THREE.TorusGeometry(r,t,t<.02?5:t<.05?7:9,/*细*/r<.06?12:r<.13?18:r<.3?26:40),m,u,z,v);if(axis=='z')x.rotation.x=Math.PI/2;if(axis=='u')x.rotation.y=Math.PI/2;return x}
  disc(u,v,z,r,t,m,axis='v'){const x=this.mesh(new THREE.CylinderGeometry(r,r,t,r<.05?12:r<.15?20:36),m,u,z,v);if(axis=='v')x.rotation.x=Math.PI/2;if(axis=='u')x.rotation.z=Math.PI/2;return x}
  plate(u,v,z,w,h,m,ry=0){const x=this.mesh(new THREE.PlaneGeometry(w,h),m,u,z,v);x.rotation.y=ry;return x} // 中心点，牌子
  // 任意轮廓 pts=[[a,z]...]，holes 同；dir 'u' 沿门面，'v' 沿进深
  shape(pts,holes,t,m,{dir='u',at=0}={}){const s=new THREE.Shape(pts.map(p=>new THREE.Vector2(p[0],p[1])));for(const h of holes||[])s.holes.push(Array.isArray(h)?new THREE.Path(h.map(p=>new THREE.Vector2(p[0],p[1]))):(()=>{const q=new THREE.Path();q.absarc(h.c[0],h.c[1],h.r,0,Math.PI*2,true);return q})());
    const g=new THREE.ExtrudeGeometry(s,{depth:t,bevelEnabled:false,curveSegments:24});const x=new THREE.Mesh(g,m);
    if(dir=='u')x.position.set(0,0,-(at+t));else{x.rotation.y=Math.PI/2;x.position.set(at,0,0)}return this.add(x)}
  // 墙：dir u → at 是墙外面的 v；dir v → at 是墙左面的 u。holes=[a0,a1,z0,z1]
  wall(dir,at,a0,a1,z0,z1,t,m,holes=[]){if(globalThis.PLANM)m=globalThis.PLANM;let top=z1;if(this.cut&&z0<this.cut)top=Math.min(z1,this.cut);else if(this.cut)return;const f=1;
    const H=[],cuts=[];for(const h of holes){if(h.r){if(h.c[1]+h.r<top-.01)H.push({c:[f*h.c[0],h.c[1]],r:h.r});continue}const b=Math.min(h[3],top);if(b<=h[2])continue;if(h[2]<=z0+.001||h[3]>=top-.001||h[0]<=a0||h[1]>=a1)cuts.push([Math.max(a0,h[0]),Math.min(a1,h[1]),h[2]<=z0+.001?z0:h[2],b]);else H.push([[f*h[0],h[2]],[f*h[1],h[2]],[f*h[1],h[3]],[f*h[0],h[3]]])}
    // 碰到边的洞：把墙切成块
    const us=[a0,a1];cuts.forEach(c=>us.push(c[0],c[1]));const U=[...new Set(us)].sort((x,y)=>x-y);
    for(let i=0;i<U.length-1;i++){const m0=(U[i]+U[i+1])/2;let seg=[[z0,top]];for(const c of cuts)if(m0>c[0]&&m0<c[1])seg=seg.flatMap(([p,q])=>[[p,Math.min(q,c[2])],[Math.max(p,c[3]),q]].filter(s=>s[1]-s[0]>.005));
      for(const[p,q]of seg){const hh=H.filter(h=>{const x0=h.r?f*h.c[0]:f*h[0][0];return x0>=U[i]&&x0<U[i+1]&&(h.r?h.c[1]:h[0][1])>=p&&(h.r?h.c[1]:h[0][1])<q});this.shape([[f*U[i],p],[f*U[i+1],p],[f*U[i+1],q],[f*U[i],q]],hh,t,m,{dir,at})}}
  }
  // 水平的板：轮廓 [u,v]，可以挖空
  slab(out,inn,z,t,m){const f=p=>new THREE.Vector2(p[0],p[1]);const sh=new THREE.Shape(out.map(f));if(inn)sh.holes.push(new THREE.Path(inn.map(f)));const x=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:t,bevelEnabled:false}),m);x.rotation.x=-Math.PI/2;x.position.set(0,z,0);return this.add(x)}
  // 斜面：四个点 [u,v,z]，贴图沿坡
  quad(a,b,c,d,m,t=0){const P=[a,b,c,d].map(p=>new THREE.Vector3(p[0],p[2],-p[1]));const W=P[0].distanceTo(P[1]),Hh=P[0].distanceTo(P[3]);const n=new THREE.Vector3().subVectors(P[1],P[0]).cross(new THREE.Vector3().subVectors(P[3],P[0])).normalize();const v=[],uv=[],id=[];
    const Uo=P.map(p=>{const e=new THREE.Vector3().subVectors(P[1],P[0]).normalize(),f=new THREE.Vector3().crossVectors(n,e);const q=new THREE.Vector3().subVectors(p,P[0]);return[q.dot(e),q.dot(f)]});
    for(const s of t?[0,1]:[0])P.forEach((p,i)=>{v.push(p.x-n.x*t*s,p.y-n.y*t*s,p.z-n.z*t*s);uv.push(...Uo[i])});id.push(0,1,2,0,2,3);if(t){id.push(4,6,5,4,7,6);for(let i=0;i<4;i++){const j=(i+1)%4;id.push(i,i+4,j,j,i+4,j+4)}}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(id);const G=g.toNonIndexed();G.computeVertexNormals();return this.add(new THREE.Mesh(G,m))}
  // 四坡草顶
  hip(u0,u1,v0,v1,z0,z1,ridge,m,t=.28){const cu=(u0+u1)/2,cv=(v0+v1)/2,r=ridge/2;const A=[u0,v0,z0],B=[u1,v0,z0],C=[u1,v1,z0],D=[u0,v1,z0],E=[cu-r,cv,z1],F=[cu+r,cv,z1];this.quad(A,B,F,E,m,t);this.quad(C,D,E,F,m,t);this.quad(B,C,[F[0],F[1]+.01,F[2]],F,m,t);this.quad(D,A,E,[E[0],E[1]+.01,E[2]],m,t)}
  light(u,v,z,c='#ffcf8a',i=6,d=7){const p=new THREE.PointLight(c,i,d,1.6);p.position.set(u,z,-v);this.add(p);return p}
  leaf(u,v,z,r,c,n=9,m2){for(let i=0;i<n;i++){const a=rr(0,6.28),q=rr(0,r*.7);const b=this.ball(u+Math.cos(a)*q,v+Math.sin(a)*q,z+rr(-.3,.5)*r,rr(.32,.6)*r,flat(shade(c,rr(.75,1.25))),.75,8)}}
  flower(u,v,z,r,c,h=.3,n=14){for(let i=0;i<n;i++){const a=rr(0,6.28),q=Math.sqrt(R())*r;const x=u+Math.cos(a)*q,y=v+Math.sin(a)*q,k=z+h*rr(.6,1);this.rod([u+(x-u)*.4,v+(y-v)*.4,z],[x,y,k],.008,flat('#4d7a3a'));this.ball(x,y,k,rr(.035,.06),flat(Array.isArray(c)?c[i%c.length]:c,{roughness:.6}),.7,7)}}
  // 数字：价钱和时间
  num(raw,u,v,z,w,h,{fg='#fff',font='Ma Shan Zheng',align='center',layer='numbers',name='number',ry=0}={}){
    const q=fit(raw,w,h,font);const k=720/Math.max(w,h),c=document.createElement('canvas');c.width=w*k;c.height=h*k;const g=c.getContext('2d');g.font=`${q.size*k}px ${q.font}`;g.fillStyle=fg;g.textBaseline='middle';g.textAlign=align;
    q.lines.forEach((s,i)=>g.fillText(s,align=='left'?0:align=='right'?c.width:c.width/2,c.height*(i+.54)/q.lines.length));
    const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;
    this.on(layer,()=>{const m=this.plate(u,v,z,w,h,new THREE.MeshStandardMaterial({map:t,transparent:true,roughness:.7,side:THREE.DoubleSide}),ry);m.name=name})}
  // 登记一件家具：平面图、碰撞检查、交给 Codex 的清单都从这里来
  item(name,u,v,w,d,h,note,fn,o={}){this.items.push({name,u:+u.toFixed(2),v:+v.toFixed(2),w,d,h,note,...o});const l=o.hang?'hang':'items';this.on(l,()=>fn&&fn(u,v,w,d,h))}
  stair(u,v,w,n,dir,z,m,rise=.16,run=.3){for(let i=0;i<n;i++){const h=z+(i+1)*rise;if(dir=='+v')this.box(u,v+i*run,h-.06,w,run+.02,.06,m);if(dir=='+u')this.box(u+i*run,v,h-.06,run+.02,w,.06,m);if(dir=='-u')this.box(u-(i+1)*run,v,h-.06,run+.02,w,.06,m)}}
}

// 编草席：一张 .9×1.8，长边包布边，细细的草纹
export const straw=(a,b)=>memo('straw'+a+b,()=>M({map:tex('straw'+a+b,1024,3.6,(g,S)=>{const u=S/4;for(let i=0;i<4;i++)for(let j=0;j<2;j++){const x=i*u,y=j*2*u+(i%2?u:0);for(const o of[0,-S]){g.fillStyle=shade(a,rr(.95,1.05));g.fillRect(x,y+o,u,2*u);g.globalAlpha=.25;for(let k=0;k<2*u;k+=4){g.fillStyle=shade(a,rr(.8,1.1));g.fillRect(x,y+o+k,u,2)}g.globalAlpha=1;g.fillStyle=b;g.fillRect(x,y+o,7,2*u);g.fillRect(x+u-7,y+o,7,2*u);g.fillStyle=shade(a,.7);g.fillRect(x,y+o,u,2)}}})}));
