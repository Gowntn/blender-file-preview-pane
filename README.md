# File Preview Pane for Blender

A **Preview** panel at the top of Blender's File Browser sidebar: it shows the
thumbnail, the file name and the file size of whatever is selected in the file
list.

![Preview panel in the File Browser sidebar](screenshots/dialog-pane.png)

Works with Blender **5.0 and newer** (developed and tested on 5.3.1).

[中文说明](README.zh.md)

## Features

- **Sits in the File Browser sidebar**, above *Bookmarks*, *System*, *Volumes* and
  *Recent* — the same place in a normal File Browser and in the Open/Save dialogs.
- **Pure UI panel** — no editor, no toolbar, no zoom, no paint tools. Nothing to
  click by accident, and switching files is always instant.
- **Uses Blender's own thumbnail generator**, so images, `.blend` files, fonts and
  movies all preview.
- **Settings live in the panel itself** — an *Enable Preview* checkbox and a
  *Preview Size* slider. The add-on preferences show the same two settings and
  edit the same values, so the two places are always in sync.
- **Bilingual interface** — English, 简体中文 and 繁體中文, following Blender's
  *Interface → Translation → Language* setting.

## Install

### Blender 4.2+ / 5.x (extension package)

1. Download `file_preview_pane-2.2.0.zip` (or build it, see below).
2. In Blender: **Edit → Preferences → Get Extensions**.
3. Open the dropdown in the top right and choose **Install from Disk…**.
4. Select the zip, then enable **File Preview Pane** in the Add-ons list.

### Manual / older builds

Copy the folder `file_preview_pane/` into your Blender `scripts/addons`
directory and enable **File Preview Pane** in **Edit → Preferences → Add-ons**.

## Use

1. Open the File Browser sidebar (`N`, or the sidebar toggle in the header).
2. The **Preview** panel is the first one, right at the top.
3. Click files in the list; the panel follows.

This works the same in `File → Open`, `File → Save` and other file dialogs —
their left sidebar shows the same panel.

## Settings

Use the two controls at the top of the panel, or **Edit → Preferences →
Add-ons → File Preview Pane** (same values, always in sync):

| Setting | Default | Meaning |
|---|---|---|
| Enable Preview | On | Show the preview thumbnail |
| Preview Size | 6.0 | Display size of the thumbnail |

## Supported files

| Type | Source | Notes |
|---|---|---|
| Images (png, jpg, exr, tga, psd, …) | Blender preview | Up to 256 px |
| `.blend` | Embedded thumbnail | Up to 128 px |
| Movies (mp4, mov, …) | Blender preview | First frame |
| Fonts (ttf, otf, …) | Blender preview | Letter sample |
| Anything else | — | Shows "No preview" |

## Known limitations

- The panel is a sidebar panel, so it cannot be dragged into its own floating
  window: Blender only allows new areas to be *editor* types, and an add-on
  cannot create one.
- `.blend` previews require a thumbnail inside the file. Files saved normally
  from the UI have one; files produced by scripts may not.
- Thumbnails come from Blender's preview system and are capped at 256 px.

## Build from source

Requires Blender 4.2+ on `PATH` (or set `$Blender`).

```powershell
.\build.ps1            # validate + build into dist/
```

Or manually:

```sh
blender --command extension validate file_preview_pane
blender --command extension build --source-dir file_preview_pane --output-dir dist
```

## Project layout

```
file preview pane/
├─ file_preview_pane/          # the extension package (what gets zipped)
│  ├─ __init__.py
│  ├─ blender_manifest.toml
│  └─ LICENSE
├─ screenshots/
├─ dist/                       # build output, not committed
├─ build.ps1
├─ CHANGELOG.md
├─ LICENSE
└─ README.md / README.zh.md
```

## Publishing checklist

- [ ] Confirm `maintainer` in `file_preview_pane/blender_manifest.toml`
      (currently `Gowntn <gowntn@163.com>`) is the address you want public.
- [ ] Bump `version` in the manifest and add a `CHANGELOG.md` entry.
- [ ] Run `.\build.ps1` and check that `blender --command extension validate`
      passes.
- [ ] Upload `dist/file_preview_pane-<version>.zip` to
      [extensions.blender.org](https://extensions.blender.org/) (submissions are
      reviewed by moderators).
- [ ] Tag the release on GitHub and attach the same zip.

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
