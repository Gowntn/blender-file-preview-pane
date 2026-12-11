# 文件预览面板（File Preview Pane）— Blender 插件

在 Blender 的**文件浏览器**右侧加一个预览窗格：左边是文件列表，右边显示当前选中文件的缩略图，和 Windows 资源管理器的预览窗格一个思路。

![文件浏览器里的预览窗格](screenshots/pane-list-mode.png)

适用版本：Blender **5.0 及以上**（在 5.3.1 上开发并测试）。

[English](README.md)

## 功能

- **真正的窗格，不是覆盖层**：预览是文件浏览器旁边独立的一块区域，可以拖动分隔条改宽度，文件列表的列不会被遮挡。
- **复用 Blender 自带的缩略图系统**：图片、`.blend`、字体、视频都能预览，因为读的就是文件浏览器自己生成的那套预览。
- **图片按原图显示**：图片文件直接加载原分辨率，4K 贴图也是清晰的，而不是 256px 缩略图。
- **"打开/保存"弹窗里也能预览**：弹窗是临时窗口不能切分，所以那里改成右侧栏里的一个 Preview 面板。

![打开弹窗右侧栏里的预览面板](screenshots/dialog-sidebar.png)

- **中英双语界面**：English / 简体中文 / 繁體中文，跟随 Blender 的
  *界面 → 翻译 → 语言* 设置自动切换。
- 宽度会记住，可以从 **查看菜单 / 右键菜单 / 侧边栏** 打开或关闭。

## 安装

### Blender 4.2+ / 5.x（扩展包，推荐）

1. 下载 `file_preview_pane-1.1.0.zip`（或者自己构建，见下）。
2. Blender 里：**编辑 → 偏好设置 → 获取扩展（Get Extensions）**。
3. 点右上角的下拉菜单，选 **从磁盘安装（Install from Disk…）**。
4. 选中 zip，然后在附加组件列表里启用 **File Preview Pane**。

### 手动安装 / 旧版本

把 `file_preview_pane/` 整个文件夹放进 Blender 的 `scripts/addons` 目录，
在 **编辑 → 偏好设置 → 附加组件** 里启用 **File Preview Pane**。

## 使用

1. 把任意编辑器切成 **文件浏览器**（区域左上角的编辑器类型图标）。
2. **查看（View）→ Preview Pane**（或右键 → **Preview Pane**）。
3. 在列表里点击文件，右边跟着变。
4. 再点一次同一项就关闭。

在 `文件 → 打开` / `文件 → 保存` 弹窗里，预览是右侧栏里的 **Preview** 面板，
每次打开弹窗会自动展开一次侧栏。

## 设置

**编辑 → 偏好设置 → 附加组件 → File Preview Pane → 展开**：

| 设置 | 默认 | 说明 |
|---|---|---|
| Pane Width | 0.28 | 预览栏宽度占文件浏览器区域的比例 |
| Full Resolution Images | 开 | 图片按原图加载，而不是 256px 预览 |
| Preview in File Dialogs | 开 | 在打开/保存弹窗里显示 Preview 面板 |
| Auto Open Sidebar in File Dialogs | 开 | 打开弹窗时自动展开侧栏，让面板可见 |

## 支持的文件类型

| 类型 | 预览来源 | 说明 |
|---|---|---|
| 图片（png、jpg、exr、tga、psd…） | 文件本身 | 全分辨率 |
| `.blend` | 文件内嵌缩略图 | 最大 128×128，放大后偏软 |
| 视频（mp4、mov…） | Blender 预览 | 首帧 |
| 字体（ttf、otf…） | Blender 预览 | 字母样例 |
| 其他 | — | 预览区留空 |

## 已知限制

- 预览栏只能在**独立的文件浏览器编辑器**里使用；`打开/保存` 弹窗是临时窗口，
  不能切分，所以那里用侧栏面板代替。
- `.blend` 预览依赖文件里内嵌的缩略图。用界面正常保存过的文件一般都有，
  脚本生成的文件可能没有。
- 预览栏不随 `.blend` 保存，但窗口布局会。如果你把它留在启动文件里，
  下次启动会看到一个空预览栏，点一次 **View → Preview Pane** 就会接管它
  （不会再多切一块）。
- 单张图片超过 32MB 或 8192px 时，会自动退回缩略图。

## 从源码构建

需要 4.2+ 的 Blender，放在 `PATH` 里（或设置 `$Blender`）。

```powershell
.\build.ps1            # 校验 + 构建到 dist/
```

或者手动：

```sh
blender --command extension validate file_preview_pane
blender --command extension build --source-dir file_preview_pane --output-dir dist
```

## 发布前检查

- [ ] 确认 `file_preview_pane/blender_manifest.toml` 里的 `maintainer`
      （现在是 `Gowntn <gowntn@163.com>`）是你愿意公开的署名和邮箱。
- [ ] 修改 manifest 里的 `version`，并在 `CHANGELOG.md` 里补一条。
- [ ] 运行 `.\build.ps1`，确认 `blender --command extension validate` 通过。
- [ ] 把 `dist/file_preview_pane-<version>.zip` 上传到
      [extensions.blender.org](https://extensions.blender.org/)（需要人工审核）。
- [ ] 在 GitHub 上打 tag，把同一个 zip 附到 Release 里。

## 许可证

GPL-3.0-or-later，见 [LICENSE](LICENSE)。
