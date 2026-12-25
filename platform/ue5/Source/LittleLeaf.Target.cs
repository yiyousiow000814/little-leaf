using UnrealBuildTool;
public class LittleLeafTarget : TargetRules
{
    public LittleLeafTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("LittleLeaf");
    }
}
