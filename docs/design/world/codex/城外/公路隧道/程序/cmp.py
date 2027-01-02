"""瘦身前后同角度对比：python3 cmp.py 名字 机位,…：差多少，和 /tmp/c.jpg（左旧右新）"""
import sys,numpy as np;from PIL import Image
k=sys.argv[1];A=sys.argv[2].split(',');o=Image.new('RGB',(1600,450*len(A)))
for i,a in enumerate(A):
    p=Image.open(f'/tmp/old/{k}_{a}.png').convert('RGB');q=Image.open(f'/home/user/tn/t/{k}/gd/图_{a}.png').convert('RGB');d=np.abs(np.asarray(p,int)-np.asarray(q,int)).max(2);print(k,a,'平均差 %.2f，差 12 以上的 %.2f%%'%(d.mean(),(d>12).mean()*100));o.paste(p.resize((800,450)),(0,450*i));o.paste(q.resize((800,450)),(800,450*i))
o.save('/tmp/c.jpg')
