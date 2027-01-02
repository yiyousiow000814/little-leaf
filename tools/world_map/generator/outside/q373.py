exec(open('/tmp/cw/q372.py').read().split("if __name__")[0].replace('w371.pkl','w372.pkl'))
print('4851');roads(14459,3074,30);houses(14459,3074,16)
print('crane');roads(25493,11614,14)
for i in(254,255): print(i,[round(v) for v in B[i]['g'].bounds])
G=json.load(open('/tmp/h/ground372.json'))
for r,c,a,b in G:
    p=Point(c*6+3,r*6+3)
    for i in(254,255):
        if B[i]['g'].distance(p)<4: print(i,r,c,a/50-200,b/50-200,H[r,c],round(B[i]['g'].distance(p),1))
