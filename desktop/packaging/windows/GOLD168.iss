; Inno Setup recipe. Requires an actually built and qualified portable distribution.
; Compile with /DAppSource="C:\path\dist\GOLD168" /DOutputPath="C:\path\installer"
#ifndef AppSource
  #error AppSource is required
#endif
#ifndef OutputPath
  #error OutputPath is required
#endif
[Setup]
AppId=VTM-Labs.GOLD168.Experimental
AppName=GOLD168 1.1 Prototype
AppVersion=1.1.0
AppPublisher=VTM Labs
DefaultDirName={localappdata}\Programs\VTM Labs\GOLD168
DefaultGroupName=GOLD168
PrivilegesRequired=lowest
OutputDir={#OutputPath}
OutputBaseFilename=GOLD168-1.1-Prototype-Setup
SetupIconFile=..\..\assets\gold168.ico
WizardImageFile=..\..\assets\installer-banner.bmp
WizardSmallImageFile=..\..\assets\installer-small.bmp
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\GOLD168.exe
[Files]
Source: "{#AppSource}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
[Icons]
Name: "{group}\GOLD168"; Filename: "{app}\GOLD168.exe"
Name: "{autodesktop}\GOLD168"; Filename: "{app}\GOLD168.exe"; Tasks: desktopicon
