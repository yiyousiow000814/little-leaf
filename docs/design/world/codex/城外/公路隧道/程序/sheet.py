import sys,os;from PIL import Image
n=sys.argv[2:];w=int(sys.argv[1]);W=1000;im=[Image.open(f'/home/user/tn/t/'+os.environ.get('TUN','环林公路_2739')+f'/gd/图_{k}.png').convert('RGB').resize((W,W*9//16)) for k in n];r=-(-len(n)//w);c=Image.new('RGB',(W*w,W*9//16*r))
for i,k in enumerate(im):c.paste(k,(i%w*W,i//w*W*9//16))
c.save('/tmp/s.jpg',quality=88)
