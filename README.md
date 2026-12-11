# Codex Pets · 橘宝与豆包

原生 Codex 宠物与 Windows 桌面伙伴，支持 Codex／WorkBuddy。 / Native Codex pets and a Windows companion for Codex / WorkBuddy.

### 动画 / Animations

| 宠物 / Pet | 工作与休息 / Tasks and rest | 互动 / Interactions |
| --- | --- | --- |
| 橘宝 Mikan | ![Mikan tasks](media/mikan-tasks.gif) | ![Mikan interactions](media/mikan-interactions.gif) |
| 豆包 Doubao | ![Doubao tasks](media/doubao-tasks.gif) | ![Doubao interactions](media/doubao-interactions.gif) |

上述细致动画展示独立版表现。原生版按客户端固定帧表播放，动作集合与持续时间有所不同。

Detailed animation previews show the standalone edition. Native playback follows the client's fixed frame table and has a different action set and timing.

| 下载 / Download | 要求 / Requirements |
| --- | --- |
| [Native ZIP](https://github.com/RobertsVault/Codex-Pets/releases/download/v1.2.0/Codex-Pets-1.2.0-Native.zip) | 支持 v2 自定义宠物的 Codex 客户端 / v2-compatible Codex client |
| [Windows Setup](https://github.com/RobertsVault/Codex-Pets/releases/download/v1.2.0/Codex-Pets-1.2.0-Windows-x64-Setup.exe) | Windows 10/11 x64；无需另装 Python / Python bundled |

## 安装与使用

**原生版**：完整解压 Native ZIP，Windows 双击 `install.cmd`，然后在 Codex 宠物列表中选择橘宝或豆包。默认安装到 `~/.codex/pets`，支持 `CODEX_HOME`；已有宠物备份到同级 `pet-backups`。卸载时关闭宠物并删除对应的 `mikan`／`doubao` 目录。macOS/Linux 的兼容客户端可使用 `sh install.sh`，尚未实测。

**Windows 独立版**：运行 Setup，选择简中、繁中或英文，以及 Codex、WorkBuddy 或两者适配。安装器会检测旧独立版，先备份设置并运行旧卸载器，再安装新版；若旧版卸载失败或需要重启，请处理后重新安装。

从开始菜单打开 **Codex Pets**，选择客户端与宠物。勾选“记住我的选择”可跳过下次启动面板；右键可重新打开面板。两只宠物可同时运行。

- 单击摸头、双击玩球、中键喂食、拖动移动，Esc 退出。
- 右键切换宠物、语言和显示大小，默认 1×。
- 声音默认关闭，在 **设置 → 宠物声音** 中开启。
- 安装时可选启用任务跟随；按客户端提示审阅并信任，右键可暂停或恢复。
- 安装器默认部署所选客户端的对话技能，可取消。刷新客户端技能列表或开启新对话后，可说“豆包，出来陪我”“橘宝玩球”，也可显式调用 `codex-pets`。手动配置见 [Skill setup](skills/INSTALL.md)。

卸载独立版使用 Windows“已安装的应用”中的 **Codex Pets**。若没有窗口或任务状态异常，先从右键菜单清除任务状态；无法打开窗口时检查 `%LOCALAPPDATA%/CodexPets` 或 `%LOCALAPPDATA%/CodexPetsWorkBuddy` 中的错误日志。

## Install and use

**Native pets:** Extract Native ZIP fully, run `install.cmd` on Windows, then choose Mikan or Doubao in Codex. The default is `~/.codex/pets`, respecting `CODEX_HOME`; existing pets are backed up to the sibling `pet-backups` folder. To uninstall, close the pet and remove its `mikan` / `doubao` directory. Compatible macOS/Linux clients can use `sh install.sh`; these platforms have not been tested.

**Windows companion:** Run Setup, choose Simplified Chinese, Traditional Chinese or English, and select Codex, WorkBuddy or both. Setup detects legacy companion installations, backs up preferences and runs their uninstallers before installing the new version. Resolve any uninstall failure or required restart before retrying.

Open **Codex Pets** from Start and select a client and pet. Remember your choice to skip the launcher next time; reopen it from the context menu. Both pets can run together.

- Click for head pats, double-click to play ball, middle-click for a snack, drag to move, or Esc to quit.
- Right-click to switch pets, language or size; the default size is 1×.
- Sounds default off. Enable **Settings → Pet sounds**.
- Optionally enable task following in Setup and review/trust it in your client. Pause or resume it from the context menu.
- Setup deploys the chat skill for selected clients by default; you can opt out. Refresh the client's skills or start a new chat, then try “Doubao, come keep me company”, “Mikan, play ball”, or explicitly invoke `codex-pets`. See [Skill setup](skills/INSTALL.md) for manual configuration.

Uninstall **Codex Pets** from Windows Installed apps. Clear a stuck task from the context menu. If no window appears, inspect the error log in `%LOCALAPPDATA%/CodexPets` or `%LOCALAPPDATA%/CodexPetsWorkBuddy`.

[MIT License](LICENSE) · [素材与声音许可 / Artwork and audio](ASSET-NOTICE.md)

社区项目，非 OpenAI 官方发行。 / Community project; not an official OpenAI release.
