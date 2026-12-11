# 文件预览面板（File Preview Pane）— Blender 插件

给 Blender 的**文件浏览器**加一个 **Preview（预览）** 面板：显示当前选中文件的缩略图、文件名和大小。

![打开弹窗里的预览面板](screenshots/pane-zh.png)

适用版本：Blender **5.0 及以上**（在 5.3.1 上开发并测试）。

[English](README.md)

## 功能

- **纯界面面板**：不是编辑器，没有工具栏、没有缩放、没有画笔。不会误点到多余功能，切换文件永远即时刷新。
- **复用 Blender 自带的缩略图系统**：图片、`.blend`、字体、视频都能预览。
- **"打开/保存"弹窗里也有**：每次打开弹窗会自动展开右侧栏，预览面板就在操作选项下面，选文件时就能先看一眼。
- **设置就在面板里**：面板顶部有 *启用预览* 勾选框和 *预览大小* 滑条；偏好设置里
  是同样两项，编辑的是同一份数据，所以两边永远同步。
- **中英双语界面**：English / 简体中文 / 繁體中文，跟随 Blender 的 *界面 → 翻译 → 语言* 设置。

## 安装

### Blender 4.2+ / 5.x（扩展包，推荐）

1. 下载 `file_preview_pane-2.1.0.zip`（或者自己构建，见下）。
2. Blender 里：**编辑 → 偏好设置 → 获取扩展（Get Extensions）**。
3. 点右上角的下拉菜单，选 **从磁盘安装（Install from Disk…）**。
4. 选中 zip，然后在附加组件列表里启用 **File Preview Pane**。

### 手动安装 / 旧版本

把 `file_preview_pane/` 整个文件夹放进 Blender 的 `scripts/addons` 目录，
在 **编辑 → 偏好设置 → 附加组件** 里启用 **File Preview Pane**。

## 使用

**打开/保存弹窗**（`文件 → 打开`、`文件 → 保存`、图像编辑器的"打开图像"……）

- 右侧栏会自动展开一次，**Preview** 面板出现在操作选项（相对路径、侦测序列……）下面。
- 在左侧列表里点文件，面板跟着变。
- 不小心关掉了侧栏？点弹窗右上角的齿轮图标就能重新打开。

**独立的文件浏览器**（把某个编辑器切成"文件浏览器"）

- 按 `N` 打开侧栏，滚动到面板列表最下面：**Preview** 面板在收藏夹等列表之后。

## 设置

**编辑 → 偏好设置 → 附加组件 → File Preview Pane → 展开**，或者直接用面板顶部的
同样两项：

| 设置 | 默认 | 说明 |
|---|---|---|
| 启用预览（Enable Preview） | 开 | 是否显示预览缩略图 |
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

- 预览是**侧栏面板**，位置由 Blender 决定：弹窗里在右侧栏，独立文件浏览器里在侧栏最下方。
  它不能拖成一个独立浮窗——Blender 只允许新区域是"编辑器类型"，而插件无法创建新的编辑器类型。
- `.blend` 预览依赖文件里内嵌的缩略图。用界面正常保存过的文件一般都有，脚本生成的可能没有。
- 缩略图来自 Blender 的预览系统，上限 256px，所以超大图会显示为缩小版。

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
