exec(open('/tmp/w/an.py').read())
ANP=dict(aod=1.3,sun=(246,43),cl=(-.6,.62,.5),sky=['#f3f5f2','#d5ebf6','#9ad4f2','#5cb0ea','#2f86d6'],skyk=[0,.12,.36,.72,1],cirrus='#ffffff',river=True,
 clouds=[(5,[(.12,-.02,.5,.05)],.35,.9),(21,[(.62,-.03,.36,.20)],.08,1),(33,[(.02,-.04,.34,.13)],.14,1)],cpal=['#ffffff','#f1f6fb','#bfd3ee','#e2edf6'],fog='#e4eaf6',fogd=620,fog0=40,
 grass=('#b6d17c','#93b866'),sunc='#fff8ea',sunk=1.07,shc='#a9a9e0',shk=.90,bounce='#d2b0d0',term='#ff9a70',aoc='#8a88c6',glass=('#54688c','#a9c8dc'),cshad=0,bk=.45,bt=.93,sat=1.04,haze=(.05,.0,.7,'#fff3cc',.14),fogh=120,lampk=.12,lampc='#ffcf8a',lampclip=4)
def _h1(L):
    L['c']=np.where((L['I']==1)[...,None],L['c']*(1+.16*ss(-.6,.9,samp(T1,(L['Po'][...,0]+L['Po'][...,2]*.7)*.13,(L['Po'][...,1]+L['Po'][...,2]*.9)*.13))-.06)[...,None],L['c'])
    return glassover(L,warm=(1.16,.99,.70),k=.24),L['I']
HK=dict(hook1=_h1)

_a=math.atan2(DIR[1],DIR[0])
def sunrel(az,el):return (az,el)
ANP.update(sun=(297,41),river=False,cl=(-.5,.62,.5),clouds=[(5,[(.02,-.02,.34,.16)],.30,1.),(21,[(.60,-.03,.40,.14)],.10,1),(33,[(.30,-.03,.30,.08)],.12,1)],fog='#dfe9f5',fogd=520,sunk=1.03,sat=1.0,grass=('#abc67a','#8aae64'),haze=(.04,.0,.7,'#fff3cc',.07))
