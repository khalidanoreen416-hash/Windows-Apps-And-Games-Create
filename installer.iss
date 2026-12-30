[Setup]
AppName=FastDownloader Pro
AppVersion=1.0
DefaultDirName={autopf}\FastDownloader Pro
DefaultGroupName=FastDownloader Pro
UninstallDisplayIcon={app}\FastDownloader.exe
SetupIconFile=app.ico
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=FastDownloader_Setup

[Files]
Source: "dist\FastDownloader.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\FastDownloader Pro"; Filename: "{app}\FastDownloader.exe"
Name: "{autodesktop}\FastDownloader Pro"; Filename: "{app}\FastDownloader.exe"

[Run]
Filename: "{app}\FastDownloader.exe"; Description: "Launch FastDownloader Pro"; Flags: nowait postinstall skipifsilent
