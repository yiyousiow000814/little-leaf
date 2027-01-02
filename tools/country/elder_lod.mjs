// Build-time only. Run with node and meshoptimizer 1.3.0 (WASM).
import fs from 'node:fs';
import { MeshoptSimplifier as simplify } from 'meshoptimizer';
await simplify.ready;
const data=fs.readFileSync(0);
let pos=0;
function array(type) {
  let bytes=data.readUInt32LE(pos);
  pos+=4+bytes;
  return new type(data.buffer,data.byteOffset+pos-bytes,bytes/4);
}
while(pos<data.length) {
  const verts=array(Float32Array), faces=array(Uint32Array), opts=array(Uint32Array);
  for (let target of opts) {
    const [idx,err]=simplify.simplify(faces,verts,3,target*3,1,opts.length===1 ? ['Permissive'] : ['LockBorder']);
    const header=Buffer.alloc(8);
    header.writeUInt32LE(idx.byteLength);
    header.writeFloatLE(err,4);
    process.stdout.write(header);
    process.stdout.write(Buffer.from(idx.buffer,idx.byteOffset,idx.byteLength));
  }
}
