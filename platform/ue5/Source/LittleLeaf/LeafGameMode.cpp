#include "LeafGameMode.h"
#include "Pose.h"
#include "ProceduralMeshComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "InputCoreTypes.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Modules/ModuleManager.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/MemoryReader.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, LittleLeaf, "LittleLeaf");

ALeafGameMode::ALeafGameMode()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.bStartWithTickEnabled=true;
    DefaultPawnClass=nullptr;
    HUDClass=ALeafHUD::StaticClass();
}

bool ALeafGameMode::LoadExpressions()
{
    TArray<uint8> Raw;
    if(!FFileHelper::LoadFileToArray(Raw,*(FPaths::ProjectContentDir()/TEXT("Leaf/Expressions.bin"))))return false;
    FMemoryReader In(Raw);
    int32 Magic=0,Count=0;
    In<<Magic<<Count;
    if(Magic!=0x31524f4d || Count!=6)return false;
    for(int32 I=0;I<Count;++I){
        ANSICHAR Tag[25]={};
        int32 N=0,K=0;
        In.Serialize(Tag,24);In<<N<<K;
        auto* Found=Parts.Find(FName(ANSI_TO_TCHAR(Tag)));
        if(In.IsError()||!Found||N<=0||N>50000||(K!=3&&K!=21))return false;
        auto* Section=(*Found)->GetProcMeshSection(0);
        if(!Section||Section->ProcVertexBuffer.Num()!=N)return false;
        auto& D=Deformations.Add(FName(ANSI_TO_TCHAR(Tag)));
        D.Targets=K;
        D.Deltas.SetNumUninitialized(K*N);
        static_assert(sizeof(FDeform::FDelta)==24);
        In.Serialize(D.Deltas.GetData(),24LL*K*N);
        for(const auto& V:Section->ProcVertexBuffer){
            D.Rest.Add(V.Position);D.Normals.Add(V.Normal);
        }
    }
    return !In.IsError()&&In.Tell()==Raw.Num()&&Deformations.Num()==Count;
}
void ALeafGameMode::FDeform::Apply(UProceduralMeshComponent* Mesh,const std::array<float,21>& Shape)
{
    if(Last==Shape)return;
    Last=Shape;
    Points=Rest;Directions=Normals;
    const int32 N=Rest.Num();
    for(int32 K=0;K<Targets;++K){
        if(FMath::Abs(Shape[K])<.00001f)continue;
        const FDelta* Delta=Deltas.GetData()+K*N;
        for(int32 I=0;I<N;++I){
            Points[I]+=FVector(Delta[I].Position)*Shape[K];
            if(Targets==21)Directions[I]+=FVector(Delta[I].Normal)*Shape[K];
        }
    }
    if(Targets==21)for(auto& Dir:Directions)Dir.Normalize();
    Mesh->UpdateMeshSection(0,Points,Directions,{},{},{});
}
void ALeafGameMode::LoadGeometry()
{
    auto* Material=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Leaf/M_Cafe.M_Cafe"));
    auto* Daybook=LoadObject<UMaterialInterface>(nullptr,TEXT("/Game/Leaf/M_Daybook.M_Daybook"));
    if (!Daybook || !Material)
    {
        UE_LOG(LogTemp, Error, TEXT("Missing palette. Run Tools/Launch.ps1 to generate it."));
        return;
    }
    DaybookSurface=UMaterialInstanceDynamic::Create(Daybook,this);
    TArray<uint8> Bytes;
    const FString File=FPaths::ProjectContentDir()/TEXT("Leaf/Cafe.llm");
    if (!FFileHelper::LoadFileToArray(Bytes,*File)||Bytes.Num()<8)
    {
        UE_LOG(LogTemp, Error, TEXT("Missing cafe geometry %s"),*File);
        return;
    }
    FMemoryReader Reader(Bytes);
    uint32 Magic,Count;
    Reader << Magic << Count;
    if(Magic!=0x314d4c4c || Count!=116) {UE_LOG(LogTemp,Error,TEXT("Invalid cafe header"));return;}
    AActor* Scene=GetWorld()->SpawnActor<AActor>();
    // GameMode itself is hidden. Keep the visible scene on a separate actor.
    auto* Root=NewObject<USceneComponent>(Scene);
    Scene->SetRootComponent(Root);
    Root->RegisterComponent();
    for (uint32 Part=0;Part<Count;++Part)
    {
        ANSICHAR Tag[25]={};
        uint32 N=0,M=0;
        Reader.Serialize(Tag,24);
        Reader << N << M;
        if(Reader.IsError()||!N||!M||M%3||N>500000||M>2000000||Reader.Tell()+27LL*N+4LL*M>Bytes.Num())
        {
            UE_LOG(LogTemp,Error,TEXT("Invalid geometry section %u"),Part);
            return;
        }
        TArray<FVector> Verts,Normals;
        TArray<FColor> Colors;
        TArray<int32> Indices;
        Verts.Reserve(N);Normals.Reserve(N);Colors.Reserve(N);
        for(uint32 I=0;I<N;++I)
        {
            float X,Y,Z,A,B,C;
            uint8 R,G,Blue;
            Reader << X << Y << Z << A << B << C << R << G << Blue;
            Verts.Emplace(X,Y,Z);
            Normals.Emplace(A,B,C);
            Colors.Add(FLinearColor::FromSRGBColor(FColor(R,G,Blue,255)).ToFColor(false));
        }
        Indices.SetNumUninitialized(M);
        Reader.Serialize(Indices.GetData(),4LL*M);
        for(int32 I:Indices) if(!Verts.IsValidIndex(I)){UE_LOG(LogTemp,Error,TEXT("Invalid triangle index"));return;}
        // The Blender review mesh still carries pose markers. Never instantiate
        // the old placeholder art in the game, including during an asset reload.
        const FString PartName(ANSI_TO_TCHAR(Tag));
        if(PartName.StartsWith(TEXT("vapor")) || PartName.StartsWith(TEXT("glint")) ||
           PartName.StartsWith(TEXT("ink")) || PartName.StartsWith(TEXT("foam")) ||
           PartName==TEXT("flames") || PartName==TEXT("stream") || PartName==TEXT("recall") ||
           PartName==TEXT("ledgerPen") || PartName==TEXT("cup"))continue;
        if(PartName==TEXT("fixtures") &&
            !FParse::Param(FCommandLine::Get(),TEXT("LeafService")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("LeafDetails")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("LeafCast")) && !FParse::Param(FCommandLine::Get(),TEXT("LeafKitchen")) &&
            !FParse::Param(FCommandLine::Get(),TEXT("LeafProof")))continue;
        const FName Key(ANSI_TO_TCHAR(Tag));
        auto* Mesh=NewObject<UProceduralMeshComponent>(Scene,Key);
        Mesh->SetupAttachment(Root);
        Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Mesh->SetCanEverAffectNavigation(false);
        const bool IsLedger=PartName==TEXT("book") || PartName==TEXT("page") || PartName==TEXT("bell");
        Mesh->SetMaterial(0,IsLedger?DaybookSurface.Get():Material);
        Mesh->CreateMeshSection(0,Verts,Indices,Normals,TArray<FVector2D>(),Colors,TArray<FProcMeshTangent>(),false);
        Mesh->RegisterComponent();
        Parts.Add(Key,Mesh);
    }
    if(!LoadExpressions()){
        Deformations.Reset();
        UE_LOG(LogTemp,Error,TEXT("Expression data missing or out of sync with Cafe.llm"));
    }
    UE_LOG(LogTemp,Display,TEXT("Loaded %d original expression sets"),Deformations.Num());
    if(!Effects.Init(Scene))UE_LOG(LogTemp,Error,TEXT("Leaf effect data missing or invalid"));
    UE_LOG(LogTemp,Display,TEXT("Little Leaf loaded %d mesh groups"),Parts.Num());
}

