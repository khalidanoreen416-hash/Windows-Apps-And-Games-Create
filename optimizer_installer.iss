[Setup]
AppName=RAM Optimizer Pro
AppVersion=1.0
DefaultDirName={autopf}\RAM Optimizer Pro
DefaultGroupName=RAM Optimizer Pro
UninstallDisplayIcon={app}\RamOptimizer.exe
SetupIconFile=optimizer.ico
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=RamOptimizer_Setup

[Files]
Source: "dist\RamOptimizer.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\RAM Optimizer Pro"; Filename: "{app}\RamOptimizer.exe"
Name: "{autodesktop}\RAM Optimizer Pro"; Filename: "{app}\RamOptimizer.exe"

[Run]
Filename: "{app}\RamOptimizer.exe"; Description: "Launch RAM Optimizer Pro"; Flags: nowait postinstall skipifsilent
