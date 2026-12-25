#include "../Source/LittleLeaf/Pose.h"
#include <fstream>
#include <cassert>
#include <iostream>
using namespace leaf;
int main(){
    assert(Service::finish(5.)==5. && std::abs(Service::finish(6.)-6.466)<.00001);
    for (int t=0;t<30000;t++) {
        double duration=t*.001;
        double ready=Service::finish(duration);
        double cycle=std::fmod(ready,Service::VentPeriod);
        assert(ready>=duration && ready<=duration+.851);
        assert(cycle<=Service::Vent || cycle>=Service::Vent+.82);
    }
    static_assert(Width==12 && Depth==9 && Wall==.26 && Door==Cell{0,5});
    static_assert(accessible(Chef,Permit::Cook) && accessible(Wash,Permit::Cleaner) && accessible(Till,Permit::Cashier));
    static_assert(!accessible(Chef,Permit::Cleaner) && !accessible(Wash,Permit::Cook) && !accessible(Till,Permit::Cook));
    assert(!canStep({7,2},{8,3}));
    int checked=0;
    for (int i=0;i<Width*Depth;i++) for(int j=0;j<Width*Depth;j++){
        Cell a{i%Width,i/Width}, b{j%Width,j/Width};
        auto path=route(a,b);
        if(!accessible(a)||!accessible(b)){assert(path.empty());continue;}
        assert(!path.empty() && path.front()==a && path.back()==b);
        for(size_t k=1;k<path.size();k++) assert(canStep(path[k-1],path[k]));
        checked++;
    }
    assert(checked==99*99);
    for(int close=1;close<=int(Stage::Reset);close++) {
        Service s; s.open=true;
        int mask=0;
        for(int t=0;t<165*60;t++){
            s.step(1./60);
            mask|=1<<int(s.stage);
            if(int(s.stage)==close)s.open=false;
        }
        assert(mask==(1<<(1+int(Stage::Reset)))-1 && s.stage==Stage::Closed && s.served==1 && s.coins==1300);
    }
    std::ofstream track("Saved/Review/Motion.csv");
    assert(track);
    std::ofstream log("Saved/Review/UE-clock.csv");
    // Check fractional eyelid motion, asymmetric ear response and a moving
    // tail tip independent of the walk cycle on the same service that is filmed.
    int softBlink=0,earMotion=0,tipMotion=0,walkingTail=0,speaking=0,followSamples=0;
    Service s;s.open=true;bool done=false;
    for(int i=0;i<450*60;i++){
        s.step(1./60);
        if(s.served && s.stage==Stage::Closed)done=true;
        if(i%2&&(!done||(s.stage==Stage::Closed&&s.served==1))){
            log<<i/2<<","<<int(s.stage);
            for(const Walker* w:{&s.guest,&s.cook,&s.waiter,&s.cleaner})log<<","<<w->pos.x<<","<<w->pos.y<<","<<w->yaw<<","<<w->stride;
            log<<","<<s.ledger<<","<<s.washAge<<","<<int(s.drink)<<","<<s.leaving<<","<<s.sweepAge<<","<<s.wipeAge<<","<<s.coins<<","<<s.settled<<","<<s.drinkAge<<","<<s.approachingStove<<"\n";
        }
        if (i%3==0 && !done) {
            int count=0;
            Pose body,left,right;
            present(s,i/60.,[&](const std::string& key,Pose p,bool visible){
                assert(std::isfinite(p.pos.x+p.pos.y+p.z+p.yaw+p.pitch+p.scale));
                assert(p.length>.01 && p.length<3);
                assert(p.scale>=0 && p.scale<=1);
                if(key.ends_with("Face")&&p.actorVisible){
                    softBlink+=p.shapes[0]>.05f&&p.shapes[0]<.95f;
                    earMotion+=std::abs(p.shapes[1]-p.shapes[2])>.25f;
                }
                if(key=="waiterBody")body=p;
                if(key=="waiterUpperL")left=p;
                if(key=="waiterUpperR")right=p;
                if(key=="waiterTail"){
                    tipMotion+=std::abs(p.shapes[19])>.025f&&s.waiter.gait==0;
                    walkingTail+=s.waiter.gait>.8&&p.shapes[0]+p.shapes[1]>.1f;
                }
                if(key=="guestHead"&&s.stage==Stage::Order&&s.settled>.15&&s.settled<2.85)
                    speaking+=p.yaw>-82;
                ++count;
                track << i/3 << "," << int(s.stage) << "," << key << "," << p.pos.x << "," << p.pos.y << "," << p.z << "," << p.yaw << "," << p.pitch << "," << p.scale << "," << visible << "," << p.length << "\n";
            });
            // Body, shoulder origins and sleeves must share the same turn.
            const Point axis=right.pos-left.pos;
            assert((axis-(body.local(0,.528)-body.pos)).len()<1e-7);
            if(std::abs(body.yaw-s.waiter.yaw)>.7) ++followSamples;
            assert(count==108);
        }
    }
    std::cout<<"Blink samples "<<softBlink<<" ear samples "<<earMotion<<" tail idle/walk "<<tipMotion<<"/"<<walkingTail<<" gaze "<<speaking<<std::endl;
    std::cout<<"Rotating shoulder checks "<<followSamples<<std::endl;
    assert(followSamples>30);
    assert(softBlink>150 && earMotion>160 && tipMotion>100 && walkingTail>20 && speaking>20);
    assert(s.served>=3 && s.coins==1200+s.served*Service::MealPrice-7*Service::StaffMinute);
    std::cout << "PASS " << checked << " routes, 15 graceful closures, " << s.served << " paid visits in 450 seconds\n";
}
