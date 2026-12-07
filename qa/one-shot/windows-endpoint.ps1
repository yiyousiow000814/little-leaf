Get-Service Audiosrv, AudioEndpointBuilder -ErrorAction SilentlyContinue |
  Select-Object Name,Status
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
class EpEnumerator {}
[ComImport, Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"),
 InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IEndpoints {
    [PreserveSig] int EnumAudioEndpoints(int flow, int stateMask, out IntPtr devices);
    [PreserveSig] int GetDefaultAudioEndpoint(int flow, int role, out IEndpoint device);
}
[ComImport, Guid("D666063F-1587-4E43-81F1-B948E807363F"),
 InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IEndpoint {
    [PreserveSig] int Activate(ref Guid iid, uint clsctx, IntPtr options, out IntPtr iface);
    [PreserveSig] int OpenPropertyStore(uint mode, out IntPtr props);
    [PreserveSig] int GetId(out IntPtr id);
    [PreserveSig] int GetState(out uint state);
}
public static class LeafEndpoint {
    public static string DefaultConsoleRender() {
        try {
            IEndpoints ep = (IEndpoints)new EpEnumerator();
            IEndpoint dev;
            int get = ep.GetDefaultAudioEndpoint(0, 0, out dev);
            if (get < 0 || dev == null) return "endpoint_active=false endpoint_hr=0x" + get.ToString("X8");
            uint state;
            int sr = dev.GetState(out state);
            return "endpoint_active=" + (sr >= 0 && state == 1) +
                " endpoint_hr=0x" + get.ToString("X8") + " state_hr=0x" + sr.ToString("X8") + " state=" + state;
        } catch (COMException error) {return "endpoint_active=false endpoint_hr=0x" + error.ErrorCode.ToString("X8");}
    }
}
'@
[LeafEndpoint]::DefaultConsoleRender()
