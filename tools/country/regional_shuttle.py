"""Low floor bodies on the individual #740 bus footprints. All dimensions in metres."""
import numpy as np
from maple_shuttle import (Coach, swatch, AXLES, END, RED, SHADE, IVORY, DARK, TEAL,
    CREAM, STEEL, BRASS, BRONZE, LIGHT, FABRIC, WOOD, PIPING, DECK, TURN, CABIN, GLASS,
    GASKET, MIRROR, X,Y,Z, rectangle, axis_vec)

# Exterior enamel, waist, upholstery, roof, interior trim
COLOURS={
    "cen":"789542 455632 66533c e6d6ad 90502e",
    "dou":"40855c 30553b 507975 fff1c9 ad693c",
    "dun":"507299 213f58 754344 dce9ee 79513a",
    "hai":"339fa7 1f6b76 429ca0 fff6dc b9784e",
    "he":"404e68 28334d 65545f 344358 85593d",
    "jiu":"993e2e 5a2823 6b3431 f5ddac 7c4232",
    "lu":"55738b 364958 71664d f5e5bd 82503a",
    "pass":"35648b 213d5f ba5937 e2eff4 714539",
    "sen":"497641 354531 4e685a efddab 884c2e",
    "sha":"df9a32 933730 177c81 ffe4b5 915132",
    "wu":"559590 256159 816d59 c3dfcd b57243",
    "xing":"574285 302653 455f8e e2ecff 956749",
    "yan":"bd5f35 68372f 405769 e5c69f 67382c",
    "ye":"f1a734 96542a 308885 ffe6af c77732",
    "ying":"ce748f 863952 95516c ffe6da 93503d"
}

