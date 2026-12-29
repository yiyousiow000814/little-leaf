import csv,json,sys,os
from shapely.geometry import shape,Point
from shapely import STRtree
C=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../');D=sys.argv[1];n=b=0
for f in sorted(os.listdir(D)):
    g=[shape(x['geometry']).buffer(0) for k in('路面','房子') for x in json.load(open(f'{C}{f[:-4]}/地图/{k}.geojson'))['features']];t=STRtree(g)
    for r in csv.DictReader(open(D+'/'+f)):
        n+=1;p=Point(float(r['x']),float(r['y']))
        if len(t.query(p,predicate='within')):b+=1;print(f,r['x'],r['y'],r['kind'])
print(D,n,'落在路或房子里',b)