void ALeafGameMode::BeginPlay()
{
    Super::BeginPlay();
    LoadGeometry();
    auto* Sun=GetWorld()->SpawnActor<ADirectionalLight>();
    auto* Light=CastChecked<UDirectionalLightComponent>(Sun->GetLightComponent());
    Light->SetMobility(EComponentMobility::Movable);
    Sun->SetActorRotation(FRotator(-70,153,0));
    Light->SetIntensity(1.25f);
    Light->SetDynamicShadowDistanceMovableLight(4400.f);
    Light->SetDynamicShadowCascades(4);
    Light->SetShadowBias(.19f);
    Light->SetShadowSlopeBias(.28f);
    Light->SetLightColor(FLinearColor(1.f,.965f,.91f));
    View=GetWorld()->SpawnActor<ACameraActor>();
    auto* Lens=View->GetCameraComponent();
    Lens->SetProjectionMode(ECameraProjectionMode::Orthographic);
    Lens->bConstrainAspectRatio=false;
    Lens->PostProcessSettings.bOverride_VignetteIntensity=true;
    Lens->PostProcessSettings.VignetteIntensity=0;
    Lens->PostProcessSettings.bOverride_ColorSaturation=true;
    Lens->PostProcessSettings.ColorSaturation=FVector4(1.,1.,1.,1.035);
    if(auto* PC=GetWorld()->GetFirstPlayerController())
    {
        PC->bAutoManageActiveCameraTarget=false;
        PC->SetViewTarget(View);
    }
    CaptureMode=FParse::Param(FCommandLine::Get(),TEXT("LeafCapture"));
    Simulation.open=CaptureMode;
    // Review uses the normal service loop, fixed simulation steps, and an in-engine camera.
    ProofReview=FParse::Param(FCommandLine::Get(),TEXT("LeafProof"));
    DetailReview=ProofReview||FParse::Param(FCommandLine::Get(),TEXT("LeafDetails"));
    CastReview=FParse::Param(FCommandLine::Get(),TEXT("LeafCast"));
    KitchenReview=FParse::Param(FCommandLine::Get(),TEXT("LeafKitchen"));
    KitchenTest=KitchenReview&&FParse::Param(FCommandLine::Get(),TEXT("LeafSample"));
    ServiceReview=KitchenReview||CastReview||DetailReview||FParse::Param(FCommandLine::Get(),TEXT("LeafService"));
    if(ServiceReview||FParse::Param(FCommandLine::Get(),TEXT("LeafCheckout")))
    {
        CheckoutFrame=0;
        if(!ProofReview&&ServiceReview){
            FParse::Value(FCommandLine::Get(),TEXT("LeafFirst="),FirstFrame);
            FParse::Value(FCommandLine::Get(),TEXT("LeafLast="),LastFrame);
            CheckoutFrame=FMath::Clamp(FirstFrame,0,4116);
        }
        Simulation.open=true;
        Focus=FVector(650,450,87);
        Width=GoalWidth=425.;
        FParse::Value(FCommandLine::Get(),TEXT("LeafAngle="),CheckoutAngle);
        Orbit=GoalOrbit=CheckoutAngle;
        if(!ServiceReview) {
            for(int32 Step=0;Step<6440;++Step) Simulation.step(1./60.);
            ClockSeconds=6440./60.;
        }
    }
    CameraStep(0);
    Refresh();
}

