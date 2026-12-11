# File Preview Pane for Blender

[![Latest release](https://img.shields.io/github/v/release/Gowntn/blender-file-preview-pane?style=flat-square)](https://github.com/Gowntn/blender-file-preview-pane/releases)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-blue?style=flat-square)](LICENSE)

Adds a **Preview** panel to the right sidebar of Blender's File Browser, showing
the thumbnail, name and size of the selected file, plus a **Preview Settings**
panel in the left sidebar with an *Enable Preview* checkbox and a *Preview Size*
slider.

![Preview settings on the left, preview image on the right](screenshots/dialog-pane.png)

Left sidebar → settings. Right sidebar → the preview image. Turning the preview
off hides the right panel.

Works with Blender **5.0 and newer** (developed and tested on 5.3.1).

[中文说明](README.zh.md)

## Features

- **Two panels, one purpose.** The left sidebar (*Preview Settings*) holds the
  on/off switch and the size; the right sidebar (*Preview*) shows the thumbnail,
  file name and file size.
- **Turning it off hides the right panel** — and stops the dialog from opening the
  right sidebar for nothing.
- **Pure UI panels** — no editor, no toolbar, no zoom, no paint tools. Switching
  files is always instant.
- **Uses Blender's own thumbnail generator**, so images, `.blend` files, fonts and
  movies all preview.
- **Bilingual interface** — English, 简体中文 and 繁體中文, following Blender's
  *Interface → Translation → Language* setting.

## Install

### Blender 4.2+ / 5.x (extension package)

1. Download `file_preview_pane-<version>.zip` from the
   [Releases](https://github.com/Gowntn/blender-file-preview-pane/releases) page
   (or build it, see below).
2. In Blender: **Edit → Preferences → Get Extensions**.
3. Open the dropdown in the top right and choose **Install from Disk…**.
4. Select the zip, then enable **File Preview Pane** in the Add-ons list.

### Manual / older builds

Copy the folder `file_preview_pane/` into your Blender `scripts/addons`
directory and enable **File Preview Pane** in **Edit → Preferences → Add-ons**.

## Use

1. Open a File Browser (or any Open/Save dialog).
2. The left sidebar shows **Preview Settings**; the right sidebar shows
   **Preview**.
3. In a dialog the right sidebar opens automatically once, so the preview is
   visible straight away. Without it, click the gear icon in the header.
4. Click files in the list; the preview follows.

## Settings

Use the left panel, or **Edit → Preferences → Add-ons → File Preview Pane**
(same values, always in sync):

| Setting | Default | Meaning |
|---|---|---|
| Enable Preview | On | Show the preview panel; off hides it |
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

- The preview lives in the right sidebar, so it needs that sidebar to be open;
  in a standalone File Browser the right sidebar does not exist, and only the
  settings panel is available there.
- The panels cannot be dragged into their own floating window: Blender only
  allows new areas to be *editor* types, and an add-on cannot create one.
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

## Release workflow

Releases are automated by [`.github/workflows/release.yml`](.github/workflows/release.yml):

1. Bump `version` in `file_preview_pane/blender_manifest.toml` and add a
   `CHANGELOG.md` entry.
2. Push to `master`.
3. The workflow builds `file_preview_pane-<version>.zip`, creates the tag
   `v<version>` and publishes a GitHub release with the zip attached and the
   matching changelog section as notes. If the tag already exists, it does
   nothing.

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
- [ ] Bump `version` in the manifest and add a `CHANGELOG.md` entry, then push
      to `master` — the release workflow builds the zip and publishes it.
- [ ] Optionally run `.\build.ps1` locally first to check
      `blender --command extension validate` passes.
- [ ] Upload the released `file_preview_pane-<version>.zip` to
      [extensions.blender.org](https://extensions.blender.org/) (submissions are
      reviewed by moderators).

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
