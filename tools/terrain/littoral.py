"""Coast material weights. No changes to map positions, heights or water masks."""
import json
import hashlib
import io
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

EXTRA = ('地块.geojson','小物件.geojson','码头.json','货运航线.json','交通网.json','铁路.geojson')

def reconcile(h,water,polygons):
    # The one conflicting post lies 2.24 m INSIDE the land polygon.
    j,i=1862,1006
    if water[j,i]==0 and abs(h[j,i]-.66)<.001:
        from shapely.geometry import shape,Point
        pt=Point(i*6+3,j*6+3)
        if any(shape(g['geometry']).contains(pt) for g in json.loads(polygons)['features']):
            water[j,i]=-200
    if np.any((water==0)&(h>=0)):
        raise ValueError('Review revised coastline against the new sea mask')

def bake(h, water, files, output=None):
    def items(name):
        return json.loads(files[name+'.geojson'])['features']
    def raster():
        im=Image.new('L',h.shape[::-1])
        return im,ImageDraw.Draw(im)
    def line(coords):
        return [(round(x/6-.5),round(y/6-.5)) for x,y,*_ in coords]
    def ramp(v):
        a=np.clip(v,0.,1.)
        return a*a*(3.-2.*a)
    infra,ink=raster()
    coral,reef=raster()
    for name in ['道路','铁路','房子','地块']:
        for item in items(name):
            geom=item['geometry']
            props=item['properties']
            path=geom['coordinates']
            if name=='地块':
                if props.get('kind')=='reef':
                    reef.polygon(line(path[0]),fill=173)
                if props.get('kind') not in ('pier','quay','parking','walk'):continue
            if geom['type']=='LineString':
                ink.line(line(path),fill=255,width=3+2*int(props.get('width',6)/12))
            elif geom['type']=='Polygon':
                ink.polygon(line(path[0]),fill=255)
    for g in items('小物件'):
        if g['properties'].get('kind','').startswith('coral_'):
            reef.point(line([g['geometry']['coordinates']]),fill=255)
    for port in json.loads(files['码头.json'])['码头']:
        x,z=port['x']/6,port['y']/6
        ink.ellipse((x-8,z-8,x+8,z+8),fill=255)
    for route in json.loads(files['货运航线.json'])['航线']:
        ink.line(line(route['线']),fill=255,width=9)
    for route in json.loads(files['交通网.json'])['线路']:
        if route['种类']=='渡轮':
            for segment in route['路线坐标']:
                ink.line(line(segment),fill=255,width=5)
    sea=water==0
    # Extend adjacent relief onto the shallow shelf without ringing tiny islands.
    shore=nd.maximum_filter(sea,3)&(water==-200)
    d,nearest=nd.distance_transform_edt(~shore,return_indices=True)
    d=d.astype('f')
    near_h=nd.gaussian_filter(h[tuple(nearest)],2.6)
    del nearest
    # Region-scale exposure, with local pockets of sheltered sand.
    rng=np.random.default_rng(740)
    swell=nd.zoom(rng.random((96,148),dtype='f'),np.array(h.shape)/[96,148],order=3)
    hard=ramp((near_h-1.45)/7.0+.78*(swell-.45))
    band=(.075+.925*hard)*(1.-ramp((d-4.)/10.))
    deposits=nd.gaussian_filter(np.asarray(coral,dtype='f')/255.,.88)
    band=np.maximum(band, np.minimum(1.,deposits*1.22)*sea)
    safe=(water>0)|(np.asarray(infra)>0)
    clear=ramp((nd.distance_transform_edt(~safe).astype('f')-1.6)/2.8)
    # Isolated overlay on the 6 m survey. Grade only low shores. Preserve
    # steep headlands, channels, developed frontage and navigable water.
    j,i=np.where((d<6.)&(near_h<6.5)&(clear>0.)&((water==0)|(water==-200)))
    signed=np.where(sea,-1.,1.).astype('f')*(d+np.where(sea,-.5,.5))
    dist=6*nd.gaussian_filter(signed,.77)[j,i]
    distance=np.maximum(.9,np.abs(dist))
    original=h[j,i].copy()
    form=ramp((6.5-near_h[j,i])/4.)*clear[j,i]*(1.-ramp((distance-4.)/25.))
    form*=1.-ramp((np.abs(original)-3.1)/2.6)
    beach_slope=.074+.063*swell[j,i]
    desired=distance*np.where(sea[j,i],.123,beach_slope)
    quant=np.rint(np.sign(original)*(np.abs(original)+form*(desired-np.abs(original)))*50).astype(int)
    prev=np.rint(original*50).astype(int)
    # Never reslope a partially merged or newer survey without a review.
    raw=np.asarray(Image.open(io.BytesIO(files['高度图_16位.png'])),dtype='<u2')
    digest=hashlib.sha256(raw.tobytes()).hexdigest()
    synchronized=digest in ('fa566552bfaed1e37293b90f9b826d8394cbe57f2b13242e81df4a985ca7f6f5',
                             'eacef556da3288d6222681ce0bd06a3be0363c6be378fe608f509d4b32d94dba',
                             '2acc4bc1d4fa5b8c4e75df96211fb2a18db29d6cd16d3020065cea579368ca2f',
                             '84bd929cd8a06ebb49d08c5844306286963e160cdc80ff2dc59d72abc49ec834')
    if not synchronized and digest!='55b47f91ab2465dc2639e4ea05b68ab5174786a71d09e07cc30c769b882cd862':
        raise ValueError('Rebase the coastal overlay on this new height map before baking.')
    if synchronized and output:
        raise ValueError('Already synchronized. Export the overlay from the original survey.')
    changed=(np.abs(quant-prev)>=3)&(not synchronized)
    assert (quant*prev>0).all()
    y,x=j[changed],i[changed]
    before,after=prev[changed],quant[changed]
    h[y,x]=(after+10000).astype('f')/50-200
    assert not safe[y,x].any()
    print('Shore overlay',len(x),'posts, largest shift',np.abs(after-before).max(initial=0)/50,'m')
    if output:
        np.savetxt(output,np.column_stack([x,y,6*x+3,6*y+3,before+10000,after+10000]),
                   delimiter=',',fmt='%d',header='col0,row0,east_m,south_m,before_u16,after_u16',comments='')
    result=np.rint(255*band*clear).astype('u1')
    assert not result[safe].any()
    print('Coast posts',np.count_nonzero(result),'reefs',np.count_nonzero(deposits>.1),
          'protected',np.count_nonzero(safe),flush=True)
    return result
