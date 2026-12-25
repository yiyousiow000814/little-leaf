#pragma once
#include <array>
#include <cmath>
#include <algorithm>
#include <vector>
#include <utility>

namespace leaf {
struct Cell {
    int x, y;
    constexpr bool operator==(Cell b) const { return x==b.x && y==b.y; }
};
constexpr int Width=12, Depth=9;
constexpr double Wall=.26;
constexpr Cell Door{0,5}, Stove{8,1}, Drinks{9,1}, Sink{10,1}, Table{3,3}, Chair{3,4}, Book{6,4};
constexpr Cell Queue{5,3}, DrinkPoint{9,2}, SeatEntry{2,4};
constexpr Cell Chef{8,2}, Wash{10,2}, Till{7,4}, Bill{5,4}, Serve{4,3}, Pickup{7,1}, Aisle{4,4}, Drop{11,1};
constexpr std::array Furniture{Stove,Drinks,Sink,Table,Chair,Book};
enum class Permit { None, Cook, Cleaner, Cashier };
constexpr bool accessible(Cell p, Permit role=Permit::None) {
    if (p.x<0 || p.y<0 || p.x>=Width || p.y>=Depth) return false;
    for (auto f:Furniture) if (p==f) return false;
    if (p==Chef) return role==Permit::Cook;
    if (p==Wash) return role==Permit::Cleaner;
    if (p==Till) return role==Permit::Cashier;
    return true;
}
constexpr bool canStep(Cell a, Cell b) {
    const int dx=b.x-a.x, dy=b.y-a.y;
    return dx*dx+dy*dy<=2 && a!=b && accessible(a) && accessible(b)
        && accessible({a.x,b.y}) && accessible({b.x,a.y});
}
// Public routes deliberately cannot cross any exclusive workstation.
inline std::vector<Cell> route(Cell a,Cell b) {
    if (!accessible(a)||!accessible(b)) return {};
    struct Node { int cost=100000; Cell parent{}; bool used=false; };
    std::array<Node,Width*Depth> nodes{};
    auto at=[&](Cell p)->Node& { return nodes[p.y*Width+p.x]; };
    at(a).cost=0;
    for (;;) {
        int best=100000;
        Cell p{};
        for (int y=0;y<Depth;y++) for (int x=0;x<Width;x++) {
            auto& n=at({x,y});
            if (!n.used && n.cost<best) {p={x,y}; best=n.cost;}
        }
        if (best==100000) return {};
        if (p==b) break;
        at(p).used=true;
        for (int dy=-1;dy<=1;dy++) for (int dx=-1;dx<=1;dx++) {
            Cell q{p.x+dx,p.y+dy};
            if (!canStep(p,q)) continue;
            int score=best+(dx*dy?14:10);
            if (score<at(q).cost) {at(q).parent=p; at(q).cost=score;}
        }
    }
    std::vector<Cell> out{b};
    while (out.back()!=a) out.push_back(at(out.back()).parent);
    std::reverse(out.begin(),out.end());
    return out;
}
struct Point {
    double x=0,y=0;
    Point operator+(Point b) const {return {x+b.x,y+b.y};}
    Point operator-(Point b) const {return {x-b.x,y-b.y};}
    Point operator*(double t) const {return {x*t,y*t};}
    double len() const {return std::sqrt(x*x+y*y);}
};
constexpr Point center(Cell c) {return {c.x+.5,c.y+.5};}
inline double smooth(double u) { u=std::clamp(u,0.,1.); return u*u*(3.-2.*u); }
struct Walker {
    Point pos;
    double yaw, stride=0;
    std::vector<Point> path{};
    size_t next=0;
    double gait=0,gaze=0,shoulders=0;
    static constexpr double Cycle=24.*1.82013*.91*1.15*1.15/(39.*1.414213562373095);
    bool moving() const {return next<path.size();}
    void go(Cell from,Cell to) {
        path.clear(); next=0;
        for (auto p: route(from,to)) path.push_back(center(p));
    }
    double turnPhase=1,turnFrom=0,turnSpan=0;
    void restTurn(double target,double dt){
        double error=std::remainder(target-yaw,360.);
        if(turnPhase>=1 && std::abs(error)>2.){
            turnSpan=std::clamp(error,-90.,90.);
            turnPhase=0;turnFrom=yaw;
        }
        if(turnPhase<1){
            turnPhase=std::min(1.,turnPhase+dt/(.43+.14*std::abs(turnSpan)*.01745329252));
            yaw=turnFrom+turnSpan*smooth((turnPhase-.15)/.72);
            gaze+=(std::clamp(error,-32.,32.)-gaze)*(1.-std::exp(-13*dt));
        }
    }
    void turn(double target,double dt) {
        turnPhase=1;
        yaw+=std::clamp(std::remainder(target-yaw,360.),-492.743704*dt,492.743704*dt);
    }
    void walk(double dt,double speed,bool carrying=false) {
        if(moving())turnPhase=1;
        if(!moving()){gaze*=std::exp(-13*dt);shoulders*=std::exp(-7*dt);}
        gait=std::max(0.,gait-dt*7.);
        double left=speed*dt;
        bool steered=false;
        while(moving()&&left>0) {
            const Point d=path[next]-pos;
            const double distance=d.len();
            if(distance<.00001){pos=path[next++];continue;}
            const double target=std::atan2(d.y,d.x)*57.295779513;
            if(!steered){
                // Begin steering into an upcoming corner while the feet are still moving.
                double facing=target;
                if(distance<.21&&next+1<path.size()){
                    const Point onward=path[next+1]-path[next];
                    const double angle=std::atan2(onward.y,onward.x)*57.295779513;
                    facing+=std::remainder(angle-target,360.)*.5*smooth(1-distance/.21);
                }
                // cast_rig.orient uses 5.6 for free walking. Carried props follow next_angle.
                if(carrying)turn(facing,dt);
                else yaw+=std::clamp(std::remainder(facing-yaw,360.),-320.856365*dt,320.856365*dt);
                const double error=std::remainder(facing-yaw,360.);
                gaze+=(std::clamp(error,-32.,32.)-gaze)*(1-std::exp(-13*dt));
                shoulders+=(std::clamp(.28*error,-13.75,13.75)-shoulders)*(1-std::exp(-7*dt));
                steered=true;
            }
            const double step=std::min(left,distance);
            pos=pos+d*(step/distance); stride+=step; left-=step;
            gait=std::min(1.,gait+15.*step/speed);
            if(distance-step<1e-7)pos=path[next++];
        }
    }
};
enum class Stage { Closed, Enter, Sit, Order, Cook, Collect, Carry, ServeMeal, Eat,
                   Rise, Pay, Exit, Clear, ReturnPlate, Rinse, Reset };
struct Service {
    Stage stage=Stage::Closed;
    bool open=false, approachingStove=false, onDuty=false;
    enum class Drink { Idle, Fetch, Make, Bring, Place, Done };
    Drink drink=Drink::Idle;
    double drinkAge=0;
    static constexpr double EatTime=25.;
    // DiningPlacement.cup_offset on the starter table (34:17 top over 39:19.5 floor).
    static constexpr Point CupAt{3.5-.24*34/39,3.5-.33*34/39};
    static constexpr double TableZ=.566;
    static constexpr double ClearTime=43./30., RecallStart=.12, RecallSpan=.32;
    double recallKey() const {return (age/ClearTime-RecallStart)/RecallSpan*47.;}
    void nextDrink(Drink d){ drink=d; drinkAge=0; }
    static constexpr int MealPrice=200, StaffMinute=18+11+10+11;
    int coins=1200, served=0, payrollTicks=0;
    double age=0, settled=0;
    // The last vent must fully close before the covered dish can appear.
    static constexpr double VentPeriod=7.8, Vent=VentPeriod*.72;
    static double finish(double duration) {
        const double offset=std::fmod(duration,VentPeriod)-Vent;
        return offset>=0. && offset<.85?duration+.85-offset:duration;
    }
    static constexpr double Prep=1.5, Recipe=45.0, PayTime=134./60.;
    static double plated(){return Prep+finish(Recipe);}
    // The cashier's entry continues after the payer leaves. Original Daybook ticks at 60 Hz.
    double ledger=-1;
    static constexpr double EntryEnd=(40.+482.)/60.;
    Walker guest{{-2.76,10.8},-90}, waiter{center({3,0}),90};
    Walker cook{center({2,0}),0}, cleaner{center({4,0}),90};
    // Starter floor plan. Interior legs still go through the shared obstacle check.
    static void via(Walker& actor,Cell start,Cell corner,Cell dest){
        actor.go(start,corner);
        auto path=route(corner,dest);
        for(size_t i=1;i<path.size();++i)actor.path.push_back(center(path[i]));
    }
    static double doorHeading(){
        const Point look=center(Door)-center(Queue);
        return std::atan2(look.y,look.x)*57.295779513;
    }
    void startShift(){
        onDuty=true;
        via(waiter,{3,0},{3,1},Queue);
        via(cook,{2,0},{4,1},{7,2});
        cook.path.push_back(center(Chef));
        via(cleaner,{4,0},{4,1},{7,3});
        cleaner.path.push_back(center({9,3}));
        cleaner.path.push_back(center(Wash));
    }
    void enter(Stage s) {stage=s;age=settled=0;}
    // Match the original 30 Hz dispatch cadence without quantising the walking animation.
    static constexpr double Beat=1./30., StaffSpeed=1.8;
    static constexpr double CollectTime=.7, ServeTime=.8, DropTime=22*Beat;
    double washAge=-1, sweepAge=-1, departure=-1, wipeAge=-1;
    bool leaving=false, sweeping=false;
    unsigned substep=0;
    static bool due(double time,double limit){return time+1.e-7>=limit;}
    void assign(Walker& actor){
        // The assignment tick already consumed its rotation budget while handling the prop.
        const double heading=actor.yaw;
        actor.walk(Beat,StaffSpeed);
        actor.yaw=heading;
    }
    void billing(double dt,bool dispatch){
        if(departure<0)return;
        departure+=dt;
        if(ledger>=0) {
            ledger+=dt;
            if(dispatch && !leaving && due(ledger,PayTime)){
                coins+=MealPrice; ++served; leaving=true;
                via(guest,Bill,{4,5},Door);
                guest.path.push_back({-1.25,5.5});guest.path.push_back({-1.25,12.5});
            }
            if(due(ledger,EntryEnd))ledger=-1;
        }else if(!leaving&&!guest.moving()&&dispatch)ledger=0;
        if(!leaving&&!guest.moving())guest.turn(0,dt);
        // Floor cleaning can run while the guest is paying and the table is being cleared.
        if(sweepAge>=0)sweepAge+=dt;
        if(!dispatch)return;
        if(!sweeping&&departure-dt<10*Beat-1.e-7&&due(departure,10*Beat)){
            sweeping=true;
            cleaner.go({9,3},Serve);
            assign(cleaner);
        }else if(sweeping&&!cleaner.moving()&&sweepAge<0)sweepAge=0;
        else if(sweeping&&due(sweepAge,26*Beat)){
            cleaner.go(Serve,{9,3}); cleaner.path.push_back(center(Wash));
            assign(cleaner); sweeping=false;
            sweepAge=-1;
        }
    }
    void step(double dt) {
        const bool dispatch=(++substep%2)==0;
        if(stage==Stage::Closed&&open){
            if(!onDuty)startShift();
            guest=Walker{{-2.76,10.8},-90};
            via(guest,Door,{1,5},SeatEntry);
            guest.path.insert(guest.path.begin(),Point{-2.76,5.5});
            leaving=sweeping=false;
            washAge=departure=sweepAge=wipeAge=-1;
            enter(Stage::Enter);
        }
        if(stage!=Stage::Closed && ++payrollTicks==3600){coins-=StaffMinute;payrollTicks=0;}
        age+=dt;
        guest.walk(dt,stage==Stage::Sit&&guest.pos.x>=3.-1e-6?.48:
            stage==Stage::Rise?(guest.pos.x<4.-1e-6?.45:.96):1.5);
        waiter.walk(dt,StaffSpeed,stage==Stage::Carry||stage==Stage::ReturnPlate||drink==Drink::Bring);
        if(onDuty){
            cook.walk(dt,StaffSpeed); cleaner.walk(dt,StaffSpeed);
            if(!cook.moving())cook.restTurn(-90,dt);
            if(!cleaner.moving()){
                if(sweeping)cleaner.turn(90,dt);
                else if(stage==Stage::Rinse)cleaner.turn(-90,dt);
                else cleaner.restTurn(-90,dt);
            }
        }
        billing(dt,dispatch);
        switch(stage) {
        case Stage::Closed: break;
        case Stage::Enter:
            if(!waiter.moving())waiter.restTurn(doorHeading(),dt);
            if(dispatch&&!guest.moving()){
                guest.path.push_back({3.,4.5}); guest.path.push_back(center(Chair));
                enter(Stage::Sit);
            }
            break;
        case Stage::Sit:
            if(age>.35)guest.yaw=std::max(-90.,-492.743704*(age-.35));
            if(dispatch&&due(age,43*Beat)){
                waiter.go(Queue,Serve);assign(waiter);enter(Stage::Order);
            }
            break;
        case Stage::Order:
            guest.turn(-90,dt);
            if(!waiter.moving()){
                waiter.turn(180,dt);
                if(dispatch&&settled==0)settled=1.e-8;
                else if(settled>0)settled+=dt;
                if(dispatch&&due(settled,3.)){waiter.go(Serve,Queue);assign(waiter);enter(Stage::Cook);}
            }
            break;
        case Stage::Cook:
            if(dispatch&&due(age,plated())&&!approachingStove){
                waiter.go(Queue,Pickup);assign(waiter);approachingStove=true;
            }
            if(!waiter.moving()){if(approachingStove)waiter.turn(0,dt);else waiter.restTurn(doorHeading(),dt);}
            if(dispatch&&approachingStove&&(waiter.pos-center(Pickup)).len()<.012){
                waiter.pos=center(Pickup);waiter.path.clear();
                approachingStove=false;enter(Stage::Collect);
            }
            break;
        case Stage::Collect:
            waiter.turn(age>.65?32.:0.,dt);
            if(dispatch&&due(age,CollectTime)){
                via(waiter,Pickup,{6,1},Serve);assign(waiter);enter(Stage::Carry);
            }
            break;
        case Stage::Carry:
            if(dispatch&&!waiter.moving())enter(Stage::ServeMeal);
            break;
        case Stage::ServeMeal:
            waiter.turn(180,dt);
            if(dispatch&&due(age,ServeTime)){
                via(waiter,Serve,{9,3},DrinkPoint);nextDrink(Drink::Fetch);enter(Stage::Eat);
            }
            break;
        case Stage::Eat:
            drinkAge+=dt;
            if(dispatch&&drink==Drink::Fetch&&!waiter.moving())nextDrink(Drink::Make);
            if(drink==Drink::Make){
                waiter.turn(drinkAge>4.23?-134.:-90.,dt);
                if(dispatch&&due(drinkAge,4.3)){
                    waiter.stride=10.55*Walker::Cycle/24.;
                    via(waiter,DrinkPoint,{9,3},Serve);
                    const double yawBefore=waiter.yaw;
                    waiter.walk(dt,StaffSpeed);waiter.yaw=yawBefore;nextDrink(Drink::Bring);
                }
            }else if(dispatch&&drink==Drink::Bring&&(waiter.pos-center(Serve)).len()<=.030001){
                waiter.pos=center(Serve);waiter.path.clear();nextDrink(Drink::Place);
            }
            else if(drink==Drink::Place){
                waiter.turn(180,dt);
                if(dispatch&&due(drinkAge,2.6)){waiter.go(Serve,Queue);nextDrink(Drink::Done);}
            }else if(drink==Drink::Done){
                if(!waiter.moving())waiter.restTurn(doorHeading(),dt);
                if(dispatch&&due(drinkAge,EatTime+3.)){
                    nextDrink(Drink::Idle);guest.path.push_back({4.,4.5});guest.path.push_back(center(Aisle));enter(Stage::Rise);
                }
            }
            break;
        case Stage::Rise:
            if(dispatch&&due(age,49*Beat)){
                guest.stride=21.*Walker::Cycle/24.+.5;
                guest.pos=center(Aisle);guest.go(Aisle,Bill);guest.walk(dt,1.5);waiter.go(Queue,Serve);assign(waiter);
                departure=0;enter(Stage::Pay);
            }
            break;
        case Stage::Pay:
            if(dispatch&&guest.moving()&&due(age,.3))enter(Stage::Exit);
            break;
        case Stage::Exit:
            if(dispatch&&!waiter.moving())enter(Stage::Clear);
            break;
        case Stage::Clear:
            waiter.turn(180,dt);
            if(dispatch&&due(age,ClearTime)){
                via(waiter,Serve,{11,3},Drop);enter(Stage::ReturnPlate);
            }
            break;
        case Stage::ReturnPlate:
            if(dispatch&&!waiter.moving())enter(Stage::Rinse);
            break;
        case Stage::Rinse:
            if(age<=DropTime)waiter.turn(180,dt);
            if(dispatch&&due(age,DropTime)&&settled==0){
                via(waiter,Drop,{11,3},Serve);settled=age;
            }
            if(settled>0&&!waiter.moving()){
                if(wipeAge<0)wipeAge=0;
                if(wipeAge<1.2)waiter.turn(180,dt);else waiter.restTurn(doorHeading(),dt);
                if(wipeAge<1.2 && due(wipeAge+dt,1.2))waiter.go(Serve,Queue);
                wipeAge+=dt;
            }
            if(washAge>=0)washAge+=dt;
            else if(dispatch&&settled>0&&!sweeping&&!cleaner.moving())washAge=0;
            if(dispatch&&due(washAge,20.))enter(Stage::Reset);
            break;
        case Stage::Reset:
            if(dispatch&&due(age,1.4)&&!waiter.moving()&&!guest.moving())enter(Stage::Closed);
            break;
        }
    }
};
}
