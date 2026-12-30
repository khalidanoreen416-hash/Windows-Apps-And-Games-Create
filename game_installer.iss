[Setup]
AppName=Neon Rush 3D
AppVersion=1.0
DefaultDirName={autopf}\Neon Rush 3D
DefaultGroupName=Neon Rush 3D
UninstallDisplayIcon={app}\NeonRush3D.exe
SetupIconFile=game.ico
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=NeonRush3D_Setup

[Files]
Source: "dist\NeonRush3D.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Neon Rush 3D"; Filename: "{app}\NeonRush3D.exe"
Name: "{autodesktop}\Neon Rush 3D"; Filename: "{app}\NeonRush3D.exe"

[Run]
Filename: "{app}\NeonRush3D.exe"; Description: "Play Neon Rush 3D"; Flags: nowait postinstall skipifsilent
