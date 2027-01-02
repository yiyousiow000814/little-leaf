import pickle,collections,sys,os
d=f'/home/user/tn/t/{sys.argv[1]}/out/';T=pickle.load(open(d+'零件.pkl','rb'));R=collections.defaultdict(list)
for t in T:R[t['名'],t['材质']].append((len(t['件']),len(t['p'])))
print({k:v for k,v in R.items() if len(v)>2});print('种',len(T),{f:os.path.getsize(d+f)//1000 for f in os.listdir(d) if f.endswith(('glb','bin')) and '环境' not in f})
