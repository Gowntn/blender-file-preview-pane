# Uploading to extensions.blender.org

Everything needed for the listing is in this folder.

| File | Where it goes | Requirement |
|---|---|---|
| `../dist/file_preview_pane-2.3.1.zip` | "Upload extension" | the built extension package |
| `icon.png` | Icon | 256 x 256 PNG |
| `featured.png` | Featured image | 1920 x 1080, 16:9, PNG/JPEG/WebP |
| `previews/preview-01.png` | Previews | 16:9, JPEG/PNG/WebP/MP4 |
| `previews/preview-02.png` | Previews | 16:9, JPEG/PNG/WebP/MP4 |
| `captions.md` | Preview captions | paste into each preview's caption field |
| `description.md` | Description | paste as is |
| `release-notes.md` | Release notes of the version | paste as is |

The platform requires at least one preview, the featured image and the icon before
the extension can be sent to review.

## Steps

1. Sign in at <https://extensions.blender.org/> and open **Upload** in the user menu.
2. Upload `dist/file_preview_pane-2.3.1.zip`. The manifest fills in the name,
   tagline, tags, license, permissions and Blender version.
3. Paste `description.md` into **Description**. Add **Support**:
   `https://github.com/Gowntn/blender-file-preview-pane/issues`
4. Add the two previews from `previews/` and paste their captions from
   `captions.md`:
   - `preview-01.png` - "Blender's Open dialog: Preview Settings on the left sidebar, the selected file's thumbnail, name and size on the right."
   - `preview-02.png` - "Same dialog with Enable Preview switched off - the preview panel disappears and the file list keeps its full space."
5. Upload `icon.png` and `featured.png`.
6. Open the version's **Release notes** and paste `release-notes.md`.
7. **Submit for review** (the button also converts the draft into a review request).

## Captions used

- preview-01: `Preview Settings (left) and the Preview panel (right)`
- preview-02: `Enable Preview off - the preview panel disappears`

## How to take more screenshots

Blender can screenshot its own window:

```python
import bpy

win = bpy.context.window_manager.windows[0]
area = win.screen.areas[0]
with bpy.context.temp_override(window=win, area=area):
    bpy.ops.screen.screenshot(filepath=r"D:\shots\preview.png")
```

Run it from the **Scripting** workspace (Text Editor > Run Script). To capture the
file dialog instead, open the dialog first and pass its window:

```python
import bpy

for win in bpy.context.window_manager.windows:
    if win.screen.name.startswith("temp"):          # the file dialog window
        area = next(a for a in win.screen.areas if a.type == "FILE_BROWSER")
        with bpy.context.temp_override(window=win, area=area):
            bpy.ops.screen.screenshot(filepath=r"D:\shots\dialog.png")
```

Tips for listing screenshots:

- Use the default dark theme and 100% interface scale, and keep the window at a
  fixed size so all previews match.
- Use neutral folders and file names (`D:\Textures`, `texture_rock.png`); avoid
  personal paths in the path bar.
- Make sure a colourful image is selected so the thumbnail is visible.
- Crop to exactly 16:9 and resize to 1920 x 1080 before uploading.
- One screenshot is enough to pass review, two or three tell the story better
  (enabled state, disabled state, settings).
