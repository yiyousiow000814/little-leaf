import json
R=json.load(open('/tmp/n/left_rows.json'))
H={}
for r in R:H.setdefault((r[0],r[2].split('/')[-1]),[]).append([list(r[4:10]),r[3],r[1],1])
for k in sorted(H):
    L=H[k];ch=True
    while ch:
        ch=False
        for i in range(len(L)):
            for j in range(i+1,len(L)):
                a,b=L[i][0],L[j][0]
                if all(a[q]-.25<b[q+1] and b[q]-.25<a[q+1] for q in(0,2,4)):
                    L[i]=[[min(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),max(a[3],b[3]),min(a[4],b[4]),max(a[5],b[5])],L[i][1]+L[j][1],min(L[i][2],L[j][2]),L[i][3]+L[j][3]];del L[j];ch=True;break
            if ch:break
    print('==',*k)
    for b,n,d,c in sorted(L,key=lambda x:x[2]):print('  u %.1f..%.1f v %.1f..%.1f y %.1f..%.1f 面%d 距%.1f 件%d'%(*b,n,d,c))
