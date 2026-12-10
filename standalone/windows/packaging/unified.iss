#ifndef BundleDir
  #error BundleDir is required
#endif
#ifndef ProductAppId
  #define ProductAppId "9062E2CD-7D8E-49CA-BC27-724173E40267"
#endif
#ifndef LegacyCodexId
  #define LegacyCodexId "EF0C2534-2278-4C71-9D3C-788236728B61"
#endif
#ifndef LegacyWBId
  #define LegacyWBId "2FAEE457-F15C-4C24-9958-672AE69CA57D"
#endif
[Setup]
AppId={{{#ProductAppId}}
AppName=Codex Pets
AppVersion={#BuildVersion}
AppPublisher=RobertsVault
DefaultDirName={localappdata}\Programs\Codex Pets
DefaultGroupName=Codex Pets
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#OutputDir}
OutputBaseFilename=Codex-Pets-{#BuildVersion}-Windows-x64-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
SetupLogging=no
LicenseFile={#BundleDir}\LICENSE
SetupIconFile={#BundleDir}\CodexPets.ico
UninstallDisplayIcon={app}\CodexPets.exe
VersionInfoVersion={#NumericVersion}
AppMutex=Local\CodexPets_doubao,Local\CodexPets_mikan,Local\CodexPetsWorkBuddy_doubao,Local\CodexPetsWorkBuddy_mikan,Local\CodexPets_codex_doubao,Local\CodexPets_codex_mikan,Local\CodexPets_workbuddy_doubao,Local\CodexPets_workbuddy_mikan
CloseApplications=no
ShowLanguageDialog=yes
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "chinesesimplified"; MessagesFile: "ChineseSimplified.isl"
Name: "chinesetraditional"; MessagesFile: "ChineseTraditional.isl"
[CustomMessages]
english.Core=Pet application and artwork
english.Codex=Codex integration
english.WB=WorkBuddy integration
english.CodexHooks=Enable Codex task following
english.WBHooks=Enable WorkBuddy task following
chinesesimplified.Core=宠物程序和素材
chinesesimplified.Codex=Codex 适配
chinesesimplified.WB=WorkBuddy 适配
chinesesimplified.CodexHooks=启用 Codex 任务跟随
chinesesimplified.WBHooks=启用 WorkBuddy 任务跟随
english.CodexSkill=Install Codex chat skill
english.WBSkill=Install WorkBuddy chat skill
english.Custom=Custom
english.Migration=An earlier Codex Pets installation was found. Its preferences will be backed up, then its uninstaller will run before the new version is installed. Continue?
english.MigrationFailed=Could not safely remove the earlier installation. No new files were installed. Close the old pets, resolve its uninstall problem, then try again.
english.RestartFirst=The earlier uninstaller requested a restart. Restart Windows and run this installer again.
english.IntegrationFailed=The application was installed, but a selected integration could not be configured. Existing unrelated skills were preserved. See the local pet log and retry installation.
english.Uninstall=Uninstall Codex Pets
chinesesimplified.CodexSkill=安装 Codex 对话技能
chinesesimplified.WBSkill=安装 WorkBuddy 对话技能
chinesesimplified.Custom=自定义
chinesesimplified.Migration=检测到旧版 Codex Pets。将先备份偏好设置，再运行旧版卸载程序，随后安装新版。是否继续？
chinesesimplified.MigrationFailed=未能安全移除旧版，尚未安装新版文件。请先关闭旧版宠物并解决卸载问题，再重新安装。
chinesesimplified.RestartFirst=旧版卸载程序要求重启。请重启 Windows 后重新安装。
chinesesimplified.IntegrationFailed=程序已安装，但部分所选适配未能配置。其他现有技能已保留。请查看本机宠物日志后重新安装。
chinesesimplified.Uninstall=卸载 Codex Pets
chinesetraditional.Core=寵物程式和素材
chinesetraditional.Codex=Codex 適配
chinesetraditional.WB=WorkBuddy 適配
chinesetraditional.CodexHooks=啟用 Codex 工作跟隨
chinesetraditional.WBHooks=啟用 WorkBuddy 工作跟隨
chinesetraditional.CodexSkill=安裝 Codex 對話技能
chinesetraditional.WBSkill=安裝 WorkBuddy 對話技能
chinesetraditional.Custom=自訂
chinesetraditional.Migration=偵測到舊版 Codex Pets。將先備份偏好設定，再執行舊版解除安裝程式，隨後安裝新版。是否繼續？
chinesetraditional.MigrationFailed=未能安全移除舊版，尚未安裝新版檔案。請先關閉舊版寵物並解決解除安裝問題，再重新安裝。
chinesetraditional.RestartFirst=舊版解除安裝程式要求重新啟動。請重新啟動 Windows 後再次安裝。
chinesetraditional.IntegrationFailed=程式已安裝，但部分所選適配未能設定。其他現有技能已保留。請查看本機寵物記錄後重新安裝。
chinesetraditional.Uninstall=解除安裝 Codex Pets
[Types]
Name: "full"; Description: "Codex + WorkBuddy"
Name: "custom"; Description: "{cm:Custom}"; Flags: iscustom
[Components]
Name: "core"; Description: "{cm:Core}"; Types: full custom; Flags: fixed
Name: "codex"; Description: "{cm:Codex}"; Types: full
Name: "workbuddy"; Description: "{cm:WB}"; Types: full
[Tasks]
Name: "codexhooks"; Description: "{cm:CodexHooks}"; Components: codex; Flags: unchecked
Name: "workbuddyhooks"; Description: "{cm:WBHooks}"; Components: workbuddy; Flags: unchecked
Name: "codexskill"; Description: "{cm:CodexSkill}"; Components: codex
Name: "workbuddyskill"; Description: "{cm:WBSkill}"; Components: workbuddy
[InstallDelete]
Type: filesandordirs; Name: "{app}\Original-Artwork"
Type: files; Name: "{app}\README.md"
Type: filesandordirs; Name: "{app}\_internal\assets\atlas"
Type: filesandordirs; Name: "{app}\_internal\assets\poses"
[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Codex Pets"; Filename: "{app}\CodexPets.exe"
Name: "{autodesktop}\Codex Pets"; Filename: "{app}\CodexPets.exe"
Name: "{group}\Codex\Mikan"; Filename: "{app}\CodexPets.exe"; Parameters: "--host codex --pet mikan"; Components: codex
Name: "{group}\Codex\Doubao"; Filename: "{app}\CodexPets.exe"; Parameters: "--host codex --pet doubao"; Components: codex
Name: "{group}\WorkBuddy\Mikan"; Filename: "{app}\CodexPets.exe"; Parameters: "--host workbuddy --pet mikan"; Components: workbuddy
Name: "{group}\WorkBuddy\Doubao"; Filename: "{app}\CodexPets.exe"; Parameters: "--host workbuddy --pet doubao"; Components: workbuddy
Name: "{group}\{cm:Uninstall}"; Filename: "{uninstallexe}"
[UninstallRun]
Filename: "{app}\CodexPets.exe"; Parameters: "--host codex --configure-skills disable --quiet"; RunOnceId: "CodexSkill"; Flags: runhidden waituntilterminated
Filename: "{app}\CodexPets.exe"; Parameters: "--host workbuddy --configure-skills disable --quiet"; RunOnceId: "WBSkill"; Flags: runhidden waituntilterminated
Filename: "{app}\CodexPets.exe"; Parameters: "--host codex --configure-hooks disable --quiet"; RunOnceId: "CodexHooks"; Flags: runhidden waituntilterminated
Filename: "{app}\CodexPets.exe"; Parameters: "--host workbuddy --configure-hooks disable --quiet"; RunOnceId: "WorkBuddyHooks"; Flags: runhidden waituntilterminated

[Code]
var IntegrationError: Boolean;
    MigrationBackup: String;

function LegacyKey(Id: String): String;
begin
  Result := 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{' + Id + '}_is1';
end;

procedure BackupFile(Source, Relative: String);
var Destination: String;
begin
  if not FileExists(Source) then exit;
  Destination := MigrationBackup + '\' + Relative;
  if not ForceDirectories(ExtractFileDir(Destination)) or not FileCopy(Source, Destination, False) then
    RaiseException(CustomMessage('MigrationFailed'));
end;

procedure BackupPreferences;
var Home, Data: String;
begin
  if MigrationBackup <> '' then exit;
  MigrationBackup := ExpandConstant('{localappdata}\CodexPetsMigrationBackups\') + GetDateTimeString('yyyymmdd-hhnnss-zzz', '-', ':');
  Data := ExpandConstant('{localappdata}\CodexPets\');
  BackupFile(Data + 'doubao-settings.json', 'codex\doubao-settings.json');
  BackupFile(Data + 'mikan-settings.json', 'codex\mikan-settings.json');
  Data := ExpandConstant('{localappdata}\CodexPetsWorkBuddy\');
  BackupFile(Data + 'doubao-settings.json', 'workbuddy\doubao-settings.json');
  BackupFile(Data + 'mikan-settings.json', 'workbuddy\mikan-settings.json');
  BackupFile(ExpandConstant('{localappdata}\CodexPetsLauncher\settings.json'), 'launcher\settings.json');
  Home := GetEnv('CODEX_HOME');
  if Home = '' then Home := ExpandConstant('{userprofile}\.codex');
  BackupFile(AddBackslash(Home) + 'hooks.json', 'codex\hooks.json');
  Home := GetEnv('WORKBUDDY_HOME');
  if Home = '' then Home := ExpandConstant('{userprofile}\.workbuddy');
  BackupFile(AddBackslash(Home) + 'settings.json', 'workbuddy\settings.json');
end;

function RemoveLegacy(Id: String; var NeedsRestart: Boolean): String;
var Key, Folder, Command, Name, Before: String;
    Code: Integer;
begin
  Result := ''; Key := LegacyKey(Id);
  if not RegKeyExists(HKCU, Key) then exit;
  if not RegQueryStringValue(HKCU, Key, 'DisplayName', Name) or
     (Pos('Codex Pets', Name) <> 1) or
     not RegQueryStringValue(HKCU, Key, 'InstallLocation', Folder) then begin
    Result := CustomMessage('MigrationFailed'); exit;
  end;
  if not RegQueryStringValue(HKCU, Key, 'UninstallString', Command) then begin
    Result := CustomMessage('MigrationFailed'); exit;
  end;
  Command := RemoveQuotes(Trim(Command));
  Folder := RemoveBackslashUnlessRoot(ExpandFileName(Folder));
  Name := ExtractFileName(Command);
  if (CompareText(ExtractFileDir(ExpandFileName(Command)), Folder) <> 0) or
     (Pos('unins', Lowercase(Name)) <> 1) or (Lowercase(ExtractFileExt(Name)) <> '.exe') or
     not FileExists(Command) then begin
    Result := CustomMessage('MigrationFailed'); exit;
  end;
  BackupPreferences;
  Before := MakePendingFileRenameOperationsChecksum;
  if not Exec(Command, '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART', Folder, SW_HIDE, ewWaitUntilTerminated, Code) then begin
    Result := CustomMessage('MigrationFailed'); exit;
  end;
  if (Before <> MakePendingFileRenameOperationsChecksum) or (Code = 3010) then begin
    NeedsRestart := True; Result := CustomMessage('RestartFirst'); exit;
  end;
  if (Code <> 0) or RegKeyExists(HKCU, Key) then Result := CustomMessage('MigrationFailed');
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if RegKeyExists(HKLM, LegacyKey('{#LegacyCodexId}')) or RegKeyExists(HKLM, LegacyKey('{#LegacyWBId}')) then begin
    Result := CustomMessage('MigrationFailed'); exit;
  end;
  if RegKeyExists(HKCU, LegacyKey('{#LegacyCodexId}')) or RegKeyExists(HKCU, LegacyKey('{#LegacyWBId}')) then begin
    if not WizardSilent then
      if MsgBox(CustomMessage('Migration'), mbConfirmation, MB_YESNO) <> IDYES then begin
        Result := CustomMessage('MigrationFailed'); exit;
      end;
    Result := RemoveLegacy('{#LegacyCodexId}', NeedsRestart);
    if Result = '' then Result := RemoveLegacy('{#LegacyWBId}', NeedsRestart);
  end;
end;

procedure Configure(Parameters: String);
var Code: Integer;
begin
  if not Exec(ExpandConstant('{app}\CodexPets.exe'), Parameters + ' --quiet', '', SW_HIDE, ewWaitUntilTerminated, Code) then IntegrationError := True
  else if Code <> 0 then IntegrationError := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var Hosts, Language: String;
begin
  if CurStep = ssPostInstall then begin
    Hosts := '';
    if WizardIsComponentSelected('codex') then Hosts := '"codex"';
    if WizardIsComponentSelected('workbuddy') then begin
      if Hosts <> '' then Hosts := Hosts + ',';
      Hosts := Hosts + '"workbuddy"';
    end;
    if not SaveStringToFile(ExpandConstant('{app}\installation.json'), '{"adapters":[' + Hosts + ']}', False) then
      RaiseException(CustomMessage('IntegrationFailed'));
    Language := 'en';
    if ActiveLanguage = 'chinesesimplified' then Language := 'zh';
    if ActiveLanguage = 'chinesetraditional' then Language := 'zh-TW';
    Configure('--set-language ' + Language);
    if WizardIsComponentSelected('codex') then begin
      if WizardIsTaskSelected('codexskill') then Configure('--host codex --configure-skills enable');
      if WizardIsTaskSelected('codexhooks') then Configure('--host codex --configure-hooks enable');
    end else begin
      Configure('--host codex --configure-skills disable');
      Configure('--host codex --configure-hooks disable');
    end;
    if WizardIsComponentSelected('workbuddy') then begin
      if WizardIsTaskSelected('workbuddyskill') then Configure('--host workbuddy --configure-skills enable');
      if WizardIsTaskSelected('workbuddyhooks') then Configure('--host workbuddy --configure-hooks enable');
    end else begin
      Configure('--host workbuddy --configure-skills disable');
      Configure('--host workbuddy --configure-hooks disable');
    end;
    if IntegrationError and not WizardSilent then MsgBox(CustomMessage('IntegrationFailed'), mbError, MB_OK);
  end;
end;

function GetCustomSetupExitCode: Integer;
begin
  Result := 0;
  if IntegrationError then Result := 10;
end;
[UninstallDelete]
Type: files; Name: "{app}\installation.json"
