from PIL import Image,ImageDraw
import numpy as np
logo=Image.open('logo.png').convert('RGBA')
cut=Image.new('L',logo.size)
ImageDraw.Draw(cut).polygon([(661,440),(666,430),(683,425),(721,446),(735,517),(673,517),(659,465),(660,452)],255)
def section(m):
 a=logo.copy()
 a.putalpha(Image.fromarray(np.minimum(m,np.asarray(logo.getchannel('A')))))
 return a
if __name__=='__main__':section(np.asarray(cut)).save('sprig.png')
title=section(255-np.asarray(cut))
