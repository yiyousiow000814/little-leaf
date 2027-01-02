import sys,json
from PIL import Image
J=json.load(open(sys.argv[1]));n=len(J);c=2;w=800;ims=[Image.open(s['out']).convert('RGB') for s in J];h=max(round(i.height*w/i.width) for i in ims);o=Image.new('RGB',(w*c,h*((n+1)//2)))
for i,m in enumerate(ims):o.paste(m.resize((w,round(m.height*w/m.width))),(i%2*w,i//2*h))
o.save('/tmp/k/c.png')
