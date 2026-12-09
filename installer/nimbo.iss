; Instalador de Nimbo (Inno Setup 6). Se compila en CI:  ISCC /DMyAppVersion=0.7.0 installer\nimbo.iss
#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif
#define MyAppName "Nimbo"
#define MyAppPublisher "Edison Gonzalez"
#define MyAppURL "https://github.com/Terminator2424/nimbo-pc"

[Setup]
AppId={{B7C3F2A1-5D4E-4F6A-9C21-7E0A8D3B6F15}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=Nimbo-Setup-{#MyAppVersion}
SetupIconFile=..\assets\nimbo.ico
UninstallDisplayIcon={app}\Nimbo.exe
UninstallDisplayName={#MyAppName}
WizardStyle=modern
WizardSmallImageFile=wizard-small.bmp
LicenseFile=..\LICENSE
Compression=lzma2/max
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
ChangesEnvironment=yes
ShowLanguageDialog=yes
LanguageDetectionMethod=uilanguage
SetupLogging=yes
VersionInfoVersion={#MyAppVersion}.0
VersionInfoCompany={#MyAppPublisher}
VersionInfoDescription={#MyAppName} Setup
VersionInfoProductName={#MyAppName}

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
spanish.TaskDesktop=Crear un acceso directo en el escritorio
english.TaskDesktop=Create a desktop shortcut
spanish.GroupShortcuts=Accesos directos:
english.GroupShortcuts=Shortcuts:
spanish.TaskAutostart=Iniciar Nimbo con Windows (en la bandeja, en modo simulación hasta que actives «Mover de verdad»)
english.TaskAutostart=Start Nimbo with Windows (in the tray, simulation only until you turn on "Really move")
spanish.GroupStartup=Inicio:
english.GroupStartup=Startup:
spanish.TaskContext=Agregar «Fijar en Nimbo» al clic derecho de archivos y carpetas (en Windows 11: Mostrar más opciones)
english.TaskContext=Add "Pin in Nimbo" to the right-click menu of files and folders (on Windows 11: Show more options)
spanish.GroupExplorer=Explorador de archivos:
english.GroupExplorer=File Explorer:
spanish.TaskPath=Usar Nimbo-cli desde cualquier terminal (agrega la carpeta al PATH)
english.TaskPath=Use Nimbo-cli from any terminal (adds the folder to PATH)
spanish.GroupCli=Línea de comandos:
english.GroupCli=Command line:
spanish.ShortcutComment=Tu PC en orden
english.ShortcutComment=Your PC, in order
spanish.PinVerb=Fijar en Nimbo (no moverlo)
english.PinVerb=Pin in Nimbo (never move it)
spanish.OpenNimbo=Abrir Nimbo ahora
english.OpenNimbo=Open Nimbo now
spanish.UninstallDone=Nimbo se desinstaló. Tu historial, reglas y configuración se conservaron en %%LOCALAPPDATA%%\Nimbo por si lo instalas de nuevo; puedes borrar esa carpeta si no los quieres.
english.UninstallDone=Nimbo was uninstalled. Your history, rules and settings were kept in %%LOCALAPPDATA%%\Nimbo in case you install it again; you can delete that folder if you don't want them.

[Tasks]
Name: "desktopicon"; Description: "{cm:TaskDesktop}"; GroupDescription: "{cm:GroupShortcuts}"; Flags: unchecked
Name: "autostart"; Description: "{cm:TaskAutostart}"; GroupDescription: "{cm:GroupStartup}"
Name: "contextmenu"; Description: "{cm:TaskContext}"; GroupDescription: "{cm:GroupExplorer}"
Name: "addtopath"; Description: "{cm:TaskPath}"; GroupDescription: "{cm:GroupCli}"; Flags: unchecked

[Files]
Source: "..\dist\Nimbo.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\Nimbo-cli.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\Nimbo.exe"; Comment: "{cm:ShortcutComment}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\Nimbo.exe"; Tasks: desktopicon

[Registry]
; Idioma elegido en el instalador: la app arranca en ese idioma (se puede cambiar en Ajustes).
Root: HKCU; Subkey: "Software\Nimbo"; ValueType: string; ValueName: "Language"; ValueData: "{language}"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Nimbo"; ValueData: """{app}\Nimbo.exe"" --tray"; Flags: uninsdeletevalue; Tasks: autostart

; Clic derecho (menú clásico; en Windows 11 aparece en «Mostrar más opciones»). Solo HKCU: sin administrador y sobrevive a las actualizaciones de Windows.
Root: HKCU; Subkey: "Software\Classes\*\shell\NimboPin"; ValueType: string; ValueName: ""; ValueData: "{cm:PinVerb}"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\NimboPin"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\Nimbo.exe"""; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\*\shell\NimboPin\command"; ValueType: string; ValueName: ""; ValueData: """{app}\Nimbo.exe"" --shell-pin ""%1"""; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\NimboPin"; ValueType: string; ValueName: ""; ValueData: "{cm:PinVerb}"; Flags: uninsdeletekey; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\NimboPin"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\Nimbo.exe"""; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\NimboPin\command"; ValueType: string; ValueName: ""; ValueData: """{app}\Nimbo.exe"" --shell-pin ""%1"""; Tasks: contextmenu

[Run]
Filename: "{app}\Nimbo.exe"; Description: "{cm:OpenNimbo}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{cmd}"; Parameters: "/C taskkill /F /IM Nimbo.exe /T"; Flags: runhidden; RunOnceId: "MatarNimbo"

[Code]
const
  EnvKey = 'Environment';

function PathHas(const Dir: string): Boolean;
var
  P: string;
begin
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', P) then
    P := '';
  Result := Pos(';' + Lowercase(Dir) + ';', ';' + Lowercase(P) + ';') > 0;
end;

procedure AddToPath(const Dir: string);
var
  P: string;
begin
  if PathHas(Dir) then Exit;
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', P) then
    P := '';
  if (P <> '') and (P[Length(P)] <> ';') then
    P := P + ';';
  RegWriteExpandStringValue(HKCU, EnvKey, 'Path', P + Dir);
end;

procedure RemoveFromPath(const Dir: string);
var
  P, NewP: string;
begin
  if not RegQueryStringValue(HKCU, EnvKey, 'Path', P) then Exit;
  NewP := ';' + P + ';';
  StringChangeEx(NewP, ';' + Dir + ';', ';', True);
  if Length(NewP) > 0 then
    NewP := Copy(NewP, 2, Length(NewP) - 2);
  if NewP <> P then
    RegWriteExpandStringValue(HKCU, EnvKey, 'Path', NewP);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('addtopath') then
    AddToPath(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
  begin
    RemoveFromPath(ExpandConstant('{app}'));
    if not UninstallSilent then MsgBox(CustomMessage('UninstallDone'), mbInformation, MB_OK);
  end;
end;
