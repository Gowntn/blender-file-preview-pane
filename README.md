# File Preview Pane for Blender

A side pane for Blender's **File Browser** that shows a preview of the file you
have selected — the same idea as the preview pane in a desktop file manager.

![Preview pane in the File Browser](screenshots/pane-list-mode.png)

Works with Blender **5.0 and newer** (developed and tested on 5.3.1).

[中文说明](README.zh.md)

## Features

- **Real pane, not an overlay.** The preview is a separate area next to the File
  Browser, so you can drag the divider to resize it and the file list keeps its
  columns.
- **Uses Blender's own thumbnail pipeline.** Images, `.blend` files, fonts and
  movies all preview, because the add-on reads the same previews the File
  Browser generates.
- **Full resolution images.** Image files are loaded directly, so a 4K texture
  looks sharp instead of being a 256 px thumbnail.
- **Same pane inside the Open/Save dialog.** The modal file dialog gets the
  same split pane, so the preview looks identical everywhere.

![Preview pane inside the Open dialog](screenshots/dialog-pane.png)

- **Bilingual interface.** English, 简体中文 and 繁體中文, following Blender's
  *Interface → Translation → Language* setting.
- **Remembers its width**, and can be toggled from the View menu, the context
  menu, or the sidebar.

## Install

### Blender 4.2+ / 5.x (extension package)

1. Download `file_preview_pane-1.3.0.zip` (or build it, see below).
2. In Blender: **Edit → Preferences → Get Extensions**.
3. Open the dropdown in the top right and choose **Install from Disk…**.
4. Select the zip, then enable **File Preview Pane** in the Add-ons list.

### Manual / older builds

Copy the folder `file_preview_pane/` into your Blender `scripts/addons`
directory and enable **File Preview Pane** in **Edit → Preferences → Add-ons**.

## Use

1. Switch any editor to **File Browser** (the editor type icon in its top left).
2. **View → Preview Pane** (or right-click → **Preview Pane**).
3. Click files in the list; the pane follows the selection.
4. Click the same menu entry again to close the pane.

The pane is a **read-only preview**: it draws the thumbnail, the file name and the
file size itself, and shows no editor chrome — so there is nothing to scroll,
zoom or paint on. Changing the selection is always reflected immediately.

Inside `File → Open` / `File → Save` dialogs the same **View → Preview Pane**
toggle is available in the dialog's sidebar (the *Preview* tab on the left), and
the preview pane opens on the right exactly like in a regular File Browser.

## Settings

**Edit → Preferences → Add-ons → File Preview Pane →** expand:

| Setting | Default | Meaning |
|---|---|---|
| Pane Width | 0.28 | Width of the pane as a fraction of the File Browser area |
| Full Resolution Images | On | Load images at full size instead of their 256 px preview |

## Supported files

| Type | Source | Notes |
|---|---|---|
| Images (png, jpg, exr, tga, psd, …) | The file itself | Full resolution |
| `.blend` | Embedded thumbnail | Up to 128×128, so it looks soft when enlarged |
| Movies (mp4, mov, …) | Blender preview | First frame |
| Fonts (ttf, otf, …) | Blender preview | Letter sample |
| Anything else | — | Pane stays empty |

## Known limitations

- The pane works in standalone File Browser editors and in the modal
  Open/Save dialogs. In a dialog the pane lives only as long as the dialog.
  Some file dialogs (for example third-party import operators) may not offer
  the sidebar tab at all.
- `.blend` previews require a thumbnail inside the file. Files saved normally
  from the UI have one; files produced by scripts may not.
- The pane is not saved with the `.blend`, but the window layout is. If you
  leave the pane in your startup file, the next session shows an empty pane
  until you click **View → Preview Pane** once (it adopts the existing pane
  instead of splitting again).
- Images above 32 MB or 8192 px fall back to the generated thumbnail.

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
