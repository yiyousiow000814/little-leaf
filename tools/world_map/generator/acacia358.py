# acacia358.py site/veg.png : broad-leaved wild trees on the dry ground of 风沙驿, 盐湾 and 沙漠绿洲 are umbrella trees; place and number stay
import json,sys,numpy as np
from PIL import Image
a=np.array(Image.open(sys.argv[1]));n=0
for j,i,k in json.load(open('/tmp/h/acacia358.json')):
    if a[j,i,0]>>2==k: a[j,i,0]=(14<<2)|(a[j,i,0]&3);n+=1
Image.fromarray(a).save(sys.argv[1]);print('umbrella trees',n)