void ALeafGameMode::CameraStep(float Dt)
{
    auto* PC=GetWorld()->GetFirstPlayerController();
    if(!PC || !View) return;
    if(PC->WasInputKeyJustPressed(EKeys::Q)) GoalOrbit-=45.;
    if(PC->WasInputKeyJustPressed(EKeys::E)) GoalOrbit+=45.;
    if(PC->WasInputKeyJustPressed(EKeys::MouseScrollUp)) GoalWidth*=.86;
    if(PC->WasInputKeyJustPressed(EKeys::MouseScrollDown)) GoalWidth/=.86;
    if(PC->WasInputKeyJustPressed(EKeys::Home))
    {
        GoalWidth=1810;GoalOrbit=45;Focus=FVector(580,445,68);
    }
    GoalWidth=FMath::Clamp(GoalWidth,CheckoutFrame>=0?340.:390.,2300.);
    const double Blend=1.-FMath::Exp(-9.*Dt);
    Width+=(GoalWidth-Width)*Blend;
    Orbit+=(GoalOrbit-Orbit)*Blend;
    const FVector Dir=FRotator(0,Orbit,0).Vector();
    const FVector Side(Dir.Y,-Dir.X,0);
    Focus+=Dt*Width*.55*(Side*(int(PC->IsInputKeyDown(EKeys::D))-int(PC->IsInputKeyDown(EKeys::A)))+
        Dir*(int(PC->IsInputKeyDown(EKeys::S))-int(PC->IsInputKeyDown(EKeys::W))));
    Focus.X=FMath::Clamp(Focus.X,-150.,1250.);
    Focus.Y=FMath::Clamp(Focus.Y,-60.,950.);
    const double ViewLift=KitchenReview&&Width==234.?2260.:KitchenReview&&Width==262.?530.:CheckoutFrame>=0 && !ServiceReview ? 1480.+390.*leaf::smooth((CheckoutFrame-111.)/73.) : ServiceReview?1385.64:1480.;
    const FVector Eye=Focus+Dir*2400+FVector(0,0,ViewLift);
    View->SetActorLocationAndRotation(Eye,(Focus-Eye).Rotation());
    View->GetCameraComponent()->SetOrthoWidth(float(Width));
    if (DaybookSurface && (Dt==0 || FMath::Abs(GoalOrbit-Orbit)>.0001))
    {
        const auto Axis=[](FVector V){return FLinearColor(float(V.X),float(V.Y),float(V.Z),0.f);};
        DaybookSurface->SetVectorParameterValue(TEXT("LeafRight"),Axis(View->GetActorRightVector()));
        DaybookSurface->SetVectorParameterValue(TEXT("LeafUp"),Axis(View->GetActorUpVector()));
        DaybookSurface->SetVectorParameterValue(TEXT("LeafForward"),Axis(View->GetActorForwardVector()));
    }
    if(auto* Mesh=Parts.Find(TEXT("west"))) (*Mesh)->SetVisibility(Dir.X>=-.03);
    if(auto* Mesh=Parts.Find(TEXT("rear"))) (*Mesh)->SetVisibility(Dir.Y>=-.03);
}

