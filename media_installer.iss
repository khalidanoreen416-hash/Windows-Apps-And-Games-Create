[Setup]
AppName=Bulk Video & Image Creator Pro
AppVersion=1.0
DefaultDirName={autopf}\Bulk Video & Image Creator Pro
DefaultGroupName=Bulk Video & Image Creator Pro
UninstallDisplayIcon={app}\MediaCreator.exe
SetupIconFile=media.ico
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=MediaCreator_Setup

[Files]
Source: "dist\MediaCreator.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Bulk Video & Image Creator Pro"; Filename: "{app}\MediaCreator.exe"
Name: "{autodesktop}\Bulk Video & Image Creator Pro"; Filename: "{app}\MediaCreator.exe"

[Run]
Filename: "{app}\MediaCreator.exe"; Description: "Launch Bulk Video & Image Creator Pro"; Flags: nowait postinstall skipifsilent
