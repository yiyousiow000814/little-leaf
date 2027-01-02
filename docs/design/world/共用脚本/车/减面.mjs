// 成品 glb 减面：node 减面.mjs 进.glb 出.glb 目标三角数 [车里放宽几倍]
// 同一个误差管整辆车（车里的放宽），二分找到刚好不超过目标的误差；点沿用原来的，所以颜色、暗角、法线都不变。顺便去掉没有面积的三角、补好缺的法线。目标写 0 就只补法线
import {MeshoptSimplifier as S} from 'meshoptimizer';import fs from 'fs';
await S.ready;const [,,I,O,T_,K_]=process.argv,T=+T_,KI=+(K_||2.5);
const d=fs.readFileSync(I),n=d.readUInt32LE(12),J=JSON.parse(d.subarray(20,20+n).toString()),b0=28+n;
const W={SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
function A(i){const a=J.accessors[i],v=J.bufferViews[a.bufferView],o=b0+(v.byteOffset||0)+(a.byteOffset||0),c=a.count*W[a.type];if(a.componentType==5126){const r=new Float32Array(c);for(let k=0;k<c;k++)r[k]=d.readFloatLE(o+4*k);return r}const r=new Uint32Array(c);for(let k=0;k<c;k++)r[k]=a.componentType==5125?d.readUInt32LE(o+4*k):a.componentType==5123?d.readUInt16LE(o+2*k):d[o+k];return r}
const P=[];let fixed=0,before=0;
const NM=J.meshes.map((m,i)=>(J.nodes.find(n=>n.mesh==i)||m).name||'');
const isT=(C,a)=>C&&Math.abs(C[a*4]-.880)<.02&&Math.abs(C[a*4+1]-.807)<.02&&Math.abs(C[a*4+2]-.624)<.02;   // 车牌的字 #f1e8cf
for(const [mi,m] of J.meshes.entries())for(const p of m.primitives){const glass=NM[mi].includes('玻璃');
  const t=p.attributes,V=A(t.POSITION),N=A(t.NORMAL),C=t.COLOR_0!=null?A(t.COLOR_0):null,U=t.TEXCOORD_0!=null?A(t.TEXCOORD_0):null,U2=t.TEXCOORD_1!=null?A(t.TEXCOORD_1):null;let X=A(p.indices);before+=X.length/3;const nv=V.length/3;
  const F=new Float32Array(nv*3),keep=[];
  for(let i=0;i<X.length;i+=3){const a=X[i],b=X[i+1],c=X[i+2],e=[0,1,2].map(k=>V[b*3+k]-V[a*3+k]),f=[0,1,2].map(k=>V[c*3+k]-V[a*3+k]),g=[e[1]*f[2]-e[2]*f[1],e[2]*f[0]-e[0]*f[2],e[0]*f[1]-e[1]*f[0]],l=Math.hypot(...g);if(l<1e-10)continue;keep.push(a,b,c);for(const q of[a,b,c])for(let k=0;k<3;k++)F[q*3+k]+=g[k]}
  X=Uint32Array.from(keep);
  for(let v=0;v<nv;v++){const l=Math.hypot(N[v*3],N[v*3+1],N[v*3+2]);if(l<.5){const g=Math.hypot(F[v*3],F[v*3+1],F[v*3+2]);for(let k=0;k<3;k++)N[v*3+k]=g>0?F[v*3+k]/g:(k==1?1:0);fixed++}}
  const st=8,AT=new Float32Array(nv*st);for(let v=0;v<nv;v++){for(let k=0;k<3;k++)AT[v*st+k]=N[v*3+k];if(C)for(let k=0;k<4;k++)AT[v*st+3+k]=C[v*4+k];if(U)AT[v*st+7]=(U[v*2]*10+(U[v*2+1]%10)+(U2?U2[v*2]:0))}
  const G=[[],[],[],[]];for(let i=0;i<X.length;i+=3){const g=glass?3:U&&U[X[i]*2+1]>=9.5?1:(U2&&Math.round(U2[X[i]*2])==3||U&&Math.round(U[X[i]*2])==5||isT(C,X[i]))?2:0;G[g].push(X[i],X[i+1],X[i+2])}
  P.push({p,V,N,C,U,U2,AT,st,G:G.map(g=>Uint32Array.from(g))})}
const WT=[.35,.35,.35,.25,.25,.25,.12,2];
function run(e){let t=0;const R=P.map(q=>q.G.map((g,k)=>{if(!g.length)return g;if(k==3){t+=g.length/3;return g}const r=S.simplifyWithAttributes(g,q.V,3,q.AT,q.st,WT.map(w=>w*.02),null,0,e*[1,KI,.35][k],['ErrorAbsolute','Prune','Permissive'])[0];t+=r.length/3;return r}));return[t,R]}
let R=P.map(q=>q.G),e=0;
if(T>0){let lo=1e-5,hi=.06,b=null;for(let i=0;i<14;i++){e=Math.sqrt(lo*hi);const r=run(e);if(r[0]<=T){hi=e;b=r}else lo=e}e=hi;R=(b||run(hi))[1]}
const bin=[];let off=0;const nj=structuredClone(J);nj.accessors=[];nj.bufferViews=[];
function put(arr,type,ct,target,mm){const buf=Buffer.from(arr.buffer,arr.byteOffset,arr.byteLength);nj.bufferViews.push({buffer:0,byteOffset:off,byteLength:buf.length,target});const a={bufferView:nj.bufferViews.length-1,componentType:ct,count:arr.length/W[type],type};if(mm){a.min=[1e9,1e9,1e9];a.max=[-1e9,-1e9,-1e9];for(let i=0;i<arr.length;i++){const k=i%3;a.min[k]=Math.min(a.min[k],arr[i]);a.max[k]=Math.max(a.max[k],arr[i])}}bin.push(buf);off+=buf.length;const pad=(4-off%4)%4;if(pad){bin.push(Buffer.alloc(pad));off+=pad}nj.accessors.push(a);return nj.accessors.length-1}
let k=0,after=0;for(const m of nj.meshes)for(const p of m.primitives){const q=P[k],r=R[k++];const X=Uint32Array.from(r.flatMap(a=>[...a]));after+=X.length/3;const M=new Int32Array(q.V.length/3).fill(-1),L=[];for(let i=0;i<X.length;i++){if(M[X[i]]<0){M[X[i]]=L.length;L.push(X[i])}X[i]=M[X[i]]}
  const tk=(a,w)=>{const o=new Float32Array(L.length*w);L.forEach((v,i)=>{for(let j=0;j<w;j++)o[i*w+j]=a[v*w+j]});return o};
  const at={POSITION:put(tk(q.V,3),'VEC3',5126,34962,true),NORMAL:put(tk(q.N,3),'VEC3',5126,34962)};if(q.C)at.COLOR_0=put(tk(q.C,4),'VEC4',5126,34962);if(q.U)at.TEXCOORD_0=put(tk(q.U,2),'VEC2',5126,34962);if(q.U2)at.TEXCOORD_1=put(tk(q.U2,2),'VEC2',5126,34962);p.attributes=at;p.indices=L.length<65536?put(Uint16Array.from(X),'SCALAR',5123,34963):put(X,'SCALAR',5125,34963)}
nj.buffers=[{byteLength:off}];let js=Buffer.from(JSON.stringify(nj));js=Buffer.concat([js,Buffer.alloc((4-js.length%4)%4,32)]);const B=Buffer.concat(bin),h=Buffer.alloc(12);h.write('glTF',0);h.writeUInt32LE(2,4);h.writeUInt32LE(12+8+js.length+8+B.length,8);const c=(l,t)=>{const x=Buffer.alloc(8);x.writeUInt32LE(l,0);x.writeUInt32LE(t,4);return x};
fs.writeFileSync(O,Buffer.concat([h,c(js.length,0x4e4f534a),js,c(B.length,0x004e4942),B]));console.log(`${I.split('/').slice(-2).join('/')} ${before} → ${after} 误差 ${(e*1000).toFixed(2)} 毫米 补法线 ${fixed}`);