void ALeafGameMode::Refresh()
{
    bool ShowCup=false;
    FVector Purse(0),Grip(0),Plate(0),Sponge(0),Cup(0),Tray(0);
    leaf::present(Simulation,ClockSeconds,[&](const std::string& Name,leaf::Pose P,bool Visible){
        // Retain the pose markers for rig tests. Render original effects in their place.
        const FVector At(P.pos.x*100,P.pos.y*100,P.z*100);
        if(Visible&&(Name=="waiterBody"||Name=="washBody"||Name=="cookBody"||Name=="cashierBody"))
            Effects.StaffRing(At,ClockSeconds);
        if(Name=="drinkTray")Tray=At;
        if(Name=="cup"){Cup=At;ShowCup=Visible;}
        if(Name=="pouch")Purse=At;
        if(Name=="ledgerPen")Grip=At;
        if(Name=="plate")Plate=At;
        if(Name=="sponge")Sponge=At;
        auto* Found=Parts.Find(FName(UTF8_TO_TCHAR(Name.c_str())));
        if(!Found) return;
        auto* Mesh=Found->Get();
        if(!Deformations.IsEmpty()){
            if(Name.ends_with("Blink"))Visible=false;
            if(auto* D=Deformations.Find(FName(UTF8_TO_TCHAR(Name.c_str())))){
                if(Name.ends_with("Face"))Visible=P.actorVisible;
                if(Visible)D->Apply(Mesh,P.shapes);
            }
        }
        Mesh->SetVisibility(Visible);
        if(Visible)
        {
            FQuat Rotation=FRotator(P.pitch,P.yaw,P.roll).Quaternion();
            // The moving sheet hinges on the sloping desk, 10.76 degrees down towards the till.
            if(Name=="page") Rotation=FRotator(-10.758,0,0).Quaternion()*Rotation;
            Mesh->SetRelativeTransform(FTransform(Rotation,
                FVector(P.pos.x*100,P.pos.y*100,P.z*100),FVector(1.,1.,P.length)*FMath::Max(.0001,P.scale)));
        }
    });
    Effects.Update(Simulation,View,Orbit,Purse,Grip,Plate,Sponge,Cup,ShowCup,Tray);
}

void ALeafGameMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    if(!View)return;
    CameraStep(DeltaSeconds);
    if(auto* PC=GetWorld()->GetFirstPlayerController())
    {
        if(PC->WasInputKeyJustPressed(EKeys::SpaceBar))Simulation.open=!Simulation.open;
        if(PC->WasInputKeyJustPressed(EKeys::P))Paused=!Paused;
    }
    if(Paused)return;
    constexpr double Dt=1./60.;
    if(CheckoutFrame>=0)
    {
        if(FScreenshotRequest::IsScreenshotRequested())return;
        #if WITH_EDITOR
        if(GShaderCompilingManager && GShaderCompilingManager->IsCompiling())return;
        #endif
        if(CheckoutWarmup++<60)return;
        static constexpr int32 Samples[]={0,60,164,223,238,251,315,413,592,614,643,1559,1775,1779,1784,1791,1823,1833,1844,1851,1890,1909,1915,1924,1930,2014,2120,2164,2210,2268,2310,2400,2471,3012,3178,3209,3230,3250,3255,3260,3273,3286,3291,3301,3335,3358,3441,3475,3530,3621,3780,4050,4116};
        static constexpr int32 Checks[]={1822,1828,1831,1836,1843,1848,1907,1915,1926,2014,2037,2043,2054,2061,2067,2090,2112,2130,2138,2146,2150,2153,2156,2160,2166,2174,2195,2259,2278,2286,2289,2292,2301,2316,2322,2331,3245,3258,3262,3266,3269,3274,3283,3287,3429,3435,3440,3444,3450,3455,3460,3465,3470,3475,3480,3517,3580,3844,4008,4061,4067,4073};
        // Service-frame intervals [1808,1940), [2012,2350), [3235,4085).
        const bool Study=KitchenTest&&FParse::Param(FCommandLine::Get(),TEXT("LeafStudy"));
        const int32 Total=Study?60:KitchenTest?int32(UE_ARRAY_COUNT(Checks)):KitchenReview?1320:ProofReview?int32(UE_ARRAY_COUNT(Samples)):CastReview?840:DetailReview?1250:ServiceReview?4117:312;
        if(CheckoutFrame>=Total || (LastFrame>0&&CheckoutFrame>LastFrame)){FPlatformMisc::RequestExit(false);return;}
        int32 Frame=CheckoutFrame;
        if(Study){
            static constexpr int32 Events[]={1836,2043,2115,2154,3580};
            Frame=Events[CheckoutFrame/12];
        }
        else if(KitchenReview)Frame=KitchenTest?Checks[CheckoutFrame]:CheckoutFrame+(CheckoutFrame<132?1808:CheckoutFrame<470?1880:2765);
        else if(CastReview){
            if(CheckoutFrame<160)Frame=CheckoutFrame;
            else if(CheckoutFrame<320)Frame=234+CheckoutFrame-160;
            else if(CheckoutFrame<540)Frame=481+CheckoutFrame-320;
            else if(CheckoutFrame<720)Frame=2410+CheckoutFrame-540;
            else Frame=3240+CheckoutFrame-720;
        }
        else if(ProofReview)Frame=Samples[CheckoutFrame];
        else if(DetailReview){
            // Continuous cuts taken from one service, with no change to the game clock.
            if(CheckoutFrame<90)Frame=548+CheckoutFrame;
            else if(CheckoutFrame<230)Frame=1698+CheckoutFrame-90;
            else if(CheckoutFrame<300)Frame=1873+CheckoutFrame-230;
            else if(CheckoutFrame<460)Frame=2013+CheckoutFrame-300;
            else if(CheckoutFrame<530)Frame=2259+CheckoutFrame-460;
            else if(CheckoutFrame<950)Frame=3200+CheckoutFrame-530;
            else Frame=3620+CheckoutFrame-950;
        }
        const int32 Target=(ServiceReview?2:6440)+Frame*2;
        for(int32 Step=FMath::RoundToInt(ClockSeconds*60.);Step<Target;++Step) Simulation.step(Dt);
        ClockSeconds=Target*Dt;
        if(ServiceReview) {
            GoalOrbit=Orbit=45;
            Focus=FVector(580,445,106);
            GoalWidth=Width=1090;
            if(KitchenReview){
                auto Shot=[&](double X,double Y,double Z,double Span,double Heading){
                    Focus=FVector(X,Y,Z);GoalWidth=Width=Span;Orbit=GoalOrbit=Heading;};
                const auto Follow=[&](double Span,double Heading){
                    const auto P=Simulation.waiter.pos;
                    Shot(P.x*100,P.y*100,80,Span,Heading);};
                if(Frame<1855)Shot(805,149,81,314,303);
                else if(Frame<1900)Follow(430,97);
                else if(Frame<2000)Shot(391,353,73,318,229);
                else if(Frame<2172)Shot(950,200,72,262,60.-9.*leaf::smooth((Frame-2046.)/26.));
                else if(Frame<2254)Follow(415,112);
                else if(Frame<2350)Shot(391,350,74,317,231);
                else if(Frame<3295)Shot(396,347,74,309,227);
                else if(Frame<3425)Follow(505,38);
                else if(Frame<3515)Shot(1055,158,56,234,293);
                else if(Frame<3700)Shot(1052,192,83,292,340);
                else if(Frame<3950)Shot(1052,189,85,311,301);
                else if(Frame<4035)Shot(1052,192,83,292,340);
                else Shot(1055,158,56,234,293);
                if(FParse::Param(FCommandLine::Get(),TEXT("LeafWaterMatch")) && Frame>=2012 && Frame<2172)
                    Shot(950,187,120,330,45);
                if(Study)Orbit=GoalOrbit=CheckoutFrame<12?CheckoutFrame*30.:CheckoutFrame<48?38.+2*(CheckoutFrame%12):280.+9*(CheckoutFrame%12);
            }
            else if(CastReview){
                if(CheckoutFrame<160){Focus=FVector(624,194,85);GoalWidth=Width=813;Orbit=GoalOrbit=79;}
                else if(CheckoutFrame<320){Focus=FVector(407,384,105);GoalWidth=Width=483;Orbit=GoalOrbit=250;}
                else if(CheckoutFrame<540){Focus=FVector(541,355,87);GoalWidth=Width=416;Orbit=GoalOrbit=115;}
                else if(CheckoutFrame<720){Focus=FVector(350,394,95);GoalWidth=Width=406;Orbit=GoalOrbit=234;}
                else {Focus=FVector(504,396,90);GoalWidth=Width=607;Orbit=GoalOrbit=62;}
            }
            else if(DetailReview){
                if(Frame>=500&&Frame<1870){Focus=FVector(850,166,85);GoalWidth=Width=412;Orbit=GoalOrbit=238;}
                else if(Frame>=2013&&Frame<2173){Focus=FVector(950,186,75);GoalWidth=Width=330;Orbit=GoalOrbit=131;}
                else if(Frame>=1870&&Frame<2550){Focus=FVector(350,360,72);GoalWidth=Width=354;Orbit=GoalOrbit=232;}
                else if(Frame>=3200&&Frame<3242){Focus=FVector(645,450,88);GoalWidth=Width=432;Orbit=GoalOrbit=102;}
                else if(Frame>=3242&&Frame<3286){Focus=FVector(361,350,78);GoalWidth=Width=391;Orbit=GoalOrbit=232;}
                else if(Frame>=3286&&Frame<3460){Focus=FVector(660,450,85);GoalWidth=Width=410;Orbit=GoalOrbit=145;}
                else if(Frame>=3460&&Frame<4117){Focus=FVector(1050,168,79);GoalWidth=Width=355;Orbit=GoalOrbit=320;}
            }
        } else {
            // See the left hand receive, then the right hand write after the guest clears the desk.
            const double Arc=leaf::smooth((CheckoutFrame-111.)/73.);
            GoalOrbit=Orbit=FMath::Lerp(CheckoutAngle,151.,Arc);
            Focus=FVector(650.+36.*Arc,450.,87.+9.*Arc);
            Width=GoalWidth=425.-83.*Arc;
        }
        CameraStep(0);
        Refresh();
        FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s-%04d.png"),Study?TEXT("Study"):KitchenTest?TEXT("Sample"):KitchenReview?(FParse::Param(FCommandLine::Get(),TEXT("LeafWaterMatch"))?TEXT("WaterMatch"):TEXT("Kitchen")):CastReview?TEXT("Cast"):ProofReview?TEXT("Proof"):DetailReview?(FirstFrame>0?TEXT("DetailRetake"):TEXT("Details")):ServiceReview?TEXT("Service"):TEXT("Checkout"),CheckoutFrame),false,false);
        ++CheckoutFrame;
        return;
    }
    Remainder+=FMath::Min(.25,double(DeltaSeconds));
    while(Remainder>=Dt)
    {
        Simulation.step(Dt);
        ClockSeconds+=Dt;
        Remainder-=Dt;
    }
    Refresh();
    if(CaptureMode)
    {
        if(ClockSeconds>=8 && !CaptureSent && !FScreenshotRequest::IsScreenshotRequested())
        {
            CaptureSent=true;
            FScreenshotRequest::RequestScreenshot(TEXT("LeafCafe.png"),false,false);
        }
        if(ClockSeconds>12 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
    }
}

