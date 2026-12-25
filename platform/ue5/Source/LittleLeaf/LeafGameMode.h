#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "Cafe.h"
#include <array>
#include "LeafEffects.h"
#include "LeafGameMode.generated.h"

class UTexture2D;
class UMaterialInstanceDynamic;
class ACameraActor;
class UProceduralMeshComponent;

UCLASS()
class ALeafGameMode final : public AGameModeBase
{
    GENERATED_BODY()
public:
    ALeafGameMode();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    const leaf::Service& Cafe() const {return Simulation;}
    bool IsPausedForReview() const {return Paused;}
private:
    void Refresh();
    void CameraStep(float Dt);
    void LoadGeometry();
    struct FDeform {
        struct FDelta { FVector3f Position,Normal; };
        TArray<FDelta> Deltas;
        TArray<FVector> Rest,Normals,Points,Directions;
        std::array<float,21> Last{};
        int32 Targets=0;
        void Apply(UProceduralMeshComponent* Mesh,const std::array<float,21>& Shape);
    };
    TMap<FName,FDeform> Deformations;
    bool LoadExpressions();
    UPROPERTY() TObjectPtr<ACameraActor> View;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> DaybookSurface;
    UPROPERTY() TMap<FName,TObjectPtr<UProceduralMeshComponent>> Parts;
    leaf::Service Simulation;
    FLeafEffects Effects;
    double ClockSeconds=0, Remainder=0, Orbit=45, GoalOrbit=45, Width=1810, GoalWidth=1810;
    FVector Focus=FVector(580,445,68);
    int32 CheckoutFrame=-1, CheckoutWarmup=0, FirstFrame=0, LastFrame=0;
    double CheckoutAngle=120.;
    bool KitchenReview=false, KitchenTest=false, CastReview=false, DetailReview=false, ProofReview=false, ServiceReview=false, Paused=false, CaptureMode=false, CaptureSent=false;
};

UCLASS()
class ALeafHUD final : public AHUD
{
    GENERATED_BODY()
public:
    virtual void BeginPlay() override;
    virtual void DrawHUD() override;
private:
    UPROPERTY() TObjectPtr<UTexture2D> Rail;
    UPROPERTY() TObjectPtr<UTexture2D> Wallet;
    UPROPERTY() TObjectPtr<UTexture2D> Sign;
};
