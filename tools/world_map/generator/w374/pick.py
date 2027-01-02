import pickle,sys,random;from show import look
d=pickle.load(open(sys.argv[1],'rb'));g=d['gates'];kinds=sys.argv[2].split(',');random.seed(int(sys.argv[4]) if len(sys.argv)>4 else 3)
c=[i for i,v in g.items() if v[1] in kinds and (len(sys.argv)<6 or v[0] in sys.argv[5].split(','))];s=random.sample(c,min(9,len(c)));print([(i,g[i][:4]) for i in s]);look(sys.argv[1],s,sys.argv[3],r=13,N=520)
