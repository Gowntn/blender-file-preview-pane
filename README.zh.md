# 文件预览面板（File Preview Pane）— Blender 插件

[![最新版本](https://img.shields.io/github/v/release/Gowntn/blender-file-preview-pane?style=flat-square)](https://github.com/Gowntn/blender-file-preview-pane/releases)
[![许可证: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue?style=flat-square)](LICENSE)

给 Blender 文件浏览器加两个框：**左侧栏**是 **预览设置**（启用开关 + 预览大小），
**右侧栏**是 **预览**（缩略图 + 文件名 + 大小）。左侧关掉，右侧就不显示。

![左边设置、右边预览](screenshots/pane-zh.png)

适用版本：Blender **5.0 及以上**（在 5.3.1 上开发并测试）。

[English](README.md)

## 功能

- **两个面板各管一件事**：左侧栏的 *预览设置* 只有开关和尺寸；右侧栏的 *预览*
  显示缩略图、文件名、文件大小。
- **关掉开关，右侧面板直接消失**，打开弹窗时也不会再为一个空面板展开右侧栏。
- **纯界面面板**：不是编辑器，没有工具栏、没有缩放、没有画笔，切换文件永远即时刷新。
- **复用 Blender 自带的缩略图系统**：图片、`.blend`、字体、视频都能预览。
- **中英双语界面**：English / 简体中文 / 繁體中文，跟随 Blender 的 *界面 → 翻译 → 语言* 设置。

## 安装

### Blender 4.2+ / 5.x（扩展包，推荐）

1. 从 [Releases](https://github.com/Gowntn/blender-file-preview-pane/releases)
   页面下载 `file_preview_pane-<version>.zip`（或者自己构建，见下）。
2. Blender 里：**编辑 → 偏好设置 → 获取扩展（Get Extensions）**。
3. 点右上角的下拉菜单，选 **从磁盘安装（Install from Disk…）**。
4. 选中 zip，然后在附加组件列表里启用 **File Preview Pane**。

### 手动安装 / 旧版本

把 `file_preview_pane/` 整个文件夹放进 Blender 的 `scripts/addons` 目录，
在 **编辑 → 偏好设置 → 附加组件** 里启用 **File Preview Pane**。

## 使用

1. 打开文件浏览器（或任意"打开/保存"弹窗）。
2. 左侧栏是 **预览设置**。
3. 右侧栏要自己打开才能看到 **预览** 面板：点弹窗标题栏的齿轮图标（或侧栏开关、`N`）。
   插件不会替你自动展开它。
4. 在列表里点击文件，右侧预览跟着变。

## 设置

用左侧面板，或者 **编辑 → 偏好设置 → 附加组件 → File Preview Pane**（同一份数值，永远同步）：

| 设置 | 默认 | 说明 |
|---|---|---|
| 启用预览（Enable Preview） | 开 | 显示预览面板；关掉则隐藏 |
| 预览大小（Preview Size） | 6.0 | 缩略图的显示大小 |

## 支持的文件类型

| 类型 | 预览来源 | 说明 |
|---|---|---|
| 图片（png、jpg、exr、tga、psd…） | Blender 预览 | 最大 256px |
| `.blend` | 文件内嵌缩略图 | 最大 128px |
| 视频（mp4、mov…） | Blender 预览 | 首帧 |
| 字体（ttf、otf…） | Blender 预览 | 字母样例 |
| 其他 | — | 显示"无预览" |

## 已知限制

- 预览在右侧栏，需要右侧栏是打开的；**独立的文件浏览器没有这个右侧栏**，
  那里只有左侧的设置面板。
- 面板不能拖成独立浮窗：Blender 只允许新区域是"编辑器类型"，插件无法创建新的编辑器类型。
- `.blend` 预览依赖文件里内嵌的缩略图。用界面正常保存过的文件一般都有，脚本生成的可能没有。
- 缩略图来自 Blender 的预览系统，上限 256px。

## 自动发布

发布由 [`.github/workflows/release.yml`](.github/workflows/release.yml) 自动完成：

1. 修改 `file_preview_pane/blender_manifest.toml` 里的 `version`，并在
   `CHANGELOG.md` 里补一条；
2. push 到 `master`；
3. 工作流会自动构建 `file_preview_pane-<version>.zip`、打上 `v<version>` 标签、
   创建 GitHub Release 并附上 zip，Release 说明取自对应版本的 CHANGELOG。
   如果该标签已存在，则什么也不做。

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
- [ ] 改 manifest 的 `version`、补 `CHANGELOG.md`，push 到 `master`——
      工作流会自动构建并发布 Release。
- [ ] 想先在本地确认，可以跑 `.\build.ps1` 检查
      `blender --command extension validate` 是否通过。
- [ ] 把 Release 里的 `file_preview_pane-<version>.zip` 上传到
      [extensions.blender.org](https://extensions.blender.org/)（需要人工审核）。

## 许可证

GPL-3.0-or-later，见 [LICENSE](LICENSE)。