void ALeafHUD::BeginPlay()
{
    Super::BeginPlay();
    Rail=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Leaf/rail.rail"));
    Wallet=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Leaf/wallet.wallet"));
    Sign=LoadObject<UTexture2D>(nullptr,TEXT("/Game/Leaf/sign.sign"));
}

void ALeafHUD::DrawHUD()
{
    Super::DrawHUD();
    auto* Game=GetWorld()->GetAuthGameMode<ALeafGameMode>();
    if(!Canvas||!Game||FParse::Param(FCommandLine::Get(),TEXT("LeafKitchen"))||FParse::Param(FCommandLine::Get(),TEXT("LeafCast")))return;
    const auto& State=Game->Cafe();
    const FString Status=Game->IsPausedForReview()?TEXT("PAUSED"):State.open?TEXT("OPEN"):
        State.stage==leaf::Stage::Closed?TEXT("CLOSED"):TEXT("CLOSING");
    const FLinearColor Ink(.102f,.069f,.039f), Paper(1,.97f,.84f);
    const float S=FMath::Min(Canvas->SizeX/1000.f,Canvas->SizeY/640.f);
    const float X=Canvas->SizeX*.5f-159*S;
    auto Art=[&](UTexture2D* Tex,float L,float T,float W,float H,float U,float Span){
        if(Tex)DrawTexture(Tex,X+L*S,T*S,W*S,H*S,U,0,Span,1);
    };
    // Keep both leafy end caps at their authored aspect ratio.
    Art(Rail,0,11,58,55,0,.11f);
    Art(Rail,58,11,202,55,.11f,.78f);
    Art(Rail,260,11,58,55,.89f,.11f);
    Art(Wallet,15,8,175,65,0,1);
    Art(Sign,199,0,98,67,0,1);
    auto Label=[&](const FString& Text,float CX,float CY,float MaxW,float Size,FLinearColor Color){
        UFont* Font=GEngine->GetMediumFont();
        float W=0,H=0;
        GetTextSize(Text,W,H,Font,1.f);
        const float Factor=S*FMath::Min(Size,MaxW/FMath::Max(W,1.f));
        DrawText(Text,Color,X+CX*S-W*Factor*.5f,CY*S-H*Factor*.5f,Font,Factor);
    };
    Label(TEXT("Coins"),126,33,49,.81f,Ink);
    Label(FText::AsNumber(State.coins).ToString(),126,49,55,1.14f,Ink);
    Label(Status,247,40,45,1.f,Paper);
}
