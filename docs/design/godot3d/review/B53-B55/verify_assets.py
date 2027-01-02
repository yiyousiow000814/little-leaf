"""Verify untouched author GLBs against the pinned repo objects (NumPy required)."""
import argparse, json, struct, hashlib, subprocess, collections
from pathlib import Path
import numpy as np

def git_blob(repo,sha):
    b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',sha])
    assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==sha,sha
    return b

def verify(repo,manifest):
    result={}
    for region,m in manifest['regions'].items():
        f=m['assets']; meta=json.loads(git_blob(repo,f['车.json'])); rows=[]
        for tier,n in zip(('近','中','远'),m['triangle_counts']):
            sha=f[f'车_{tier}.glb']; b=git_blob(repo,sha)
            assert b[:4]==b'glTF' and struct.unpack_from('<I',b,4)[0]==2
            nbytes,kind=struct.unpack_from('<II',b,12)
            assert kind==0x4e4f534a
            j=json.loads(b[20:20+nbytes]);base=nbytes+28
            def accessor(i):
                a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
                dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
                comp={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
                assert not a.get('sparse') and v.get('byteStride',dt.itemsize*comp)==dt.itemsize*comp
                return np.frombuffer(b,dt,int(a['count']*comp),base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,comp)
            nodes={}; triangles=0; global_bounds=[]; nan=0; degenerate=0; pivots=[]
            for node in j['nodes']:
                key=node['name']; pivot=np.asarray(node.get('translation',[0,0,0.]))
                assert not any(s in node for s in ('scale','rotation','matrix','children'))
                pivots.append(float(np.max(np.abs(pivot-meta['件'][key]['轴心']))))
                for prim in j['meshes'][node['mesh']]['primitives']:
                    p=accessor(prim['attributes']['POSITION']); normal=accessor(prim['attributes']['NORMAL'])
                    inds=accessor(prim['indices']).reshape(-1,3)
                    assert (inds.max()<len(p) and np.isfinite(p).all())
                    nbad=int(np.count_nonzero(~np.isfinite(normal))); nan+=nbad
                    a=p[inds];dz=int(np.count_nonzero(np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1)==0))
                    degenerate+=dz; triangles+=len(inds)
                    lo=p.min(axis=0)+pivot;hi=p.max(axis=0)+pivot;global_bounds.append((lo,hi))
                    nodes[key]={'triangles':len(inds),'min':lo.tolist(),'max':hi.tolist(),'zero_area_triangles':dz,'nonfinite_normal_components':nbad}
                    if key=='车身':
                        world=p+pivot; i=int(world[:,2].argmax());uv=accessor(prim['attributes']['TEXCOORD_0']);col=accessor(prim['attributes']['COLOR_0'])
                        nodes[key]['max_z_vertex']={'position':world[i].tolist(),'uv0':uv[i].tolist(),'color':col[i].tolist(),'index_references':int(np.count_nonzero(inds==i)),'vertices_z_gt_2_27':int(np.count_nonzero(world[:,2]>2.27)),'triangles_z_gt_2_27':int(np.count_nonzero((world[inds,2]>2.27).any(axis=1)))}
            lo=np.min([x[0]for x in global_bounds],axis=0);hi=np.max([x[1]for x in global_bounds],axis=0)
            whole=hi-lo; bw=nodes['车身']['max'][0]-nodes['车身']['min'][0]
            expected=m['dimensions_lwh']; expected_mirror=m['width_with_mirrors']
            error=np.abs(np.array([whole[2],bw,whole[1],whole[0]])-np.array([*expected,expected_mirror]))
            row={'tier':tier,'git_blob':sha,'size_bytes':len(b),'triangles':triangles,'expected_triangles':n,'parts':len(nodes),'bounds_min':lo.tolist(),'bounds_max':hi.tolist(),'body_width':bw,'whole_lwh':[whole[2],whole[0],whole[1]],'max_pivot_rounding_m':max(pivots),'nonfinite_normal_components':nan,'zero_area_triangles':degenerate,'dimensional_errors_m':error.tolist(),'dimension_pass':bool(np.max(error)<=.02),'nodes':nodes}
            assert triangles==n and nan==0 and max(pivots)<.0001,(region,tier,row)
            rows.append(row); print(region,tier,'faces',triangles,'body width',round(bw,5),'LWH incl mirrors',np.round(row['whole_lwh'],5),'max dim error',float(error.max()),'PASS' if row['dimension_pass']else'HOLD','degenerate',degenerate,flush=True)
        result[region]={'tiers':rows,'status':'HOLD_DIMENSION' if not all(x['dimension_pass']for x in rows) else 'STATIC_DIMENSIONS_PASS','authored_collision_boxes':{k:len(v)for k,v in meta['碰撞'].items()},'authored_color_presets':list(meta['颜色']),'seat_collision_note':'Author front-seat collision boxes belong to the body root; seat slide changes visual node only.'}
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--repo',required=True);ap.add_argument('--manifest',type=Path,default=Path(__file__).with_name('manifest.json'));ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
    result=verify(args.repo,json.loads(args.manifest.read_text(encoding='utf-8')));args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