class District(Coach):
    bays={"wu","dun","pass","hai","sen","yan","xing","cen","dou","ye","sha"}

    def __init__(self,region,size):
        super().__init__()
        self.region=region
        self.automatic=region in ('xing','he','wu')
        width,height,length=size
        self.sx=width/2.60960245
        self.end=length/2-.395
        e=self.end
        self.gates=[(-.608,.608)]
        if e>=3.47:self.gates.insert(0,(-e+.044,-e+1.055))
        self.axles=[[1.014,.458,e-.90],[1.014,.458,-e+(1.65 if len(self.gates)>1 else .92)]]
        if region=="yan":self.axles.insert(1,[1.014,.458,e-2.095])
        self.height=height
        self.crown=min(height,3.18)
        self.deck=self.crown-2.546
        self.cab_shift=END-e
        self.paints=[swatch(h) for h in COLOURS[region].split()]

    def since(self,fn,scale=1.,offset=0.,caps=False):
        # Only stretch the long unbroken roof and rails. Seat height, doors,
        # tread rise, tyres and glass radii are independent of overall length.
        start=[len(bank) for bank in self.groups]
        fn()
        for bank,n in zip(self.groups,start):
            for p in {id(r[0]):r[0] for r in bank[n:]}.values():
                if caps:p[:,2]+=np.sign(p[:,2])*(self.end-END)
                else:p[:,2]=p[:,2]*scale+offset

    def cabin(self):
        e=self.end
        stops=[-e]+[v for pair in self.gates for v in pair]+[e]
        self.panel(1,[.153,.447,0],1.677,2*e+.416,.046,.128,DECK)
        for a,b in zip(stops[::2],stops[1::2]):
            self.panel(1,[-.907,.446,(a+b)/2],.442,b-a,0,.121,DECK)
        self.panel(1,[1.065,.445,0],.154,2*e,0,.125,DECK)
        self.panel(1,[0,.514,0],.779,2*e+.21,.045,.006,TEAL)
        for side in (-1,1):
            for _,_,z in self.axles:
                self.panel(0,[side*.942,.823,z],1.126,.406,.147,.383,DARK,4,.027)
            self.panel(1,[side*.711,2.543,0],.133,2*e,.063,.052,WOOD)
            for z in np.linspace(-e+.63,e-.63,5):
                self.panel(1,[side*.711,2.507,z],.075,(2*e-.77)/5,.035,.016,CABIN)
            for a,b in (zip(stops[::2],stops[1::2]) if side<0 else [(-e,e)]):
                if b-a<.43:continue
                self.panel(0,[side*1.131,.863,.5*(a+b)],b-a-.03,.565,.026,.033,TEAL)
                self.panel(0,[side*1.108,1.127,.5*(a+b)],b-a-.02,.06,.018,.074,WOOD)
                if self.region=='lu':continue
                self.tube([side*.55,2.362,a+.084],[side*.55,2.362,b-.084],.019,BRASS)
                for z in np.linspace(a+.117,b-.117,2+int((b-a)/2.3)):
                    self.tube([side*.55,2.362,z],[side*.55,2.57,z],.018,BRONZE)
                for z in np.arange(a+.39,b-.19,.706):
                    self.tube([side*.55,2.362,z],[side*.55,2.249,z],.016,WOOD)
                    for u,v in [((0,0),(-.086,-.132)),((-.086,-.132),(.086,-.132)),((.086,-.132),(0,0))]:
                        self.tube([side*.55,2.249+u[1],z+u[0]],[side*.55,2.249+v[1],z+v[0]],.014,IVORY,6,False)
        self.panel(2,[0,.945,e+.21],1.85,.886,.04,.045,WOOD)
        self.since(self.cockpit,offset=self.cab_shift)
        for a,b in self.gates:
            self.panel(0,[-.788,1.427,b],.15,.237,.034,.087,TEAL)
            self.panel(0,[-.736,1.46,b],.117,.095,.014,.027,MIRROR)
            self.tube([-.741,1.378,b],[-.716,1.378,b],.031,TURN,16)
        # Window benches face the aisle. Reserve the complete stepwell plus
        # a separate landing wide enough to turn before walking to the rear.
        for side in (-1,1):
            x=.827*side
            for a,b in [(-e+(1.458 if side>0 else (1.14 if len(self.gates)>1 else .584)),-.707),
                        (1.549 if side>0 and self.region in self.bays else .707,e+.095)]:
                count=int((b-a)/max(.683,.6/self.sx))
                if count<=0:continue
                for z in np.linspace(a,b,count,endpoint=False)+(b-a)/(2*count):
                    high=any(abs(z-h[2])<.846 for h in self.axles)
                    seat_y=1.116 if high else .927
                    self.side_seat(x,z,seat_y,side)
                    self.seats.append([x*self.sx,seat_y+.075,z,0,-side])


    def side_seat(self,x,z,y,side):
        # Rotate the complete upholstered seat, including its feet, bolsters
        # and pull handle. Keep its width along the vehicle, even on minis.
        n=len(self.groups[0])
        self.seat(0,0,y)
        matrix=np.array([[0,0,side],[0,1,0],[-side,0,0]])
        for i in range(n,len(self.groups[0])):
            p,norm,*tail=self.groups[0][i]
            self.groups[0][i]=(p@matrix.T+[x,0,z],norm@matrix.T,*tail)

    def upper(self):
        # Star City's glass observation mezzanine is seated-only. The
        # envelope cannot fit a second full standing deck.
        e=self.end
        for s in (-1,1):
            self.panel(0,[s*1.06,3.568,0],2*e-.16,.843,.112,0,GLASS)
            self.trim(0,[s*1.072,3.568,0],2*e-.067,.921,.15,.063,TEAL)
            for z in np.linspace(-e+.04,e-.04,10):
                self.panel(0,[s*1.064,3.581,z],.066,.833,.029,.055,IVORY)
            self.panel(2,[0,3.55,s*e],2.08,.857,.099,0,GLASS)
            self.trim(2,[0,3.55,s*(e+.01)],2.19,.937,.117,.064,TEAL)
            for z in np.linspace(-e+.66,e-.684,7):
                self.panel(2,[s*.59,3.39,z],.58,.636,.153,.178,FABRIC,4,.055)
                self.panel(2,[s*.59,3.612,z-.09],.475,.167,.065,.07,IVORY)
        self.panel(1,[0,self.height-.067,0],2.231,2*e+.15,.218,.134,CREAM,6,.043)

    def local_service(self):
        h=self.region
        e=self.end
        # Adjacent to the centre door, on the window side of the aisle.
        # Keep a free landing on both sides of the stepwell. The bay begins
        # after the jamb and ends before the last seat.
        if h in ("jiu","he","ying"):
            # Period brass dial, a quiet service with linen rollers, or
            # a flower crest. All sit on the bulkhead below the rear glass.
            c=[0,1.093,e+.178]
            self.profile(c,2,[(-.031,.238),(-.011,.245),(.0,.222)],BRASS)
            self.tube(c,[0,1.093,e+.139],.214,CREAM,28)
            for i in range(12):
                t=i*np.pi/6
                x,y=np.sin(t),np.cos(t)
                if h=="ying":
                    if i%2:continue
                    self.tube([x*.103,1.093+y*.103,e+.131],[x*.103,1.093+y*.103,e+.119],.069,RED,12)
                else:self.tube([.161*x,1.093+.161*y,e+.13],[.19*x,1.093+.19*y,e+.13],.011,TEAL)
            if h!="ying":
                self.tube([-.103,1.141,e+.118],[0,1.093,e+.118],.015,DARK)
                self.tube([.117,1.195,e+.118],[0,1.093,e+.118],.01,DARK)
            self.tube([0,1.093,e+.13],[0,1.093,e+.099],.029,BRONZE,12)
        if h in ("dun","pass","yan","hai","ye"):
            # Slotted drains in the entry, below the step edge.
            for z in np.linspace(-.42,.42,10):
                self.panel(1,[-.565,.512,z],.196,.032,.016,.01,DARK)
        if h in ("pass","dun"):
            for i in range(4):
                self.panel(2,[(i-1.5)*.218,2.694,-e-.285],.176,.112,.042,.043,DARK)
                self.panel(2,[(i-1.5)*.218,2.694,-e-.313],.146,.077,.028,.033,TURN)
        if h=="lu":
            # Tall riders: move the grab point down to shoulder level at the
            # window posts, leave clear glass above it.
            for s in (-1,1):
                self.tube([s*1.067,1.654,.707],[s*1.067,1.654,e],.021,BRASS)
        if h in ("xing","he"):
            for x,y,z,_,direction in self.seats:
                s=-direction
                # Personal reading pods clip directly to the seat handle.
                self.tube([s*1.023,y+.491,z],[s*1.023,y+.674,z],.019,BRASS)
                self.panel(0,[s*1.018,y+.664,z],.212,.103,.047,.053,DARK)
                self.panel(0,[s*.986,y+.664,z],.151,.05,.021,.024,CABIN)
        if h not in self.bays:return
        z=1.112
        base=1.038 if any(abs(z-v[2])<.935 for v in self.axles) else .575
        self.panel(1,[.843,base,z],.478,.745,.042,.088,WOOD)
        for k in (-1,1):
            self.panel(0,[.861,(.524+base)/2,z+k*.286],.056,base-.493,.017,.379,TEAL)
        if h in ("dun","pass","hai","sen"):
            # Separate sports equipment, fishing rods or trail poles from
            # the passenger area with a rack and two retaining straps.
            for j in range(3):
                p=z+(j-1)*.187
                height=2.241-.071*j
                if h in ("dun","pass"):
                    self.panel(0,[.912,(base+height)/2,p],.145,height-base,.066,.058,[RED,CREAM,TEAL][j])
                    self.panel(0,[.874,height-.194,p],.145,.048,.014,.026,IVORY)
                    self.panel(0,[.839,base+.35,p],.079,.187,.022,.111,DARK)
                else:
                    self.tube([.934,base,p],[.897,height,p],.014,BRONZE)
                    self.tube([.922,base+.084,p],[.922,base+.425,p],.026,WOOD)
                    if h=='hai':self.tube([.923,base+.454,p],[.837,base+.454,p],.061,TEAL,12)
            for j in (-1,1):
                self.tube([1.07,base,z+j*.33],[1.07,1.97,z+j*.33],.022,TEAL)
            for y in (base+.179,1.936):
                self.panel(0,[.747,y,z],.708,.082,.025,.025,FABRIC)
                for k in (-1,1):self.panel(0,[.91,y,z+k*.331],.036,.082,.012,.352,BRASS)
        elif h in ("wu","yan","xing"):
            for j in (-1,1):
                self.tube([1.035,base,z+j*.313],[1.035,base+.97,z+j*.313],.024,BRONZE)
            for floor in range(2):
                y=base+.229+floor*.406
                self.panel(0,[.888,y,z],.554,.359,.062,.33,TEAL if floor else SHADE,4,.034)
                self.panel(0,[.715,y,z],.511,.049,.013,.035,BRONZE)
                self.panel(0,[.684,y,z],.159,.032,.013,.038,DARK)
                for k in (-1,1):
                    self.panel(0,[.708,y,z+k*.17],.034,.335,.011,.044,CREAM)
                    self.tube([.622,base,z+k*.326],[.622,base+1.04,z+k*.326],.017,BRASS)
                self.panel(1,[.844,y+.196,z],.468,.736,.047,.039,WOOD)
                self.tube([.622,y-.073,z-.32],[.622,y-.073,z+.32],.016,BRASS)
        else:
            # Woven market baskets, shade screens or island beach rolls.
            for k in (-1,1):
                p=z+k*.157
                self.panel(0,[.849,base+.205,p],.293,.345,.061,.361,WOOD)
                for j in range(5):
                    self.panel(0,[.662,base+.083+.064*j,p],.272,.035,.011,.025,BRONZE)
                for i in range(3):
                    self.tube([.857,base+.36,p+.076*(i-1)],[.86,base+.562+.055*i,p+.076*(i-1)],
                              .037,[FABRIC,IVORY,RED][i],10)
            self.tube([.593,base+.245,z-.31],[.593,base+.245,z+.31],.021,BRASS)
            for k in (-1,1):
                self.tube([.593,base+.245,z+.31*k],[.712,base+.029,z+.31*k],.021,BRASS)

    def equipment(self):
        e=self.end
        h=self.region
        def rack():
            for s in (-1,1):
                self.tube([s*.694,3.197,-1.18],[s*.694,3.197,1.18],.03,BRASS)
            for z in [-1.06,-.57,.0,.57,1.06]:
                self.tube([-.84,3.169,z],[.84,3.169,z],.034,STEEL)
        if h=='xing':
            self.upper()
            return
        if h in ('dun','pass','yan','sha','sen'):
            rack()
            for j in range(3):
                y=self.height-3.20
                z=(j-1)*.677
                self.panel(1,[0,3.20+y*.5,z],1.31,.619,.124,y,TEAL if j==1 else WOOD,4,.024)
                for s in (-1,1):
                    self.panel(1,[s*.438,self.height-.01,z],.044,.627,.019,.02,BRONZE)
                    self.panel(0,[s*.663,3.20+y*.5,z],.205,min(.046,y*.4),.013,.026,BRASS)
        if h in ('pass','dun','yan'):
            for _,r,z in self.axles:
                for side in [-1,1]:
                    for t in np.arange(20)*np.pi/10:
                        self.tube([side*1.144,r+.442*np.cos(t),z+.442*np.sin(t)],
                                  [side*1.178,r+.346*np.cos(t+.11),z+.346*np.sin(t+.11)],
                                  .014,STEEL if h!='yan' else DARK,5,False)
            if h=='pass':
                # Stowed between the bumper horns, within the surveyed length.
                self.panel(2,[0,.358,-e-.31],2.05,.193,.049,.077,TURN)
                for j in range(-4,5):
                    self.panel(2,[.207*j,.357,-e-.361],.093,.126,.023,.023,DARK)
        for side in (-1,1):
            if h in ('ye','hai','sha'):
                start=-e+1.18 if len(self.gates)>1 else -e
                count=round((e-start)/.271)
                w=(e-start)/count
                for j in range(count):
                    z=start+(j+.5)*w
                    self.panel(0,[side*1.189,2.47,z],w-.003,.205,.051,.133,IVORY if j%2 else RED)
            if h in ('jiu','sen','lu','cen','wu'):
                if side<0:continue
                for j in range(4):
                    self.panel(0,[side*1.171,.545+.126*j,0],1.377,.113,.015,.021,WOOD if j%2 else SHADE)
                for j in (-1,1):
                    self.panel(0,[side*1.184,.736,j*.608],.045,.495,.011,.018,BRASS)
            if h in ('he','dou','ying','xing'):
                for z in [-e+.28,e-.29]:
                    for i in range(3):
                        self.panel(0,[side*1.174,.901+i*.055,z],.341-i*.056,.029,.011,.017,IVORY)
            if h in ('dun','pass','yan'):
                for j in range(5):
                    self.panel(0,[side*1.173,.627+.065*j,e-.186],.29,.039,.014,.02,DARK)

    def build(self):
        self.wheels()
        self.flanks()
        self.since(self.roof,scale=self.end/END)
        self.since(self.ends,caps=True)
        self.cabin()
        self.lounge()
        for bank in self.groups:
            for p in {id(r[0]):r[0] for r in bank}.values():
                up=p[:,1]>2.546
                p[up,1]=2.546+(p[up,1]-2.546)*self.deck/(3.21626049-2.546)
        self.equipment()
        self.local_service()
        paint,shade,cloth,roof,grain=self.paints
        for bank in self.groups:
            for i,(p,n,q,rgb,k,b,joint) in enumerate(bank):
                for source,target in [(RED,roof if p[:,1].mean()>2.78 else paint),(SHADE,shade),
                                      (TEAL,shade),(FABRIC,cloth),(WOOD,grain)]:
                    if rgb is source[0]:rgb=target[0]
                bank[i]=(p,axis_vec(n/[self.sx,1,1]),q,rgb,k,b,joint)
            for p in {id(r[0]):r[0] for r in bank}.values():
                p[:,0]*=self.sx
                p[:,2]+=np.clip((p[:,2]-self.end)/.3915,0,1)*.0035
        return self.groups, [[0,.505,-self.end-.393],[0,.505,self.end+.393]]
