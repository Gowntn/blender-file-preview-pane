Preview pane for Blender's File Browser.

Select a file in the list and the right sidebar shows its **thumbnail**, **file name** and **file size**. The left sidebar holds the settings — an *Enable Preview* switch and a *Preview Size* slider — and turning the preview off simply hides the panel.

## How it works

- **Preview Settings** (left sidebar): an on/off switch and the thumbnail size.
- **Preview** (right sidebar): thumbnail, name and size of the selected file.
- The panel and the add-on preferences edit the same two settings, so they always stay in sync.

## Where it works

The two-panel layout shows up in Blender's **Open**, **Save** and **Import** dialogs, including *Open Image* and any other operator that uses the file selector. In a standalone File Browser editor only the settings panel is available, because the right sidebar belongs to file dialogs.

## Thumbnails

Previews come from Blender's own thumbnail generator, so images, `.blend` files, fonts and movies all work. Thumbnails are capped at 256 px; a `.blend` preview needs a thumbnail stored inside the file (files saved normally from the UI have one).

## Interface

English, 简体中文 and 繁體中文, following Blender's *Interface → Translation → Language* setting.

## Compatibility

Blender 5.0 and newer, developed and tested on 5.3.1. Licensed GPL-3.0-or-later.
Source: https://github.com/Gowntn/blender-file-preview-pane
