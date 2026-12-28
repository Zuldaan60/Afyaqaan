[Setup]
AppName=Afyaqaan
AppVersion=1.0
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\Afyaqaan.exe
DefaultDirName={localappdata}\Programs\Afyaqaan
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputBaseFilename=Afyaqaan-Setup
Compression=lzma2/fast
SolidCompression=no

[Files]
Source: "dist\Afyaqaan\*"; DestDir: "{app}"; Flags: recursesubdirs

[Icons]
Name: "{autoprograms}\Afyaqaan"; Filename: "{app}\Afyaqaan.exe"
Name: "{autodesktop}\Afyaqaan"; Filename: "{app}\Afyaqaan.exe"
