// Native profile lifecycle for a disposable CI-only local user.
using System;
using System.ComponentModel;
using System.Collections.Generic;
using System.Runtime.InteropServices;

public sealed class Gold168ProfileSession : IDisposable
{
    [StructLayout(LayoutKind.Sequential)]
    private struct Luid { public uint LowPart; public int HighPart; }
    [StructLayout(LayoutKind.Sequential)]
    private struct TokenPrivileges { public uint Count; public Luid Luid; public uint Attributes; }
    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct ProfileInfo {
        public uint Size, Flags;
        public string UserName, ProfilePath, DefaultPath, ServerName, PolicyPath;
        public IntPtr Profile;
    }
    [DllImport("kernel32.dll")] private static extern IntPtr GetCurrentProcess();
    [DllImport("kernel32.dll", SetLastError=true)] private static extern bool CloseHandle(IntPtr handle);
    [DllImport("advapi32.dll", SetLastError=true)] private static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);
    [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)] private static extern bool LookupPrivilegeValue(string system, string name, out Luid luid);
    [DllImport("advapi32.dll", SetLastError=true)] private static extern bool AdjustTokenPrivileges(IntPtr token, bool disableAll, ref TokenPrivileges state, uint size, out TokenPrivileges previous, out uint returned);
    [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)] private static extern bool LogonUser(string user, string domain, string password, int type, int provider, out IntPtr token);
    [DllImport("userenv.dll", CharSet=CharSet.Unicode, SetLastError=true)] private static extern bool LoadUserProfile(IntPtr token, ref ProfileInfo info);
    [DllImport("userenv.dll", SetLastError=true)] private static extern bool UnloadUserProfile(IntPtr token, IntPtr profile);
    [DllImport("userenv.dll", SetLastError=true)] private static extern bool CreateEnvironmentBlock(out IntPtr environment, IntPtr token, bool inherit);
    [DllImport("userenv.dll", SetLastError=true)] private static extern bool DestroyEnvironmentBlock(IntPtr environment);
    public Dictionary<string,string> GetUserEnvironment() {
        IntPtr block;
        if (token == IntPtr.Zero || profile == IntPtr.Zero) throw new InvalidOperationException("No real loaded user profile.");
        if (!CreateEnvironmentBlock(out block, token, false)) throw Error("CreateEnvironmentBlock");
        try {
            var result = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase);
            IntPtr cursor=block;
            while (Marshal.ReadInt16(cursor)!=0) {
                string value=Marshal.PtrToStringUni(cursor);
                int split=value.IndexOf('=',1);
                if (split>0 && value[0]!='=') result[value.Substring(0,split)]=value.Substring(split+1);
                cursor=IntPtr.Add(cursor, (value.Length+1)*2);
            }
            return result;
        } finally { DestroyEnvironmentBlock(block); }
    }
    private IntPtr token, profile, parentToken;
    private TokenPrivileges oldBackup, oldRestore;
    private bool backupChanged, restoreChanged;

    private static Exception Error(string name) {
        int code = Marshal.GetLastWin32Error();
        return new Win32Exception(code, name + " failed (Win32 " + code + "): " + new Win32Exception(code).Message);
    }
    private TokenPrivileges Enable(string name) {
        Luid luid;
        if (!LookupPrivilegeValue(null, name, out luid)) throw Error(name);
        TokenPrivileges state = new TokenPrivileges { Count=1, Luid=luid, Attributes=2 };
        TokenPrivileges prior;
        uint returned;
        if (!AdjustTokenPrivileges(parentToken, false, ref state, (uint)Marshal.SizeOf(typeof(TokenPrivileges)), out prior, out returned)) throw Error(name);
        if (Marshal.GetLastWin32Error() == 1300) throw Error(name);
        return prior;
    }
    private void Restore(TokenPrivileges state) {
        if (state.Count == 0) return;
        TokenPrivileges unused; uint returned;
        if (!AdjustTokenPrivileges(parentToken, false, ref state, (uint)Marshal.SizeOf(typeof(TokenPrivileges)), out unused, out returned)) throw Error("Restore parent process privilege");
    }
    public Gold168ProfileSession(string username, string computer, string password) {
        try {
            // Enable only existing privileges on the elevated runner process; no user-right or machine policy changes.
            if (!OpenProcessToken(GetCurrentProcess(), 0x20 | 0x8, out parentToken)) throw Error("OpenProcessToken");
            oldBackup = Enable("SeBackupPrivilege"); backupChanged=true;
            oldRestore = Enable("SeRestorePrivilege"); restoreChanged=true;
            // LOGON32_LOGON_INTERACTIVE / LOGON32_PROVIDER_DEFAULT, real separate account token.
            if (!LogonUser(username, computer, password, 2, 0, out token)) throw Error("LogonUser");
            ProfileInfo info = new ProfileInfo { Size=(uint)Marshal.SizeOf(typeof(ProfileInfo)), Flags=1, UserName=username };
            if (!LoadUserProfile(token, ref info)) throw Error("LoadUserProfile");
            profile=info.Profile;
        } catch {
            try { Dispose(); } catch { }
            throw;
        }
    }
    public void Dispose() {
        Exception failure=null;
        if (profile != IntPtr.Zero) {
            if (!UnloadUserProfile(token, profile)) failure=Error("UnloadUserProfile");
            profile=IntPtr.Zero;
        }
        if (token != IntPtr.Zero) { CloseHandle(token); token=IntPtr.Zero; }
        if (parentToken != IntPtr.Zero) {
            try { if (restoreChanged) Restore(oldRestore); } catch(Exception ex) { if (failure==null) failure=ex; }
            try { if (backupChanged) Restore(oldBackup); } catch(Exception ex) { if (failure==null) failure=ex; }
            CloseHandle(parentToken); parentToken=IntPtr.Zero;
        }
        if (failure!=null) throw failure;
    }
}
