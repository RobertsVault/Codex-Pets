# Skill setup

Windows 安装器会为所选客户端自动部署并绑定对话技能，可在附加任务中取消。更新前会备份已有的本项目技能；卸载只移除本次安装拥有且未被修改的文件。安装后刷新客户端技能列表或开启新对话；客户端要求的信任确认仍需在客户端完成。以下手动步骤作为备用。

The Windows installer deploys and binds the chat skill for selected clients; this can be deselected under additional tasks. Existing project skills are backed up before updates. Uninstall removes only unchanged files owned by that installation. Refresh the client's skill list or start a new chat afterwards; any client trust confirmation still takes place in the client. The manual steps below remain a fallback.

安装 Windows 独立版后，将安装目录里的 skills/codex-pets 复制到所选客户端的本地技能目录（默认 Codex 为 ~/.codex/skills，WorkBuddy 为 ~/.workbuddy/skills；自定义主目录以客户端配置为准）。在复制后的 codex-pets 目录创建 runtime.local.json，绑定实际安装的 CodexPets.exe 路径。可用下面的 PowerShell 步骤；petInstall 改为实际安装目录，clientHome 改为所选客户端主目录。重新加载客户端技能列表后可试“豆包，出来陪我”或明确调用 codex-pets。不要把包含个人安装路径的 runtime.local.json 上传。

After installing the companion, copy skills/codex-pets from its installation directory into the chosen client's local skills directory (normally ~/.codex/skills or ~/.workbuddy/skills; respect custom client homes). Create runtime.local.json in the copied skill folder, binding the actual executable. Set petInstall and clientHome below, then reload the client skill list. Try a named pet call or explicit skill invocation. Do not publish runtime.local.json containing a personal installation path.

```powershell
$petInstall = '<installation-directory>'
$clientHome = '<client-home>'
$skills = Join-Path $clientHome 'skills'
New-Item -ItemType Directory -Path $skills -Force | Out-Null
Copy-Item -LiteralPath (Join-Path $petInstall 'skills/codex-pets') -Destination $skills -Recurse
@{executable=(Join-Path $petInstall 'CodexPets.exe')} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $skills 'codex-pets/runtime.local.json') -Encoding UTF8
```
