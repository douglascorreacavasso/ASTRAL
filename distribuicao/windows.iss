[Setup]
AppId=ASTRAL.Desktop
AppName=ASTRAL
AppPublisher=ASTRAL Project
AppVersion=5.7.1
VersionInfoVersion=5.7.1.0
SetupIconFile={#SourceDir}\_internal\web\astral.ico
DefaultDirName={localappdata}\Programs\ASTRAL
DefaultGroupName=ASTRAL
PrivilegesRequired=lowest
OutputDir={#OutputDir}
OutputBaseFilename={#OutputName}
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\ASTRAL.exe
[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Icons]
Name: "{group}\ASTRAL"; Filename: "{app}\ASTRAL.exe"
Name: "{group}\ASTRAL Connect"; Filename: "{app}\ASTRAL.exe"; Parameters: "--celular"
Name: "{userdesktop}\ASTRAL"; Filename: "{app}\ASTRAL.exe"
[Run]
Filename: "{app}\ASTRAL.exe"; Description: "Abrir ASTRAL"; Flags: nowait postinstall skipifsilent
