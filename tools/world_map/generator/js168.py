# awnings before the shops: eight calm colours, plain and striped, in two widths
import sys
f=sys.argv[1]+'/sprites.js';p=open(f).read()
if 'awl_0' not in p:
    a="    awning: [1.1, g =>";assert p.count(a)==1
    C=[('#b5573f','#a34b35'),('#4f7358','#45664d'),('#46627f','#3d5670'),('#c99a45','#b98b3a'),('#7d5a6d','#6d4e5f'),('#4d8183','#437274'),('#8a6446','#7b583d'),('#c9beab','#b7ac98')];s=''
    for i,(c,d) in enumerate(C):
        for n,w in(('awl',5.0),('aws',3.5)):
            m=round(w/.5);t=w/m;alt=("'#f6efe0'" if i%3==0 else "'%s'"%d)
            s+="    %s_%d: [1.1, g => { box(g, .14, .85, %.1f, 1.5, 'rgba(40,36,48,.22)'); for (let i = 0; i < %d; i++) box(g, %.3f + i * %.3f, .5, %.3f, 1.4, i %% 2 ? %s : '%s'); box(g, 0, 1.13, %.1f, .1, 'rgba(255,255,255,.28)'); box(g, 0, -.16, %.1f, .1, 'rgba(50,34,26,.45)'); }],\n"%(n,i,w,m,-w/2+t/2,t,t+.01,alt,c,w,w)
    p=p.replace(a,s+a);open(f,'w').write(p)
print('js168')
