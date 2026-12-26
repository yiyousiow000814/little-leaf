# names that had no picture
_n={'car_b':'car2','sign_p':'psign'};c_=0
for i,t in enumerate(PT):
    if t[0] in _n: PT[i]=(_n[t[0]],)+tuple(t[1:]);c_+=1
print('renamed',c_)
for i,t in enumerate(PT):
    if t[0]=='kilnd': PT[i]=('kilnd',15161.6,6825.5,1.62,.9)
