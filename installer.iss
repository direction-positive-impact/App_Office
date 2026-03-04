; Script pour version onefile
#define MyAppName "Boutique Manager OMAT"
#define MyAppVersion "1.0"
#define MyAppPublisher "Oumar Tom, TechEdge"
#define MyAppURL "http://www.techedgechad.com/"
#define MyAppExeName "BoutiqueManagerOMAT.exe"

[Setup]
AppId={{41FECFF3-3F8A-409D-A830-5D1E20D5B197}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={pf}\{#MyAppName}
DisableProgramGroupPage=yes
OutputDir=installer
OutputBaseFilename=BoutiqueManager_Setup_OMAT
SetupIconFile=assets\icon.ico
Compression=lzma2/ultra
SolidCompression=yes
PrivilegesRequired=admin

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer une icône sur le bureau"; GroupDescription: "Icônes supplémentaires:"; Flags: unchecked

[Files]
; Version onefile - juste l'exécutable
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "assets\*"; DestDir: "{app}\assets"; Flags: ignoreversion recursesubdirs
[Dirs]
; Ces dossiers dans Program Files (lecture seule)
Name: "{app}\assets"

; Mais les dossiers de données vont dans AppData (accessible en écriture)
Name: "{userappdata}\BoutiqueManagerOMAT"
Name: "{userappdata}\BoutiqueManagerOMAT\backups"
Name: "{userappdata}\BoutiqueManagerOMAT\exports"
Name: "{userappdata}\BoutiqueManagerOMAT\invoices"
[Icons]
Name: "{commonprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{commondesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{commonprograms}\{#MyAppName}\Désinstaller"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Lancer {#MyAppName} maintenant"; Flags: nowait postinstall skipifsilent