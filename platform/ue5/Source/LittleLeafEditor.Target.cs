using UnrealBuildTool;
public class LittleLeafEditorTarget : TargetRules
{
    public LittleLeafEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("LittleLeaf");
    }
}
