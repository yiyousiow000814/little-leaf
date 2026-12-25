#include "LeafEffects.h"
#include "Pose.h"
#include "ProceduralMeshComponent.h"
#include "Camera/CameraActor.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"

namespace {
constexpr double UnitCm=100./(39.*1.41421356237);
FColor Tint(double A,float R=1,float G=1,float B=1) {
    return FLinearColor(R,G,B,FMath::Clamp(float(A),0.f,1.f)).ToFColor(false);
}
}
bool FLeafEffects::Load() {
    TArray<uint8> Bytes;
    if(!FFileHelper::LoadFileToArray(Bytes,*(FPaths::ProjectContentDir()/TEXT("Leaf/LeafFX.bin"))))return false;
    FMemoryReader In(Bytes);
    int32 Magic=0;
    In<<Magic;
    if(Magic!=0x3146584e)return false;
    auto Read=[&](auto& Array,int32 MaxCount){
        int32 N=0;
        In<<N;
        if(In.IsError()||N<0||N>MaxCount)return false;
        Array.SetNum(N);
        if(N)In.Serialize(Array.GetData(),int64(N)*sizeof(Array[0]));
        return !In.IsError();
    };
    for(auto& Turn:Entries) for(auto& Keys:Turn){
        if(!Read(Keys,8))return false;
        for(auto& K:Keys)if(K.Cell.Page<0 || K.Cell.Page>4 || K.Slot<0 || K.Slot>7)return false;
    }
    In.Serialize(Rim,sizeof(Rim));
    for(auto& Row:Rim) for(auto& C:Row)if(C.Page!=5)return false;
    In.Serialize(Gas,sizeof(Gas));
    In.Serialize(Vent,sizeof(Vent));
    In.Serialize(EndHeat,sizeof(EndHeat));
    In.Serialize(Glasses,sizeof(Glasses));
    for(auto& C:Gas)if(C.Page!=7)return false;
    for(auto& Row:Vent)for(auto& C:Row)if(C.Page!=7)return false;
    for(auto& Row:EndHeat)for(auto& C:Row)if(C.Page!=7)return false;
    for(auto& C:Glasses)if(C.Page!=9)return false;
    // Atlas UVs use source dimensions even during asynchronous texture compilation.
    for(int I=0;I<10;++I){
        int32 W=0,H=0;
        In<<W<<H;
        if(W<=0||H<=0||W>16384||H>16384)return false;
        Batches[I].Size=FVector2D(W,H);
    }
    for(auto& Frame:Wash){
        In.Serialize(&Frame.X,6*sizeof(float));
        if(!Read(Frame.Marks,16)||Frame.Marks.Num()<9)return false;
    }
    return !In.IsError() && In.Tell()==Bytes.Num();
}
bool FLeafEffects::Init(AActor* Scene) {
    auto* Base=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Leaf/M_LeafFX.M_LeafFX"));
    if(!Base||!Load())return false;
    const TCHAR* Pages[]={TEXT("FxEntry0"),TEXT("FxEntry1"),TEXT("FxEntry2"),TEXT("FxEntry3"),
        TEXT("FxExchange"),TEXT("FxSteam"),TEXT("FxCup"),TEXT("FxStoveB"),TEXT("FxPour"),TEXT("FxWater")};
    for(int32 I=0;I<11;++I){
        auto& Batch=Batches[I];
        auto* Surface=UMaterialInstanceDynamic::Create(Base,Scene);
        if(I<10){
            auto* Tex=LoadObject<UTexture2D>(nullptr,*FString::Printf(TEXT("/Game/Leaf/%s.%s"),Pages[I],Pages[I]));
            if(!Tex)return false;
            UE_LOG(LogTemp,Display,TEXT("Leaf sheet %s %dx%d source %s"),Pages[I],Tex->GetSizeX(),Tex->GetSizeY(),*Batch.Size.ToString());
            Surface->SetTextureParameterValue(TEXT("Sheet"),Tex);
        }
        auto* Mesh=NewObject<UProceduralMeshComponent>(Scene);
        Mesh->SetupAttachment(Scene->GetRootComponent());
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        Mesh->SetCastShadow(false);
        Mesh->SetMaterial(0,Surface);
        Mesh->RegisterComponent();
        // The cup's glow envelops the glass before it is removed.
        if(I==6)Mesh->SetTranslucentSortPriority(1);
        Batch.Mesh=Mesh;
    }
    Ready=true;
    return true;
}
void FLeafEffects::FDraw::Point(FVector Pos,FVector2D Coord,FColor Color){
    Points.Add(Pos);UV.Add(Coord);Colors.Add(Color);
}
void FLeafEffects::FDraw::Flush(){
    if(Points.IsEmpty()){if(Mesh->IsVisible())Mesh->SetVisibility(false);return;}
    Mesh->SetVisibility(true);
    auto* Section=Mesh->GetProcMeshSection(0);
    if(Section && Section->ProcVertexBuffer.Num()==Points.Num() &&
        Section->ProcIndexBuffer.Num()==Faces.Num() &&
        FMemory::Memcmp(Section->ProcIndexBuffer.GetData(),Faces.GetData(),Faces.Num()*sizeof(int32))==0)
        Mesh->UpdateMeshSection(0,Points,{},UV,Colors,{});
    else Mesh->CreateMeshSection(0,Points,Faces,{},UV,Colors,{},false);
    Points.Reset();UV.Reset();Faces.Reset();Colors.Reset();
}
void FLeafEffects::Quad(const FCell& C,FVector Origin,double Unit,double Alpha,double Rotation){
    if(Alpha<.001)return;
    auto& Batch=Batches[C.Page];
    const int32 N=Batch.Points.Num();
    for(int I=0;I<4;++I){
        const int X=(I==1||I==2),Y=I>=2;
        const double U=(C.X+.5+X*(C.W-1))/Batch.Size.X,V=(C.Y+.5+Y*(C.H-1))/Batch.Size.Y;
        const FVector2D P=FVector2D(C.L+X*C.Width,C.T+Y*C.Height).GetRotated(Rotation);
        Batch.Point(Origin+(Right*P.X-Up*P.Y)*Unit,{U,V},Tint(Alpha));
    }
    Batch.Faces.Append({N,N+1,N+2,N,N+2,N+3});
}
void FLeafEffects::Ledger(int Tick,int Facing,FVector Purse,FVector Grip){
    if(Tick<0||Tick>=482)return;
    // The sprite pivot is the foot of the register. Move the drawing plane
    // towards the viewer along the optical axis without shifting its projection.
    const FVector Origin=FVector(650,450,0)+Eye*(FVector::DotProduct(Eye,FVector(0,0,92))+31.);
    for(const auto& L:Entries[Facing][Tick/2]){
        const auto& C=L.Cell;
        if(L.Slot==7){Quad(C,Purse+Eye*10,UnitCm,1);continue;}
        if(L.Slot==2 && Tick>=176 && Tick<=420){
            const FVector Delta=Grip-Origin;
            const FVector2D Target(FVector::DotProduct(Delta,Right)/UnitCm,FVector::DotProduct(Delta,-Up)/UnitCm);
            const FVector2D Tip(C.TipX,C.TipY),Axis=FVector2D(C.CapX,C.CapY)-Tip;
            const FVector2D D=Target-Tip;
            const double W=leaf::smooth((Tick-175)/16.)*(1.-leaf::smooth((Tick-409)/12.));
            const double Rot=FMath::Atan2(Axis.X*D.Y-Axis.Y*D.X,FVector2D::DotProduct(Axis,D))*180./UE_DOUBLE_PI*W;
            const double Ratio=FMath::Lerp(1.,FMath::Clamp(D.Size()/FMath::Max(.1,Axis.Size()),.85,1.22),W);
            const auto Adjust=Tip-Tip.GetRotated(Rot)*Ratio+(D-Axis.GetRotated(Rot)*Ratio)*W;
            Quad(C,Origin+(Right*Adjust.X-Up*Adjust.Y)*UnitCm,UnitCm*Ratio,1,Rot);
        } else Quad(C,Origin,UnitCm,1);
    }
}
void FLeafEffects::Cook(const leaf::Service& Sim,int Facing){
    const double Age=Sim.age-leaf::Service::plated();
    if(Age>=0){
        if(Age>=.56)return;
        const double T=Age/.56;
        const double A=leaf::smooth((Age-.012)/.076)*(1.-leaf::smooth((T-.55)/.45));
        const int Frame=FMath::Min(5,int(T*6));
        const double Height=52.4+6*UnitCm/.8660254*(1-leaf::smooth((Age-.055)/.365));
        // The rear half is clipped by the actual cloche. Both halves follow its descent.
        for(int J=0;J<2;++J)for(int K=Frame;K<=Frame+1;++K)
            Quad(Rim[J][K],FVector(850,150,Height)+Eye*(J?45.:-12.),UnitCm,A*(1-FMath::Abs(T*6-K)));
        return;
    }
    const double T=Sim.age-leaf::Service::Prep;
    if(T<0)return;
    // asset_stove.gd uses the detail-bound ports, vent and terminal clips.
    // The last 24 frames replace both the steady flame and the regular vent.
    using S=leaf::Service;
    const FVector Burner(850,150,52.4);
    const double Left=S::Recipe-T;
    if(Left<=.4+.000001){
        const int Index=FMath::Clamp(24-FMath::CeilToInt(Left*60.-.000001),0,23);
        Quad(EndHeat[Facing][Index],Burner+Eye*8.,UnitCm,1.-leaf::smooth(-Left/.15));
        return;
    }
    const int Port=T<.24?FMath::Min(4,int(T*20.+.000001)):5+FMath::RoundToInt(std::fmod(T,2.6)*15.)%39;
    if(Port>0){
        // Tilt the port sheet in depth along the camera ray. Its projection
        // stays fixed, while the back jets lie behind the opaque pan bottom.
        const auto& C=Gas[Port-1];
        auto& B=Batches[C.Page];
        const int32 Start=B.Points.Num();
        Quad(C,Burner,UnitCm,1.);
        for(int32 K=0;K<4;++K){
            const double Height=C.T+(K>=2?C.Height:0);
            B.Points[Start+K]+=Eye*(3.+Height*3.4);
        }
    }
    const double Release=std::fmod(T,S::VentPeriod)-S::Vent;
    if(Release>=0. && Release<1.3)
        Quad(Vent[Facing][FMath::Min(25,int(Release*20.+.000001))],Burner+Eye*8.,UnitCm,1.);
}
// live_cast.gd draws two fine strokes for each of four glints.
void FLeafEffects::Glint(FVector At,double Phase,bool Recalling){
    if(Phase<=0. || Phase>=1.)return;
    auto& B=Batches[10];
    const double U=leaf::smooth(Phase);
    const double Width=UnitCm*(Recalling?.315:.29);
    for(int I=0;I<(Recalling?7:4);++I){
        const double A=Recalling?(2.*UE_DOUBLE_PI)*I/7.+U*.95:I*1.6;
        const double R=Recalling?11.*(1.-U):8.;
        const double X=std::cos(A)*R,Y=Recalling?-.55*std::sin(A)*R:6-6*std::sin(A)+Phase*3;
        const FVector Center=At+Eye*36.+UnitCm*(Right*X+Up*Y);
        const double Size=UnitCm*std::sin(UE_DOUBLE_PI*Phase)*(Recalling?.72+.44*(I%3):1.2+.35*(I%2));
        auto Line=[&](FVector D,FVector W){
            const int32 N=B.Points.Num();
            for(auto P:{Center-D-W,Center-D+W,Center+D+W,Center+D-W})
                B.Point(P,{.5,.5},Recalling?Tint(.96,1.f,.95f,.73f):Tint(.95,1.f,.97f,.77f));
            B.Faces.Append({N,N+1,N+2,N,N+2,N+3});
        };
        Line(Right*Size,Up*Width);
        Line(Up*(Size*(Recalling?1.45:1.55)),Right*Width);
    }
}
void FLeafEffects::Drink(const leaf::Service& Sim,FVector Cup,bool ShowCup,FVector Tray){
    using D=leaf::Service::Drink;
    const double T=Sim.drinkAge;
    // White Water HD was baked at a 30 degree elevation. Project each row
    // through the original cylindrical profile so the rim follows the camera
    // and the foot remains on the platform, tray or tabletop.
    auto Glass=[&](const FCell& C,bool filling,double rise){
        auto& B=Batches[C.Page];
        const FVector Front=FVector(Eye.X,Eye.Y,0.).GetSafeNormal();
        constexpr int Columns=32;
        constexpr double Cos30=.86602540378;
        const double Lip=.26+8.42*rise;
        const double Foot=.26;
        const double Left=C.L,Span=C.Width;
        for(int I=0;I<=Columns;++I){
            const double X=Left+Span*I/Columns;
            const double R=FMath::Sqrt(FMath::Max(0.,3.5*3.5-X*X));
            const double BaseR=FMath::Sqrt(FMath::Max(0.,2.9*2.9-X*X));
            const int First=B.Points.Num();
            double Last=-C.T;
            auto Slice=[&](double H,double D,double Z){
                H=FMath::Clamp(H,-C.T-C.Height,Last);
                Last=H;
                const double V=(-C.T-H)/C.Height;
                const FVector2D UV((C.X+.5+I*(C.W-1.)/Columns)/B.Size.X,(C.Y+.5+V*(C.H-1.))/B.Size.Y);
                const FVector P=Cup+Eye*.28+Right*(X*UnitCm)+Front*(D*UnitCm)+FVector(0.,0.,Z);
                B.Point(P,UV,Tint(1.,.64f,.81f,.87f));
            };
            // Pin the head of the original two-second water jet to the outlet.
            const double Jet=61.3-Cup.Z+.22;
            Slice(-C.T,0.,filling?Jet+(Jet-10.95*UnitCm/Cos30)*1.6/1.45:-C.T*UnitCm/Cos30);
            Slice(filling?12.4:11.9,0.,filling?Jet:11.9*UnitCm/Cos30);
            Slice(10.95,0.,10.95*UnitCm/Cos30);
            const double LipZ=Lip*UnitCm/Cos30;
            Slice(Lip+.5*R,-R,LipZ);
            Slice(Lip-.5*R,R,LipZ);
            const double Bottom=Foot-.5*BaseR;
            Slice(Bottom,BaseR,(Last<Bottom?Last+.5*BaseR:Foot)*UnitCm/Cos30);
            Slice(-C.T-C.Height,0.,(-C.T-C.Height)*UnitCm/Cos30);
            const int Rows=B.Points.Num()-First;
            if(I)for(int J=0;J<Rows-1;++J){
                const int U=First+J-Rows;
                B.Faces.Append({U,U+Rows,U+Rows+1,U,U+Rows+1,U+1});
            }
        }
    };
    if(ShowCup && (Sim.drink!=D::Make || T>=3.6))Glass(Glasses[17],false,1.);
    if(Sim.drink==D::Make){
        // Godot _button_light. Keep the ring in the plane of the button.
        const double Power=leaf::pulse(T,.40,.49,3.30,3.60)*(1-.20*leaf::ramp(T,.75,1.45));
        if(Power>0){
            auto& B=Batches[10];
            const FVector Center(950,191.8-.6*leaf::pulse(T,.24,.40,.48,.75),70.1);
            const int N=B.Points.Num();
            constexpr int Steps=40;
            for(int I=0;I<Steps;++I){
                const double A=I*(2.*UE_DOUBLE_PI/Steps);
                const FVector Dir(FMath::Cos(A),0.,FMath::Sin(A));
                B.Point(Center+Dir*3.2,{.5,.5},Tint(0.));
                B.Point(Center+Dir*4.3,{.5,.5},Tint(.68*Power,.08f,.95f,.81f));
                B.Point(Center+Dir*5.1,{.5,.5},Tint(.93*Power,.32f,1.f,.92f));
                B.Point(Center+Dir*8.1,{.5,.5},Tint(0.));
                for(int J=0;J<3;++J){
                    const int U=N+4*I+J,V=N+4*((I+1)%Steps)+J;
                    B.Faces.Append({U,V,V+1,U,V+1,U+1});
                }
            }
        }
        if(T<.75)return;
        if(T<1.45){
            const int I=FMath::RoundToInt(15*leaf::smooth((T-.75)/.7));
            Glass(Glasses[I],false,(I+1.)/17.);
        }else if(T<3.6){
            const int Phase=FMath::RoundToInt(FMath::Clamp((T-1.6)/2.,0.,1.)*120.);
            if(Phase>0 && Phase<120){
                const int I=Phase-1;
                Glass(FCell{8,float(I%17*160),float(I/17*320),160,320,-4,-14,8,16,0,0,0,0},true,1.);
            }else Glass(Glasses[Phase==0?16:17],false,1.);
        }
        Glint(FVector(950,189.9,37.6),((T-3.6)/.7-.48)/.36);
    }else if(Sim.drink==D::Place){
        if(T<1.1)Glint(Tray,(T-.85)/.34);
        Glint(Tray,(T-1.85)/.40,true);
        Glint(Cup,(T-1.10)/.36);
    }
}
void FLeafEffects::Clean(double Seconds,FVector Plate,FVector Sponge){
    if(Seconds<0||Seconds>=20)return;
    auto& B=Batches[10];
    const auto& F=Wash[int(Seconds*60)];
    const FVector Tap(1050,154.8,71.0145);
    const double Lift=FMath::Min((Seconds-.26)/.54,(20.-Seconds)/.65);
    const double Slope=FMath::Tan(FMath::DegreesToRadians(12.*leaf::smooth(2*Lift-1)));
    const FVector End(Tap.X,Tap.Y,Plate.Z+3.9+Slope*(Tap.Y-Plate.Y));
    auto Water=[&](float X,float Y){
        const double Phase=(Y-F.Y)/FMath::Max(.01f,F.EndY-F.Y);
        return FMath::Lerp(Tap,End,Phase)+Right*((X-F.X-Phase*(F.EndX-F.X))*UnitCm)+Eye*2.;
    };
    for(int32 J=0;J<F.Marks.Num();++J){
        const auto& M=F.Marks[J];
        const auto Color=Tint(M.Alpha,M.R,M.G,M.B);
        const int32 N=B.Points.Num();
        if(M.W>0){
            const auto P=Water(M.X,M.Y),Q=Water(M.U,M.V);
            const auto Offset=FVector::CrossProduct(Eye,Q-P).GetSafeNormal()*(M.W*UnitCm*.5);
            for(auto V:{P-Offset,P+Offset,Q+Offset,Q-Offset})B.Point(V,{.5,.5},Color);
            B.Faces.Append({N,N+1,N+2,N,N+2,N+3});
        }else{
            const FVector Center=J<9?End+Eye*3.+(Right*(M.X-F.EndX)-Up*(M.Y-F.EndY))*UnitCm:
                Sponge+Eye*3.+(Right*(M.X-F.SX)-Up*(M.Y-F.SY))*UnitCm;
            B.Point(Center,{.5,.5},Color);
            for(int I=0;I<12;++I){
                const double A=I*UE_DOUBLE_PI/6;
                B.Point(Center+UnitCm*(Right*(M.U*FMath::Cos(A))+Up*(M.V*FMath::Sin(A))),{.5,.5},Color);
                B.Faces.Append({N,N+1+I,N+1+(I+1)%12});
            }
        }
    }
}
// staff_ground_ring.gd: rotate in the floor plane before isometric projection.
// Ground decals are below legs and furniture. This shares the untextured FX batch.
void FLeafEffects::StaffRing(FVector Feet,double Seconds){
    if(!Ready)return;
    auto& Batch=Batches[10];
    const double Phase=FMath::Fmod(Seconds,12.)*(UE_DOUBLE_PI/6.);
    Feet.Z=1.82; // clear the 1.7 cm chef tile motif
    for(int32 Q=0;Q<4;++Q){
        for(int32 I=0;I<=16;++I){
            const double Angle=Phase+FMath::DegreesToRadians(Q*90.+12.+66.*I/16.);
            const FVector Ray(FMath::Cos(Angle),FMath::Sin(Angle),0.);
            const int32 N=Batch.Points.Num();
            Batch.Point(Feet+Ray*50.,{.5,.5},Tint(.82));
            Batch.Point(Feet+Ray*41.,{.5,.5},Tint(.82));
            if(I)Batch.Faces.Append({N-2,N-1,N,N,N-1,N+1});
        }
    }
}
void FLeafEffects::Update(const leaf::Service& Sim,ACameraActor* View,double Angle,FVector Purse,FVector Grip,FVector Plate,FVector Sponge,FVector Cup,bool ShowCup,FVector Tray){
    if(!Ready)return;
    Right=View->GetActorRightVector();Up=View->GetActorUpVector();Eye=-View->GetActorForwardVector();
    const int Facing=(5-FMath::FloorToInt(FRotator::ClampAxis(Angle)/90.))%4;
    // _guest_bubble_symbol only permits the middle 90% of taking_order.
    if(Sim.stage==leaf::Stage::Order && Sim.settled>.15 && Sim.settled<2.85){
        auto& B=Batches[10];
        const FVector Origin=FVector(350,425,147)+Right*60.+Up*23.+Eye*80.;
        const auto Cream=FColor(255,235,177);
        const auto Ink=FColor(57,73,41);
        auto Point=[&](double X,double Y,FColor Col){
            B.Point(Origin+UnitCm*(Right*X-Up*Y),{.5,.5},Col);
        };
        auto Disc=[&](double X,double RX,double RY,FColor Col){
            const int32 N=B.Points.Num();
            Point(X,0.,Col);
            for(int32 I=0;I<32;++I){
                const double T=I*UE_DOUBLE_PI/16.;
                Point(X+RX*FMath::Cos(T),RY*FMath::Sin(T),Col);
                B.Faces.Append({N,N+1+I,N+1+(I+1)%32});
            }
        };
        Disc(0.,13.,10.,Cream);
        const int32 N=B.Points.Num();
        Point(-11.,4.,Cream);Point(-7.,8.,Cream);Point(-16.,12.,Cream);
        B.Faces.Append({N,N+1,N+2});
        for(double X:{-3.5,0.,3.5})Disc(X,.85,.85,Ink);
    }
    Ledger(FMath::FloorToInt(Sim.ledger*60.-40.+.00001),Facing,Purse,Grip);
    if(Sim.stage==leaf::Stage::Clear){
        const int Frame=FMath::RoundToInt(Sim.recallKey());
        if(Frame>0 && Frame<47){
            const FCell C{6,float(Frame%8*256),float(Frame/8*320),256,320,-12.8f,-24,25.6f,32,0,0,0,0};
            constexpr auto BaseCup=leaf::Service::CupAt;
            Quad(C,FVector(BaseCup.x*100,BaseCup.y*100,leaf::Service::TableZ*100)+Eye*22.,UnitCm,1);
        }
    }
    if(Sim.stage==leaf::Stage::Cook)Cook(Sim,(5-Facing)%4);
    if(Sim.stage==leaf::Stage::ServeMeal)Glint(Plate,leaf::smooth((Sim.age*1.55/leaf::Service::ServeTime-.94)/.49));
    Drink(Sim,Cup,ShowCup,Tray);
    if(Sim.stage==leaf::Stage::Rinse)Clean(Sim.washAge,Plate,Sponge);
    for(auto& Batch:Batches)Batch.Flush();
}
