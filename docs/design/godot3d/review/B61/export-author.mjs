import fs from 'node:fs';
import {createCanvas,CanvasElement,ImageData} from '@napi-rs/canvas';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
globalThis.document={createElement(name){if(name!=='canvas')throw Error(name);return createCanvas(1,1)}};
globalThis.HTMLCanvasElement=CanvasElement;globalThis.ImageData=ImageData;
globalThis.FileReader=class{async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend?.();}async readAsDataURL(blob){this.result='data:'+blob.type+';base64,'+Buffer.from(await blob.arrayBuffer()).toString('base64');this.onloadend?.();}};
const review=process.env.B61_REVIEW; if(!review)throw Error('Set B61_REVIEW to the absolute isolated review package directory');
const clean=x=>x?.split('#').length===2?'#'+x.split('#')[1]:x;
function convert(h){
 const c=h['颜色'], q=h['体量'][0], r=q['范围'], z0=q['底'],z1=q['顶'], roof=q['屋顶']; if(h['体量'].length!==1||roof['形']!=='平屋顶，一圈矮墙')throw Error('unexpected volume');
 const m={r,z0,z1, walls:q['墙料'], roof:{k:'flat',h:roof['升高'],m:roof['料'],top:roof['料'],ov:roof['出檐']}, band:q['楼层线']||0};
 const d={id:h['编号'],o:{trim:c['石线和框'],frame:c['窗框'],door:clean(c['大门']),idoor:clean(c['内门']),beam:c['梁'],lat:c['窗格木条'],eave:c['檐口木板'],glassframe:c['玻璃框']},masses:[m],floors:[],ex:[]};
 for(const f of h['里面']){
  const bands=f['墙'].map(b=>({z0:b['底'],z1:b['顶'],m:b['块'].map(k=>[k['体量']-1,k['形']])}));
  const wins=f['窗'].map(w=>{if(w['式']!=='木百叶拱窗')throw Error(w['式']);return {face:w['面'],at:w['在'],c:w['中'],w:w['宽'],h:w['高'],z0:w['底'],t:w['墙厚'],st:'louv'};});
  const doors=f['门'].filter(q=>q['大门']).map(w=>{if(!['木门','往上拉的大门'].includes(w['式']))throw Error(w['式']);return {face:w['面'],at:w['在'],c:w['中'],w:w['宽'],h:w['高'],th:w['墙厚'],kind:w['式']==='木门'?'plain':'gate',up:w['拉起'],col:clean(w['颜色']||c['大门'])};});
  const slab=[[[[r[0],r[1]],[r[2],r[1]],[r[2],r[3]],[r[0],r[3]]]]];
  d.floors.push({z:f['地板高'],H:f['层高'],bands,wins,doors,slab,flr:f['地面'],mh:{},sts:[],under:false});
 }
 for(const x of h['外面的东西']){
  let q={m:x['料'],z:x['底']};
  switch(x['东西']){
   case '铺地': Object.assign(q,{k:'pave',r:x['范围']}); break;
   case '方块': Object.assign(q,{k:'box',r:x['范围'],h:x['高']}); break;
   case '圆柱': Object.assign(q,{k:'cyl',u:x['u'],v:x['v'],r:x['半径'],h:x['高'],n:x['数']});break;
   case '杆': Object.assign(q,{k:'rod',a:x['起点'],b:x['终点'],r:x['半径']});break;
   case '斜面': Object.assign(q,{k:'slope',p:x['点']});break;
   default:throw Error(x['东西']);
  }d.ex.push(q);
 }
 return d;
}
for(const r of process.argv.slice(2)){
 let p=review+'/source/'+r+'.json';
 const h=JSON.parse(fs.readFileSync(p))[0], d=convert(h);
 fs.writeFileSync(review+'/source/'+r+'-reference-input.json',JSON.stringify(d));
 // Only remove unused furniture import: exterior specification has no EX.furn.
 const orig=fs.readFileSync(r+'/lao.js','utf8'); const source=orig.replace("import {furn} from './room.js';","const furn=()=>{throw Error('Unexpected furniture in exterior-only author export');};");
 if(source===orig)throw Error('missing expected import');
 fs.writeFileSync(r+'/outside-only.mjs',source);
 const {outside}=await import('./'+r+'/outside-only.mjs');
 const g=outside(d);g.updateMatrixWorld(true);
 let by=new Map(), rawTri=0;
 g.traverse(o=>{if(!o.isMesh)return; if(Array.isArray(o.material))throw Error('unexpected material array');
   let a=o.geometry.clone().applyMatrix4(o.matrixWorld);
   for(const k of Object.keys(a.attributes))if(!['position','normal','uv'].includes(k))a.deleteAttribute(k);
   if(!o.material.map&&a.attributes.uv)a.deleteAttribute('uv');
   if(!a.index)a.setIndex([...Array(a.attributes.position.count).keys()]);
   if(!a.attributes.normal)a.computeVertexNormals();
   a.groups=[];a.morphAttributes={};
   rawTri+=a.index.count/3;
   if(!by.has(o.material))by.set(o.material,[]);by.get(o.material).push(a);
 });
 const merged=new THREE.Group();
 for(const [m,list] of by){
  const geom=list.length===1?list[0]:mergeGeometries(list);
  if(!geom)throw Error('failed exact material batching');
  merged.add(new THREE.Mesh(geom,m));
 }
 const b=new THREE.Box3().setFromObject(merged);
 // Export exact textures and geometry. No camera, light, or renderer.
 let glb=await new GLTFExporter().parseAsync(merged,{binary:true,maxTextureSize:2048});
 fs.writeFileSync(review+'/candidate/'+r+'.glb',Buffer.from(glb));
 console.log(r,rawTri,'triangles',by.size,'materials',b.min.toArray(),b.max.toArray(),glb.byteLength,'bytes');
}
