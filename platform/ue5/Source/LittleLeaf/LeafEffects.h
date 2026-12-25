#pragma once
#include "CoreMinimal.h"
#include "Cafe.h"

class UProceduralMeshComponent;
class UTexture2D;
class ACameraActor;

// Source frames and meshes are exported by Tools/ExportLeafFX.gd.
// One depth-tested batch per active sheet, independent of output resolution.
class FLeafEffects {
    struct FCell { int32 Page; float X,Y,W,H,L,T,Width,Height,TipX,TipY,CapX,CapY; };
    struct FLayer { int32 Slot; FCell Cell; };
    struct FWashMark { float X,Y,U,V,W,R,G,B,Alpha; };
    struct FWash {float X,Y,EndX,EndY,SX,SY; TArray<FWashMark> Marks;};
    struct FDraw {
        UProceduralMeshComponent* Mesh=nullptr;
        FVector2D Size{1,1};
        TArray<FVector> Points;
        TArray<FVector2D> UV;
        TArray<FColor> Colors;
        TArray<int32> Faces;
        void Flush();
        void Point(FVector Position,FVector2D Coord,FColor Color);
    };
    FDraw Batches[11];
    TArray<FLayer> Entries[4][241];
    FCell Rim[2][7];
    FCell Gas[43],Vent[4][26],EndHeat[4][24],Glasses[18];
    FWash Wash[1200];
    FVector Right,Up,Eye;
    bool Ready=false;
    void Quad(const FCell& Cell,FVector Origin,double Unit,double Alpha,double Rotation=0.);
    void Cook(const leaf::Service& Sim,int Facing);
    void Drink(const leaf::Service& Sim,FVector Cup,bool ShowCup,FVector Tray);
    void Glint(FVector At,double Phase,bool Recalling=false);
    void Clean(double Seconds,FVector Plate,FVector Sponge);
    void Ledger(int Tick,int Facing,FVector Purse,FVector Grip);
    bool Load();
public:
    bool Init(AActor* Scene);
    void StaffRing(FVector Feet,double Seconds);
    void Update(const leaf::Service& Sim,ACameraActor* View,double Angle,FVector Purse,FVector Grip,FVector Plate,FVector Sponge,FVector Cup,bool ShowCup,FVector Tray);
};
