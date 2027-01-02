# 红岩峡谷: the ground as the 3D world shapes it (sync package of 2026-12-27).
# redrock_heights.csv: cells of the 6 m height grid, value = (metres + 200) * 50, before and after; redrock_creek.csv: the line of the brook
import os,numpy as np
_D=os.path.dirname(os.path.abspath(__file__))
def heights():
    """columns, rows, metres before, metres after"""
    a=np.loadtxt(os.path.join(_D,'redrock_heights.csv'),delimiter=',',skiprows=1,dtype=int);return a[:,0],a[:,1],a[:,2]/50-200,a[:,3]/50-200
def creek():
    a=np.loadtxt(os.path.join(_D,'redrock_creek.csv'),delimiter=',',skiprows=1);return a[:,1:4]
def lay(G):
    """the finished ground takes the exact heights, but not where the map's own newer work differs (redrock_keep.csv)"""
    c,r,_,a=heights();G=G.copy();G[r,c]=a
    for x,y,z in np.loadtxt(os.path.join(_D,'redrock_keep.csv'),delimiter=',',skiprows=1,ndmin=2): G[int(y),int(x)]=z
    return G
