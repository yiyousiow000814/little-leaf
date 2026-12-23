# the pre-drawn squares, bundled into a few files. python3 pack.py after bake.js
import glob,os,json,base64,collections
P=collections.defaultdict(dict)
for f in sorted(glob.glob('site/tiles/*.webp')):
    z,i,j=map(int,os.path.basename(f)[:-5].split('_'));P[f'{-z}' if z<-2 else f'2_{i>>1}'][f'{z}_{i}_{j}']=base64.b64encode(open(f,'rb').read()).decode()
os.makedirs('site/packs',exist_ok=True)
for k,v in P.items(): json.dump(v,open(f'site/packs/p{k}.json','w'),separators=(',',':'))
print(len(P),'packs',sum(os.path.getsize(f) for f in glob.glob('site/packs/*'))//1024,'KB')
