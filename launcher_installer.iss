[Setup]
AppName=ChromeOS Launcher Pro
AppVersion=1.0
DefaultDirName={autopf}\ChromeOS Launcher Pro
DefaultGroupName=ChromeOS Launcher Pro
UninstallDisplayIcon={app}\ChromeOSLauncher.exe
SetupIconFile=launcher.ico
Compression=lzma2
SolidCompression=yes
OutputDir=Output
OutputBaseFilename=ChromeOSLauncher_Setup

[Files]
Source: "dist\ChromeOSLauncher.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\ChromeOS Launcher Pro"; Filename: "{app}\ChromeOSLauncher.exe"
Name: "{autodesktop}\ChromeOS Launcher Pro"; Filename: "{app}\ChromeOSLauncher.exe"

[Run]
Filename: "{app}\ChromeOSLauncher.exe"; Description: "Launch ChromeOS Launcher Pro"; Flags: nowait postinstall skipifsilent
