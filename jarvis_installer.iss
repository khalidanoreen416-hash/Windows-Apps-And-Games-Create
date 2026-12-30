[Setup]
AppName=Jarvis AI Assistant Pro
AppVersion=1.0
DefaultDirName={autopf}\Jarvis AI Assistant Pro
DefaultGroupName=Jarvis AI Assistant Pro
UninstallDisplayIcon={app}\JarvisAssistant.exe
SetupIconFile=jarvis.ico
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=JarvisAssistant_Setup

[Files]
Source: "dist\JarvisAssistant.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Jarvis AI Assistant Pro"; Filename: "{app}\JarvisAssistant.exe"
Name: "{autodesktop}\Jarvis AI Assistant Pro"; Filename: "{app}\JarvisAssistant.exe"

[Run]
Filename: "{app}\JarvisAssistant.exe"; Description: "Launch Jarvis AI Assistant Pro"; Flags: nowait postinstall skipifsilent
