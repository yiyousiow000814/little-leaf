import json,math,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
H=np.array(Image.open('h.png')).astype(float)/50-200
def hh(x,y):
  c=(x-3)/6;r=(y-3)/6;c0=np.floor(c).astype(int);r0=np.floor(r).astype(int);a=c-c0;b=r-r0
  return (H[r0,c0]*(1-a)+H[r0,c0+1]*a)*(1-b)+(H[r0+1,c0]*(1-a)+H[r0+1,c0+1]*a)*b
R=json.load(open('道路高度.json'))['道路']
if __name__=='__main__':
 for i,a,b in [(1967,50,220),(1969,2739,2949),(2473,559,738),(2505,3006,3225),(1971,2060,2230),(2520,1230,1380),(1992,20,301)]:
  P=np.array(R[i]['线形'],float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]
  s=np.arange(a-30,b+31,10.);Q=np.c_[[np.interp(s,d,P[:,k]) for k in range(3)]].T
  h=np.degrees(np.unwrap(np.arctan2(np.gradient(Q[:,1]),np.gradient(Q[:,0]))))
  print(i,a,b);print(' 向',np.round(h-h[0]).astype(int).tolist());print(' 路',np.round(Q[:,2],1).tolist());print(' 覆土',np.round(hh(Q[:,0],Q[:,1])-Q[:,2],1).tolist())
