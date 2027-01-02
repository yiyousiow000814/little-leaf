import pickle,json,math,collections,numpy as np
from shapely.geometry import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
HOME={'house','machiya','stone','adobe','cabin','chalet','shop_b','hut','tower_b','stilt','flats','gassho','funaya'}
class Walk:
    def __init__(s,W):
        P=[];I=[];J=[];V=[]
        for r in W['roads']:
            if r['c'] in('ghost','trail') or r['l'].geom_type!='LineString' or r['l'].length<2 or r.get('tn'): continue
            n=max(1,int(r['l'].length/12));a=len(P)
            for i in range(n+1): p=r['l'].interpolate(i/n,normalized=True);P.append((p.x,p.y))
            for i in range(n): I.append(a+i);J.append(a+i+1);V.append(r['l'].length/n)
        P=np.array(P);s.P=P;s.K=cKDTree(P)
        for i,j in s.K.query_pairs(10,output_type='ndarray'):
            I.append(i);J.append(j);V.append(max(.5,math.dist(P[i],P[j])))
        n=len(P);s.G=coo_matrix((V,(I,J)),shape=(n,n)).tocsr();s.G=s.G.maximum(s.G.T)
        s.H=np.array([b['g'].centroid.coords[0] for b in W['blds'] if b['k'] in HOME and b['g'].area>35]);s.hd,s.hi=s.K.query(s.H)
    def dist(s,stops):
        d,i=s.K.query(np.array(stops));i=np.unique(i[d<45]);D=dijkstra(s.G,directed=False,indices=i,min_only=True,limit=3000);return s.hd+D[s.hi]
