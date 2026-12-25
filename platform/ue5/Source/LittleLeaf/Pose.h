#pragma once
#include "Cafe.h"
#include "Clips.h"
#include <string>
namespace leaf {
constexpr double Pi=3.14159265358979323846,Rad=Pi/180.;
struct Pose {
    Point pos;
    double z=0, yaw=0, pitch=0, scale=1, length=1;
    double roll=0;
    bool actorVisible=true;
    std::array<float,21> shapes{};
    Point local(double f,double side)const {
        const double c=std::cos(yaw*Rad),s=std::sin(yaw*Rad);
        return pos+Point{f*c-side*s,f*s+side*c};
    }
};
inline double ramp(double t,double start,double end){return smooth((t-start)/(end-start));}
inline double pulse(double t,double x,double y,double u,double v){return ramp(t,x,y)*(1-ramp(t,u,v));}
inline double mix(double a,double b,double t){return a+(b-a)*t;}
inline Pose arc(Pose u,Pose v,double t,double h=.105){
    return {u.pos+(v.pos-u.pos)*t,mix(u.z,v.z,t)+h*4*t*(1-t)};
}
template<size_t N,size_t M>
inline double sample(const double (&data)[N][M],double t,int col,bool loop=false){
    t=loop?std::fmod(t,double(N)):std::clamp(t,0.,double(N-1));
    const auto i=size_t(t);
    return mix(data[i][col],data[(i+1)%N][col],t-i);
}
// Seed channels by actor and time interval, independent of frame rate and replay order.
inline double unitNoise(unsigned key){
    key^=key>>16;key*=0x7feb352du;key^=key>>15;key*=0x846ca68bu;key^=key>>16;
    return double(key)/4294967296.;
}
struct Expression {double blink,left,right,yaw,pitch,follow;};
inline Expression expression(double clock,unsigned id,double rest,double watch,double bearing=0){
    const double b=clock+id*.91;
    const double blinkTime=std::fmod(b,3.56)-.36-1.78*unitNoise(id*931u+unsigned(b/3.56));
    const double lookClock=clock+.71*id;
    const unsigned n=unsigned(lookClock/4.3);
    const unsigned seed=n*773u+id*1093u;
    const double t=std::fmod(lookClock,4.3)-.25-1.55*unitNoise(seed);
    const double ear=pulse(t,0,.16,.20,.55)*rest;
    const double echo=pulse(t,.12,.33,.34,.70)*rest*.39;
    const double hold=.76+.60*unitNoise(seed+1);
    const double focus=pulse(t,.10,.53,hold,hold+.53);
    const bool track=(n&1)&&bearing!=0.&&std::abs(bearing)<1.65;
    const double angle=track?std::clamp(bearing,-.52,.52):(((n+id)&1)?1.:-1.)*(.13+.27*unitNoise(seed+2));
    const double sign=angle;
    const double yaw=angle*focus*rest/Rad;
    return {pulse(blinkTime,-.075,0,.024,.14),sign>0?ear:echo,sign<0?ear:echo,
        mix(yaw,watch,ramp(std::abs(watch),0.,6.)),(-.095+.16*focus)*rest/Rad,.18*ramp(t,.22,.68)};
}
inline void brushMotion(Pose& tail,double clock,double weight){
    const unsigned n=unsigned(clock/4.86);
    const unsigned seed=971*n+333;
    const double t=(std::fmod(clock,4.86)-.42-1.89*unitNoise(seed))/(.75+.49*unitNoise(seed+1));
    const bool tipOnly=unitNoise(seed+2)<.38;
    const bool stretch=!tipOnly&&n%2==0&&unitNoise(seed+3)<.62;
    double a=stretch?.53+.18*unitNoise(seed+4):.14+.17*unitNoise(seed+4);
    if(!stretch&&unitNoise(seed+5)<.35)a*=-.67;
    const double lift=tipOnly?0.:std::abs(a)*.28*pulse(t,0,.54,.84,1.51);
    const double sweep=tipOnly?0.:a*(pulse(t,.17,.81,.87,1.52)-.12*pulse(t,1.28,1.50,1.51,1.89));
    const double tip=tipOnly?a*pulse(t,0,.24,.25,.69):a*(.52*pulse(t,.63,1.12,1.12,1.68)-.31*pulse(t,.13,.50,.50,.81));
    int i=15;
    for(double angle:{lift,sweep,tip}){
        tail.shapes[i++]=float(std::sin(angle)*weight);
        tail.shapes[i++]=float((1-std::cos(angle))*weight);
    }
}
// All paws use the same two-link solve. The bend plane points down and out.
template<class Set>
void arm(Set& set,const std::string& id,int side,Pose base,Pose target,bool show){
    const Point d=target.pos-base.pos;
    const double dz=target.z-base.z;
    const double span=std::max(.001,std::hypot(d.len(),dz));
    const Point pole=base.local(-.32,side*.72)-base.pos;
    const double dot=(d.x*pole.x+d.y*pole.y-dz)/(span*span);
    const Point bend=pole-d*dot;
    const double bz=-1.-dz*dot;
    const double k=std::sqrt(std::max(.0001,.166*.166-span*span*.25))/std::max(.001,std::hypot(bend.len(),bz));
    Pose elbow{base.pos+d*.5+bend*k,base.z+dz*.5+bz*k};
    auto link=[&](Pose from,Pose to,double size,const char* key){
        const Point r=to.pos-from.pos;
        const double h=from.z-to.z;
        set(id+key+(side<0?"L":"R"),Pose{from.pos,from.z,std::atan2(r.y,r.x)/Rad,
            std::atan2(r.len(),h)/Rad,1,std::hypot(r.len(),h)/size},show);
    };
    link(base,elbow,.165,"Upper");
    link(elbow,target,.16,"Arm");
}
template<class Set>
void present(const Service& sim,double clock,Set set) {
    using S=Stage;
    const S stage=sim.stage;
    // Existing clip keys are in the original authored seconds.
    const double a=sim.age*(stage==S::Sit?2.15/(43.*Service::Beat):
        stage==S::Rise?2.05/(49.*Service::Beat):stage==S::Clear?2.18/Service::ClearTime:
        stage==S::Collect?.95/Service::CollectTime:stage==S::ServeMeal?1.55/Service::ServeTime:1.);
    const bool cooking=stage==S::Cook,rinse=stage==S::Rinse,entering=stage==S::Sit,rising=stage==S::Rise;
    const double arrive=entering?ramp(a,.15,.74):rising?1-ramp(a,1.36,2.01):double(stage>S::Sit&&stage<S::Rise);
    const double key=entering?(a-.69)/.99:rising?1-(a-.45)/.99:arrive;
    auto seat=[&](int col){return rising?sample(clips::Rise,key*16,col):sample(clips::Sit,key*16,col);};
    const double sit=std::clamp(seat(2),0.,1.);
    const double tuck=entering?ramp(a,1.62,2.14):rising?1-ramp(a,0,.52):arrive;
    const double gap=.233*(1-tuck);
    set("chair",Pose{{3.5,4.41+gap}},true);
    using D=Service::Drink;
    const auto drink=sim.drink;
    const double t=sim.drinkAge;
    const double mealAge=drink==D::Done?std::max(0.,t-3.):0.;
    // dining_pose.food_left and live_cast.eat use separate depletion and hand clocks.
    const double bites=12.*std::clamp(mealAge/Service::EatTime,0.,1.);
    const double eat=pulse(bites,0,.3,11.7,12.);
    const double offset=2.4*(sim.served+1);
    const double handClock=bites*3.30+.19*std::sin(bites*2.13+offset)+.062*std::sin(bites*5.17+offset);
    const double rhythm=std::sin(2.*Pi*handClock);
    const double order=stage==S::Order?pulse(sim.settled,.16,.47,1.18,1.53):0;
    const double pay=sim.ledger;
    const double press=pulse(pay,0,.32,.39,.65);
    const double offer=pulse(pay,.70,1.07,1.33,1.82);
    const double button=pulse(pay,.26,.333,.36,.49);
    const double tick=sim.ledger*60.-40.;
    const double toss=std::clamp((tick-34.)/23.,0.,1.);
    const double receive=pulse(tick,14,51,84,121);
    const double note=pulse(tick,120,179,418,468);
    const double glance=pulse(tick,175,238,307,354);
    const double cushion=pulse(tick,57,62,62,74);
    const double attend=pulse(tick,-23,2,402,472);
    const double follow=pulse(tick,27,37,41,68);
    const Pose give{{6.06+.05*follow,4.718},.793+.049*follow};
    const Pose take{{6.913+.024*cushion,4.718},.791-.04*cushion};
    const double cast=stage==S::Clear?pulse(a,0,.32,.64,.99):0;
    const double magic=stage==S::Clear?pulse(a/2.18,.12,.26,.325,.44):0;
    const double pickup=stage==S::Collect?ramp(a,.22,.95):0;
    const double serve=stage==S::ServeMeal?ramp(a,0,.77):0;
    const double clear=stage==S::Clear?ramp(a,1.29,2.18):0;
    const double wash=rinse?ramp(a,.141,.64):0;
    const bool loaded=stage==S::Carry||stage==S::ReturnPlate;
    const double holding=loaded?1:stage==S::Collect?ramp(a,0,.22):stage==S::ServeMeal?1-ramp(a,.77,1.1):
        stage==S::Clear?ramp(a,1.0464,1.29):rinse?1-ramp(a,.608,Service::DropTime):0;
    const double approach=stage==S::Collect?1-pickup:stage==S::ServeMeal?serve:stage==S::Clear?1-clear:rinse?wash:0;
    const Pose hand{sim.waiter.pos,0,sim.waiter.yaw};
    const Pose carried{hand.local(.597,0),.673+.013*sim.waiter.gait*std::abs(std::sin(sim.waiter.stride*6.59232))};
    const Pose counter{center(Stove),.524},table{{3.5,3.58},.566},sink{{10.5,1.552},.306};
    const double cooked=Service::plated(),elapsed=a-Service::Prep;
    const double engage=cooking?pulse(a,0,.69,cooked+.54,cooked+1.25):0;
    const double grip=cooking?pulse(a,.33,.8,cooked-.35,cooked-.03):0;
    const double cycle=std::fmod(elapsed,Service::VentPeriod);
    const double vent=pulse(cycle,Service::Vent,Service::Vent+.16,Service::Vent+.43,Service::Vent+.82);
    const double boil=std::sin(2*Pi*elapsed/2.6)*grip;
    const double pop=ramp(a,cooked+.055,cooked+.42);
    Pose pot=counter;
    pot.scale=pulse(a,.06,.57,cooked+.048,cooked+.088);
    pot.yaw=boil*1.35;
    set("pot",pot,cooking&&pot.scale>0);
    Pose cap=pot;
    // Projected knob travel from the original vent and final heat takes.
    // Interpolate only the solid lid. Vapor keeps its authored sample rate.
    constexpr double blow[]={0,.25,1.20,2.60,3.47,3.52,3.19,2.78,2.21,1.64,1.11,.70,.74,.63,.27,.09,0};
    constexpr double closing[]={0,0,.03,.08,.18,.33,.61,.96,1.34,1.72,2.08,2.37,2.59,2.73,2.76,2.68,2.56,2.45,2.28,2.14,1.97,1.80,1.64,1.48};
    auto sampleLift=[](const auto& keys,int last,double at){
        const double t0=std::clamp(at,0.,double(last));
        const int k=int(t0);
        return keys[k]+(keys[std::min(k+1,last)]-keys[k])*(t0-k);
    };
    const double remaining=Service::Recipe-elapsed;
    const double settle=Service::finish(Service::Recipe)-Service::Recipe;
    const double lift=remaining>.4?sampleLift(blow,16,(cycle-Service::Vent)*20):
        remaining>0?sampleLift(closing,23,(.4-remaining)*60):
        (settle>0?closing[23]*std::pow(1.-std::clamp(-remaining/settle,0.,1.),3):0.);
    cap.z+=(.18*boil*boil+lift)/(39.*std::sqrt(1.5));
    cap.pitch=(remaining>.4?.065*180./Pi:0.)*vent*std::sin((cycle-Service::Vent)*2*Pi/.82);
    set("potCap",cap,cooking&&cap.scale>0);
    const double seconds=sim.washAge;
    const double scrub=rinse?pulse(seconds,0,.30,19.72,20):0;
    // Lift vertically, then tilt towards the washer. Reverse in that order.
    const double liftPhase=std::min((seconds-.26)/.54,(20.-seconds)/.65);
    const double raise=rinse?smooth(2*liftPhase):0;
    const double slide=rinse?ramp(liftPhase,.50,1.):0;
    const double strokeFade=1-ramp(seconds,17.3,18.7);
    const double sw=5.9*(seconds-.8)+.52*std::sin(seconds*2.3);
    Pose plate=table;
    if(cooking)plate={counter.pos,counter.z+.12562*(1-pop),0,0,ramp(a,cooked+.012,cooked+.088)};
    if(stage==S::Collect)plate=arc(counter,carried,pickup);
    if(loaded)plate=carried;
    if(stage==S::ServeMeal)plate=arc(carried,table,serve);
    if(stage==S::Clear)plate=arc(table,carried,clear);
    if(rinse){
        // Keep the carrier level until clear of the faucet. Its underside must
        // be lower than the spout when the leading rim passes beneath it.
        plate=arc(carried,sink,wash,0.);
        // Untilted release above the rim, then settle through the opening.
        // Wait until the entire plate is inside the bowl before lowering.
        const double dishDrop=ramp(a,.648,.972);
        plate.z=mix(carried.z,.508,ramp(a,.105,.53))-(.508-sink.z)*dishDrop+.206*raise;
        plate.pos.y+=.120*slide;
        plate.yaw=-90;
        plate.pitch=-12*slide;
        plate.scale=1-ramp(seconds,19.88,20.);
    }
    const bool dish=(cooking&&a>cooked+.012)||(stage>=S::Collect&&stage<S::Rinse)||(rinse&&seconds<20);
    set("plate",plate,dish);
    const double reveal=stage==S::ServeMeal?ramp(a,.94,1.43):0;
    Pose lid=plate;
    lid.z+=.174*reveal;
    lid.scale*=1-smooth(reveal);
    set("lid",lid,dish&&stage<=S::ServeMeal&&reveal<1);
    const double portion=stage==S::Eat?1-(std::floor(bites)+ramp(bites-std::floor(bites),.40,.85))/12.:reveal;
    set("meal",Pose{table.pos,table.z+.042*(1.-portion),0,0,portion},portion>0);
    Pose crumbs=plate;
    crumbs.scale*=stage==S::Eat?ramp(mealAge,Service::EatTime-.72,Service::EatTime-.08):rinse?1-ramp(seconds,3,17):1.;
    set("crumbs",crumbs,dish&&stage>=S::Eat&&crumbs.scale>0);
    const Pose cup{Service::CupAt,Service::TableZ};
    Pose glass=cup;
    // Same service clock and original take0, carry0, serve0 wrist channels as live_cast.
    const bool making=drink==D::Make,bringing=drink==D::Bring,placing=drink==D::Place;
    const double waterWeight=making?ramp(t,0,.14):bringing?1:placing?1-ramp(t,2.42,2.6):0;
    const double takeKey=t<.40?15*t:t<.48?6+(t-.40)/.08:t<.93?7+6*(t-.48)/.45:
        t<2.74?13+4*(t-.93)/1.81:t<3.60?17+17*(t-2.74)/.86:
        t<4.055?34+7*(t-3.6)/.455:42+7*std::clamp((t-4.055)/.245,0.,1.);
    const double serveKey=t<.50?2*ramp(t,0,.50):t<.85?2+5*ramp(t,.5,.85):
        t<1.10?7+3*ramp(t,.85,1.1):t<1.55?10+3*ramp(t,1.1,1.55):13+6*ramp(t,1.55,1.85);
    const double waterButton=making?pulse(t,.24,.40,.48,.75):0;
    set("waterSwitch",Pose{{9.5,1.915-.006*waterButton},.701},true);
    const double takeTurn=making?ramp(takeKey,17,30):0;
    const double departTurn=making?ramp(takeKey,42,49):0;
    const double serveTurn=placing?pulse(t,.35,.85,2.25,2.60):0;
    const double travelKey=sim.waiter.stride*24/Walker::Cycle;
    auto waterKey=[&](int col){
        if(making){
            if(takeKey>=13&&takeKey<34){
                const double k=col>=6?ramp(takeKey,18,32):col>=3?ramp(takeKey,21,33):ramp(takeKey,17.5,31);
                return mix(clips::TakeWater[13][col],clips::TakeWater[34][col],k);
            }
            return sample(clips::TakeWater,takeKey,col);
        }
        if(bringing)return mix(clips::TakeWater[49][col],sample(clips::CarryWater,travelKey,col,true),ramp(t,0,.20));
        const double key=col>=3&&col<6?13+6*ramp(t,2.01,2.42):serveKey;
        return sample(clips::ServeWater,key,col);
    };
    // Unwrapped in the worker's local frame so the tray travels around the body.
    double staffYaw=hand.yaw;
    if(making) staffYaw=-90.-58.*takeTurn-32.*departTurn;
    if(bringing){
        // The first two cells are a single curved departure. Lead with the
        // inside foot rather than whipping the glass through two 90 degree pivots.
        const double arcYaw=180.-90.*ramp(t,0.,.39)+90.*ramp(t,.42,.91);
        staffYaw+=std::remainder(arcYaw-staffYaw,360.)*(1-ramp(t,.9,1.05));
    }
    if(placing) staffYaw+=27*serveTurn;
    // Match the original _staff_docking foot origin in the work cell. Ease out
    // through the last turn so navigation resumes without a pop.
    const double dock=making?pulse(t,0,.22,2.78,3.57):0.;
    const Point dockOffset=Point{-11./55.154,44.5/55.154-1.+.086+.040*waterButton}*dock;
    const Pose carrier{hand.pos+dockOffset,0,staffYaw};
    const double traySize=making?ramp(takeKey,28,34):bringing?1:placing?1-ramp(t,1.85,2.25):0;
    const double trayPush=placing?pulse(t,.50,.85,1.1,1.55):0;
    const double palmF=waterKey(3)+.046*trayPush,palmY=waterKey(4);
    const double palmZ=.684+.38*(waterKey(5)-.719)+.018*trayPush;
    const Pose support{carrier.local(palmF,palmY),palmZ};
    Pose tray{carrier.local(palmF+.062*traySize,palmY-.023*traySize),palmZ+.089*traySize,0,0,traySize};
    set("drinkTray",tray,traySize>0);
    const Pose onMachine{{9.5,1.899},.376};
    // The original sixteen Lift cells contain only the glass ABOVE the rim.
    // The platform remains inside the shaft until the last part of the stroke.
    const double platform=making?1-pulse(t,.46,.749,.75,1.45):1;
    set("glassLift",Pose{onMachine.pos,onMachine.z-.169*(1-platform)},true);
    if(making){
        // Clear the recess sideways before rising above the rack. Never lift through the nozzle.
        const double draw=ramp(t,3.71,3.96),liftWater=ramp(t,3.89,4.18);
        Pose edge{{9.5-.316*draw,onMachine.pos.y+.229*draw},onMachine.z+.018*draw};
        glass=arc(edge,tray,liftWater,.158);
        // Round the outside of the shoulder before landing on the saucer.
        const double sweepCup=4*liftWater*(1-liftWater);
        glass.pos.x-=.16*sweepCup;
        glass.pos.y-=.055*sweepCup;
        glass.scale=ramp(t,.75,1.45);
    }
    if(bringing)glass=tray;
    if(placing){
        glass=arc(tray,cup,ramp(t,.79,1.10),.075);
        glass.scale=1;
    }
    if(stage==S::Clear)glass.scale=sim.recallKey()<24.5?1.:0.;
    set("cup",glass,(drink>=D::Make||(stage>=S::Rise&&stage<=S::Clear))&&glass.scale>0);
    set("recall",Pose{cup.pos,cup.z+.104+.12*ramp(a,.723,1.03),-540*a,0,magic},magic>0);
    const double dip=rinse?pulse(seconds,.8,1.8,17.3,19.1):0;
    // Warm Basic wrist_stroke, transformed into the same plane as the dish.
    const double padY=plate.pos.y+.163-.038*std::cos(sw)*strokeFade;
    const double padX=plate.pos.x-.155+.075*std::sin(sw)*strokeFade;
    const double surface=plate.z+.039+(padY-plate.pos.y)*std::tan(12*Rad*slide);
    const Pose sponge{{padX,padY},surface+.028,-90,-12*slide};
    auto pad=sponge;pad.scale=dip;
    set("sponge",pad,dip>0);
    set("stream",Pose{{10.5,1.548},.710145,0,0,pulse(seconds,0,.05,19.95,20),.728},rinse);
    for(int i=0;i<5;i++){
        const double u=sw+i*1.8;
        set("foam"+std::to_string(i),Pose{{10.5+.17*std::cos(u*.49),1.665+.137*std::sin(u*.49)},.606+.017*std::sin(u),0,0,dip*(.76+.2*std::cos(u))},dip>0);
    }
    for(int i=0;i<7;i++){
        const double wave=i*2*Pi/7+.14*std::sin(i*5.);
        const bool finish=cooking&&a>cooked-.32;
        const double u=finish?(a-cooked+.32-i*.026)/.99:cooking?(cycle-Service::Vent-i*.052)/1.14:(a-.9-i*.026)/.57;
        const double h=smooth(u);
        const double r=.209+.119*h;
        const auto anchor=cooking?counter:table;
        const double scale=pulse(u,0,.29,.45,1)*(.78+.14*std::cos(i*4.));
        set("vapor"+std::to_string(i),Pose{anchor.local(r*std::cos(wave),r*std::sin(wave)),
            anchor.z+(finish?.2*(1-pop):cooking?.17:.063)+h*(.185+.067*std::sin(i*4.)),wave/Rad+u*49+i*25,0,scale,.8+.23*std::sin(i*3.4)},(cooking||stage==S::ServeMeal)&&scale>0);
    }
    const Pose bell{{6.13,4.5},.838-.015*button};
    set("bell",bell,true);
    const double turn=ramp(tick,112,155);
    set("page",Pose{{6.585,4.5},.683+.004*std::sin(turn*Pi),90,179*turn},turn>0&&turn<1);
    // Keep the purse on one palm through release, and on the other from contact.
    Pose purse=arc(toss>0?Pose{{6.106,4.718},.838}:give,toss<1?Pose{{6.913,4.718},.791}:take,toss,.168);
    purse.z+=.079;
    purse.scale=pulse(tick,10,22,75,95);
    purse.yaw=-65*smooth(toss);
    set("pouch",purse,purse.scale>0);
    // Nib traces two lines above the ledger. The ink settles at ticks 386 and 400.
    const double line=ramp(tick,251,266);
    const double sweep=ramp(tick,183,251)-line+ramp(tick,266,331);
    const double stroke=.029*std::sin(tick*.58)+.011*std::sin(tick*.96);
    const Pose penGrip{{6.951+.016*std::cos(tick*.43),4.19+.242*sweep},
                    .962-.104*line+stroke*glance,180,49};
    Pose pen=penGrip;
    pen.scale=pulse(tick,175,191,409,421);
    set("ledgerPen",pen,pen.scale>0);
    for(int i=0;i<2;i++){
        const double finish=i?400.:386.;
        const double fly=ramp(tick,finish-37.,finish);
        const double trace=ramp(tick,i?266.:183.,i?331.:251.);
        Pose word=arc(Pose{{6.796,4.19+.121*trace},.829-.104*i},
                      Pose{{6.58,4.32+.36*i},.711},fly,.20);
        word.scale=trace*(1.-fly);
        word.pitch=-72*fly;
        set("ink"+std::to_string(i),word,word.scale>0);
    }
    const double gleam=stage==S::Clear?magic:tick>=0?std::max(pulse(tick,50,59,72,89),pulse(tick,351,380,403,441)):
        cooking?pulse(a,cooked-.03,cooked+.16,cooked+.36,cooked+.71):stage==S::ServeMeal?pulse(a,.93,1.08,1.21,1.5):0;
    for(int i=0;i<8;i++){
        const Pose centerFX=stage==S::Clear?cup:tick>=0?Pose{{tick<96?6.903:6.56,tick<96?4.718:4.50},.735}:cooking?plate:table;
        const double angle=.785398*i+a*1.73,r=stage==S::Clear?.158:tick>=0&&tick<96?.148:.367;
        set("glint"+std::to_string(i),Pose{centerFX.local(r*std::cos(angle),r*std::sin(angle)),centerFX.z+.18+.122*std::sin(2.7*i+a*5),0,0,gleam*(.69+.29*std::sin(i+12*a))},gleam>0);
    }
    const double writing=std::sin(14*sim.settled);
    set("slip",Pose{hand.local(.373,-.068),.781,hand.yaw,-28,order},order>0);
    set("pen",Pose{hand.local(.335,-.017+.041*writing),.825,hand.yaw,32,order},order>0);
    const double broomWeight=pulse(sim.sweepAge,0,.13,.69,.85);
    const double swish=std::sin(sim.sweepAge*14.);
    Pose broom{sim.cleaner.pos+Point{-.098+.202*swish,.38},.006,90-18*swish,0,broomWeight};
    set("broom",broom,broomWeight>0);
    auto actor=[&](const std::string& id,const Walker& source,bool visible=true){
        const bool guest=id=="guest",waiter=id=="waiter",chef=id=="cook",cleaner=id=="wash",clerk=id=="cashier";
        // Copy only scalar heading and turn channels, leave navigation untouched.
        const auto& w=source;
        const double facing=waiter?staffYaw:w.yaw;
        const double water=waiter?waterWeight:0;
        const double reach=waiter?holding:0;
        const double seatWeight=guest?sit:0;
        const double food=guest?eat:0;
        const double work=chef?engage:cleaner?scrub:0;
        const double wipePose=waiter&&rinse?pulse(sim.wipeAge,0,.31,.85,1.19):0;
        constexpr double cycleCells=Walker::Cycle;
        const double stepTime=w.stride*24/cycleCells;
        const auto gaitSample=[&](int column){return sample(clips::Stride,stepTime,column,true);};
        const double swing=w.gait*(1.-seatWeight)*(waiter&&loaded?ramp((w.pos-center(Stove)).len(),.65,1.02):1.);
        const double step=w.gait*std::sin(stepTime*Pi/12);
        const double sideStep=guest?std::sin(Pi*arrive):0;
        const double turnWeight=std::sin(Pi*w.turnPhase);
        const double bend=std::min(1.,std::abs(w.turnSpan)/60.);
        const double turnShift=-std::copysign(.02946,w.turnSpan)*std::sin(2*Pi*w.turnPhase)*bend;
        const double bob=swing*(gaitSample(2)+3.57)*.02182-.01855*turnWeight*bend;
        const double lift=bob-.105*seatWeight+.017*sideStep;
        const double lean=waiter?(.035*std::sin(approach*Pi)+.134*approach)*holding+.012*cast+.086*waterButton+.129*wipePose:
            guest?(.0068*seat(3)+.047*food+.073*press):cleaner?.098*scrub:clerk?.095*std::max(receive,note)+.025*glance:0;
        const double cookKey=12*std::max(0.,a+.7);
        Pose p{w.pos,lift,facing};
        p.pos=p.local(0,turnShift-.02182*swing*gaitSample(5)*(guest?ramp(std::abs(w.pos.x+.13),.14,.55):1.));
        const double counter=guest?pulse(pay,0,.31,1.74,2.31):0.;
        if(waiter)p.pos=p.local(.294*approach*holding+.015*cast+.063*waterButton+.181*wipePose,0)+dockOffset;
        if(guest){
            if(entering||rising||sit>0){
                const double x=std::abs(w.pos.x-3.5)+seat(0)*arrive;
                p.pos={3.5+(entering?-x:x),4.5+(.14-seat(1))*.82*arrive-.165*tuck-.14*std::sin(Pi*arrive)};
            }
            if(pay>=0)p.pos=p.local(.286*counter-.048*press,0);
        }
        // Original front sink standby: leave the spout and lift visible.
        if(cleaner){
            const double home=1.-ramp((w.pos-center(Wash)).len(),0.,.52);
            const double idle=rinse?0.:stage==S::Reset?ramp(a,0.,.24):1.;
            p.pos=p.pos+Point{.20,-.18}*(home*idle*(stage==S::ReturnPlate?1.-ramp(a,0.,.36):1.));
        }
        const double advance=chef?.316*work:cleaner?(.302-.107*slide)*work:0;
        p.pos=p.local(advance,0);
        auto put=[&](const char* tag,double front,double y,double z,double pitch=0,double yaw=0){
            set(id+tag,Pose{p.local(front,y),lift+z,facing+yaw,pitch},visible);
        };
        const unsigned identity=guest?1:waiter?2:chef?3:cleaner?4:5;
        const double rest=guest?seatWeight*(1-food):cleaner?0:
            (1-w.gait)*(1-work)*(1-reach)*(1-water)*(1-cast)*(1-order)*(clerk?1-attend:1.);
        double watch=0;
        if(guest&&seatWeight>.5&&(stage==S::Order||stage==S::ServeMeal||drink==D::Place)){
            const Point delta=sim.waiter.pos-w.pos;
            watch=std::clamp(std::remainder(std::atan2(delta.y,delta.x)/Rad-w.yaw,360.),-29.,29.)*
                (stage==S::Order?pulse(sim.settled,.01,.38,2.19,2.96):stage==S::ServeMeal?pulse(a,0,.35,1.,1.52):pulse(t,0,.36,1.95,2.58));
        }
        // A standby waiter can pick up a nearby guest in the forward field of view.
        // Alternate free glances with looks at the seated guest, never turn the feet for a glance.
        const bool standby=waiter&&!w.moving()&&((stage==S::Cook&&!sim.approachingStove)
                         ||(stage==S::Eat&&drink==D::Done));
        const Point toward=sim.guest.pos-w.pos;
        const double bearing=standby?std::remainder(std::atan2(toward.y,toward.x)-w.yaw*Rad,2.*Pi):0.;
        const auto mood=expression(clock,identity,rest,watch,bearing);
        const double follow=guest?0:mood.follow*mood.yaw;
        put("Body",0,0,0,-lean/Rad+swing*gaitSample(6),w.shoulders*swing+follow);
        // Head transform is world-space here. In Godot the head inherits the chest turn.
        const double idleLook=mood.yaw;
        Pose chest=p;
        chest.yaw+=w.shoulders*swing+follow;
        const double headYaw=idleLook+(clerk?-12*receive+note*(12-6*sweep):0)+-.18/Rad*rhythm*food+(waiter?-9*cast:0)+(guest?13*order:0)
            +(chef?sample(clips::Stove,cookKey,7)*21*grip:0)+2*step;
        double pitch=swing*(gaitSample(6)+gaitSample(7))+(clerk?-3*attend-7*receive-7*note-2*glance-6*pulse(tick,354,388,405,435):0)-6*seatWeight-11*food-9*work-lean*35
            -(waiter?13*order+8*cast+6*reach:0)-(guest?11*press+5*offer+8*pulse(pay,1.61,1.84,2.22,2.46):0);
        if(water>0){
            const double nod=placing?10*std::sin(Pi*ramp(t,2.25,2.60))+6*pulse(t,1.1,1.55,1.85,2.25):0;
            pitch=mix(pitch,-waterKey(2)-nod-5*waterButton,water);
        }
        Pose head{p.local(lean*.898,0),lift+.898*std::cos(lean),facing+headYaw+w.gaze*(1-water),pitch+mood.pitch};
        if(waiter&&making){
            head.yaw+=18*pulse(t,2.80,3.45,3.92,4.3);
            head.pitch-=4*pulse(t,.60,1.03,3.72,4.29);
        }
        if(waiter&&placing)head.yaw-=22*serveTurn;
        if(waiter)head.pitch-=9.*approach*holding+5.*reach;
        if(cleaner)head.pitch-=6.*scrub;
        head.roll=-.12*idleLook;
        head.actorVisible=visible;
        head.shapes[0]=float(mood.blink);head.shapes[1]=float(mood.left);head.shapes[2]=float(mood.right);
        const bool blink=mood.blink>.55;
        set(id+"Head",head,visible);set(id+"Face",head,visible&&!blink);set(id+"Blink",head,visible&&blink);
        Pose brush{p.local(-.175+.45*lean,0),lift+.50,facing,waiter?-5*reach:0};
        if(waiter){
            for(int i=0;i<14;++i)brush.shapes[i]=float(swing*sample(clips::Brush,stepTime,i,true));
            brushMotion(brush,clock,1.-swing);
        }
        set(id+"Tail",brush,visible);
        for(int side:{-1,1}){
            const int channel=side<0?0:3;
            // Match the original ankle trajectory using this rig's longer boot.
            const int joint=side<0?8:10;
            const double leg=swing*gaitSample(channel);
            const double foot=swing*gaitSample(joint+5)*.02182;
            const double calf=std::asin(std::clamp((foot-.182*std::sin(leg*Rad))/.304,-1.,1.))/Rad;
            const double shift=guest?seatWeight:0;
            // The paying guest steps in, plants at the bell, and backs out one foot at a time.
            const double transfer=guest?counter:work;
            const double footTravel=(guest?.286:cleaner?.195:.306)*(ramp(transfer,side>0?0.:.5,side>0?.5:1.)-transfer)
                +(guest?.048*press:0.)-(waiter?.063*waterButton+.181*wipePose:0.);
            const double strideAngle=std::asin(footTravel/.486)/Rad;
            const double thigh=strideAngle+mix(leg,84.,shift)+sideStep*side*16+(guest?side*9*std::sin(tuck*Pi):0);
            const double shin=strideAngle+mix(calf,8.,shift)-sideStep*12;
            const double plant=transfer>0?std::sin(Pi*std::clamp(transfer*2-(side>0?0.:1.),0.,1.)):0;
            const bool firstFoot=side*w.turnSpan<0.;
            const double pivotStep=firstFoot?ramp(w.turnPhase,.12,.49):ramp(w.turnPhase,.53,.91);
            const double waterStep=waiter&&making?ramp(takeKey,side<0?17.:23.,side<0?24.:31.):0;
            const double footPivot=waiter&&making?-58.*(waterStep-takeTurn):0;
            const double pivotYaw=(pivotStep-ramp(w.turnPhase,.15,.87))*w.turnSpan+footPivot;
            const double pivotLift=(firstFoot?.049:.0425)*std::sin(Pi*pivotStep)*bend;
            const double strideZ=.042*std::sin(Pi*waterStep)+pivotLift+.041*plant+.022*sideStep*(1+side*std::cos(Pi*arrive));
            const double ankleLift=swing*std::max(0.,(gaitSample(joint+4)+14.75)*.02182+bob);
            const double fold=ankleLift+(.182*std::cos(thigh*Rad)+.304*std::cos(shin*Rad)-.486)*swing;
            const double dx=-side*.139*std::sin(pivotYaw*Rad);
            const double dy=side*.139*std::cos(pivotYaw*Rad)-turnShift;
            put(side<0?"LegL":"LegR",dx*.35,side*.139-turnShift*.35,.486+strideZ,thigh,pivotYaw*.4);
            put(side<0?"ShinL":"ShinR",dx+.182*std::sin(thigh*Rad),dy,
                .486-.182*std::cos(thigh*Rad)+strideZ+fold,shin,pivotYaw);
            const Pose shoulder{chest.local(.049*reach+.793*lean,side*.264),lift+.793*std::cos(lean),clerk?w.yaw:0.};
            Pose target{chest.local(mix(.042,gaitSample(joint+1)*.02182,swing)+.55*lean,side*.372),
                lift+mix(.507,.793+gaitSample(joint)*.02182,swing)};
            if(cleaner && side>0 && broomWeight>0)
                target=arc(target,Pose{broom.local(-.10,0),.55},broomWeight,0);
            if(waiter && side<0 && rinse && sim.wipeAge>=0){
                const double wipe=wipePose;
                target=arc(target,Pose{{3.87,3.668+.116*std::sin(11*sim.wipeAge)},.61},wipe,0);
            }
            auto aim=[&](double f,double lateral,double z,double amount){
                target=arc(target,Pose{p.local(f,lateral),z},amount,0);
            };
            if(guest){
                const double high=food*.96*std::max(0.,-side*rhythm);
                const double mouthTurn=(head.yaw-w.yaw)*Rad;
                const double lateral=.092*side+.30*std::sin(mouthTurn);
                aim(.394-.007*side-.069*high,mix(side*.226,lateral,high),.635+.184*high,seatWeight);
                if(side<0)target=arc(target,Pose{bell.pos,bell.z+.055},press,.045);
                else target=arc(target,give,offer,.067);
            }
            if(clerk){
                const double weight=side<0?receive:note;
                // Raise outside the edge before reaching across the counter.
                const Pose ready{p.local(.145,side*.29),.814};
                target=arc(target,ready,ramp(weight,0,.53),.024);
                target=arc(target,side<0?take:penGrip,ramp(weight,.45,1),.033);
            }
            if(waiter){
                if(water>0){
                    Pose wrist=side<0?support:Pose{carrier.local(waterKey(6),waterKey(7)),waterKey(8)};
                    if(side>0 && making){
                        const double pressWater=pulse(t,0,.31,.565,.81);
                        const Pose switchContact{{9.5,1.990-.006*waterButton},.701};
                        wrist=arc(wrist,switchContact,pressWater,.016);
                        // The padded paw reaches the button only during the depression.
                        const double contact=pulse(t,.23,.392,.50,.75);
                        wrist.pos.y=std::max(wrist.pos.y,switchContact.pos.y+.054*(1.-contact));
                    }
                    target=arc(target,wrist,water,0);
                }
                if(side<0)aim(.348,-.163,.726,order);
                else{
                    aim(.296,.055+.041*writing,.861,order);
                    target=arc(target,Pose{{4.116,cup.pos.y},.818+.069*std::sin(a*7.)},cast,.06);
                }
            }
            if(chef){
                const double inset=(side>0?.36:.0);
                const double f=side>0?.684-inset+.004*boil:sample(clips::Stove,cookKey,5)/55.154;
                const double l=side>0?.359-.004*boil:-.338;
                const double z=side>0?.647:sample(clips::Stove,cookKey,4)/55.154;
                aim(f,l,z,grip);
            }
            if(cleaner){
                // Grip the near rim before lifting. The working paw moves in
                // only after the basin is clear and returns before lowering.
                const double inside=1-raise;
                const double edgeY=.304-.091*slide-.081*inside;
                const double reachRadius=.351-.057*inside;
                const double y=plate.pos.y+edgeY;
                Pose grasp{{plate.pos.x+side*std::sqrt(reachRadius*reachRadius-edgeY*edgeY),y},plate.z+.027+.088*inside+edgeY*std::tan(12*Rad*slide)};
                if(side<0) grasp=arc(grasp,Pose{sponge.pos,sponge.z+.069},dip,.034);
                target=arc(target,grasp,rinse?pulse(seconds,.065,.32,19.69,19.97):0,.145);
            }
            if(reach>0){
                const double inset=.246+.048*approach;
                Pose rim{plate.pos,plate.z-.006+.068*approach,p.yaw};
                rim.pos=rim.local(-inset,side*std::sqrt(.368*.368-inset*inset));
                target=arc(target,rim,reach,0);
            }
            arm(set,id,side,shoulder,target,visible);
        }
    };
    actor("guest",sim.guest,stage!=S::Closed&&!(sim.leaving&&!sim.guest.moving()));
    actor("waiter",sim.waiter);
    actor("cook",sim.cook);
    actor("wash",sim.cleaner);
    actor("cashier",Walker{center(Till)-Point{.225,0},180});
}
}
