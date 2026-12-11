# SPDX-License-Identifier: GPL-3.0-or-later
"""File Preview Pane for Blender 5.x

Adds a side pane to the File Browser that shows a preview (thumbnail) of the
currently selected file, similar to the preview pane of a desktop file manager.

Usage
-----
File Browser -> View -> Preview Pane   (or right-click -> Preview Pane)

The pane reuses Blender's own thumbnail generator, so it works for images,
.blend files, fonts and movies. Image files can optionally be shown at full
resolution.
"""

import os

import bpy
from bpy.types import Operator, Panel

# Module name the add-on is registered under. For a Blender extension this is
# ``bl_ext.<repo>.<id>``; for a legacy install it is the folder/file name.
ADDON_ID = __package__ or __name__

#: UI strings for non-English locales. Keys are ``(context, msgid)`` tuples as
#: documented for ``bpy.app.translations.register``; ``"*"`` matches any context.
TRANSLATIONS = {
    "zh_HANS": {
        ("*", "Preview Pane"): "预览面板",
        ("*", "Preview"): "预览",
        ("*", "Show Preview Pane"): "显示预览面板",
        ("*", "Hide Preview Pane"): "隐藏预览面板",
        ("*", "No file selected"): "未选择文件",
        ("*", "No preview"): "无预览",
        ("*", "No File Browser area found"): "找不到文件浏览器区域",
        ("*", "Show or hide the file preview pane next to the File Browser"):
            "在文件浏览器旁边显示或隐藏文件预览面板",
        ("*", "Pane Width"): "面板宽度",
        ("*", "Width of the preview pane as a fraction of the File Browser area"):
            "预览面板宽度占文件浏览器区域的比例",
        ("*", "Full Resolution Images"): "图片按原图显示",
        ("*", "Show image files at full resolution instead of using the generated thumbnail"):
            "图片以原分辨率显示，而不是使用生成的缩略图",
        ("*", "Preview in File Dialogs"): "在文件弹窗中预览",
        ("*", "Show a preview panel in the right sidebar of File > Open / Save dialogs"):
            "在“打开/保存”弹窗的右侧栏显示预览面板",
        ("*", "Auto Open Sidebar in File Dialogs"): "自动展开弹窗侧栏",
        ("*", "Open the dialog sidebar once so the preview panel is visible"):
            "打开弹窗时自动展开一次右侧栏，让预览面板可见",
    },
    "zh_HANT": {
        ("*", "Preview Pane"): "預覽面板",
        ("*", "Preview"): "預覽",
        ("*", "Show Preview Pane"): "顯示預覽面板",
        ("*", "Hide Preview Pane"): "隱藏預覽面板",
        ("*", "No file selected"): "未選擇檔案",
        ("*", "No preview"): "無預覽",
        ("*", "No File Browser area found"): "找不到檔案瀏覽器區域",
        ("*", "Show or hide the file preview pane next to the File Browser"):
            "在檔案瀏覽器旁顯示或隱藏檔案預覽面板",
        ("*", "Pane Width"): "面板寬度",
        ("*", "Width of the preview pane as a fraction of the File Browser area"):
            "預覽面板寬度佔檔案瀏覽器區域的比例",
        ("*", "Full Resolution Images"): "圖片按原圖顯示",
        ("*", "Show image files at full resolution instead of using the generated thumbnail"):
            "圖片以原解析度顯示，而非使用產生的縮圖",
        ("*", "Preview in File Dialogs"): "在檔案彈窗中預覽",
        ("*", "Show a preview panel in the right sidebar of File > Open / Save dialogs"):
            "在「開啟／儲存」彈窗的右側欄顯示預覽面板",
        ("*", "Auto Open Sidebar in File Dialogs"): "自動展開彈窗側欄",
        ("*", "Open the dialog sidebar once so the preview panel is visible"):
            "開啟彈窗時自動展開一次右側欄，讓預覽面板可見",
    },
}

IMAGE_EXT = {
    ".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".exr", ".hdr",
    ".psd", ".dds", ".jp2", ".webp", ".gif", ".avif", ".svg",
}
MOVIE_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".mpg", ".mpeg", ".flv", ".ogv"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2", ".pfb", ".pfm"}
BLEND_EXT = {".blend"}

PANE_IMAGE_NAME = "FilePreviewPane"
PANE_FRACTION_DEFAULT = 0.28
TICK_SECONDS = 0.25
MAX_GENERATED_SIZE = 512


def _log(*args):
    print("[file_preview_pane]", *args)


def _t(text):
    """Translate a UI string for the current locale."""
    try:
        return bpy.app.translations.pgettext_iface(text)
    except Exception:
        return text


def _prefs():
    try:
        addon = bpy.context.preferences.addons.get(ADDON_ID)
        return addon.preferences if addon else None
    except Exception:
        return None


def _pane_fraction():
    prefs = _prefs()
    value = getattr(prefs, "pane_fraction", PANE_FRACTION_DEFAULT) if prefs else PANE_FRACTION_DEFAULT
    return min(max(float(value), 0.10), 0.60)


def _direct_images():
    prefs = _prefs()
    return bool(getattr(prefs, "direct_images", True)) if prefs else True


def _option(name, default):
    prefs = _prefs()
    if prefs is None:
        return default
    return getattr(prefs, name, default)


def _window_region(area):
    for region in area.regions:
        if region.type == "WINDOW":
            return region
    return None


def _find_window(ptr):
    for win in bpy.context.window_manager.windows:
        if win.as_pointer() == ptr:
            return win
    return None


def _find_area(win, ptr):
    for area in win.screen.areas:
        if area.as_pointer() == ptr:
            return area
    return None


def _file_browser_areas(win):
    return [a for a in win.screen.areas if a.type == "FILE_BROWSER"]


def _area_rect(area):
    return (area.x, area.y, area.x + area.width, area.y + area.height)

def _file_kind(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in IMAGE_EXT:
        return "IMAGE"
    if ext in BLEND_EXT:
        return "BLEND"
    if ext in MOVIE_EXT:
        return "MOVIE"
    if ext in FONT_EXT:
        return "FONT"
    return None


def _file_path(space, entry):
    try:
        directory = os.fsdecode(space.params.directory)
    except Exception:
        directory = ""
    rel = getattr(entry, "relative_path", None) or getattr(entry, "name", None) or ""
    rel = rel.replace("\\", "/")
    if not rel:
        return None
    return os.path.normpath(os.path.join(directory, rel))


def _active_entry(win, area):
    region = _window_region(area)
    try:
        with bpy.context.temp_override(window=win, screen=win.screen, area=area, region=region):
            return bpy.context.active_file
    except Exception:
        return None


class _State:
    enabled = False
    window = 0
    screen = 0
    source = 0
    pane = 0
    image = None
    loaded = None
    key = None
    pcoll = None
    pending = None
    pending_before = None
    pending_snapshot = None
    pending_tries = 0


STATE = _State()


def _drop_pane_image():
    if STATE.image is not None:
        try:
            bpy.data.images.remove(STATE.image)
        except Exception:
            pass
        STATE.image = None


def _drop_loaded_image():
    if STATE.loaded is not None:
        img = STATE.loaded
        STATE.loaded = None
        try:
            if img.users == 0:
                bpy.data.images.remove(img)
        except Exception:
            pass


def _reset():
    STATE.enabled = False
    STATE.window = 0
    STATE.screen = 0
    STATE.source = 0
    STATE.pane = 0
    STATE.key = None
    _drop_loaded_image()
    try:
        bpy.app.timers.unregister(_tick)
    except (ValueError, Exception):
        pass


def _ensure_image():
    if STATE.image is not None:
        try:
            STATE.image.name  # noqa: B018  (validate)
            return STATE.image
        except Exception:
            STATE.image = None
    img = bpy.data.images.new(PANE_IMAGE_NAME, 4, 4, alpha=False)
    img.use_fake_user = False
    STATE.image = img
    return img


def _collection():
    if STATE.pcoll is None:
        import bpy.utils.previews as previews
        STATE.pcoll = previews.new()
    return STATE.pcoll


def _preview_key(path, ftype):
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = 0.0
    return "%s|%s|%.3f" % (ftype, path, mtime)


def _generated_from_preview(path, ftype):
    """Return an Image datablock holding Blender's generated thumbnail, or None."""
    import bpy.utils.previews as previews
    coll = _collection()
    name = _preview_key(path, ftype)
    preview = None
    try:
        preview = coll.get(name)
    except KeyError:
        preview = None
    if preview is None:
        try:
            preview = coll.load(name, path, ftype)
        except Exception as exc:
            _log("load failed", exc)
            return None
    width, height = preview.image_size
    if not width or not height:
        # Preview generation can be deferred, retry on a later tick.
        return None
    if max(width, height) > MAX_GENERATED_SIZE:
        return None
    pixels = preview.image_pixels_float
    if len(pixels) < width * height * 4:
        return None
    img = _ensure_image()
    if tuple(img.size) != (width, height):
        img.scale(width, height)
    img.colorspace_settings.name = "sRGB"
    img.pixels[:] = pixels[:width * height * 4]
    img.update()
    return img


def _image_from_file(path):
    try:
        if os.path.getsize(path) > 64 * 1024 * 1024:
            return None
    except OSError:
        return None
    try:
        img = bpy.data.images.load(path, check_existing=True)
    except Exception:
        return None
    width, height = img.size
    if not width or not height or max(width, height) > 8192:
        try:
            if img.users == 0:
                bpy.data.images.remove(img)
        except Exception:
            pass
        return None
    return img


def _apply_preview(win, pane, path, ftype):
    space = pane.spaces.active
    img = None
    if ftype == "IMAGE" and _direct_images():
        img = _image_from_file(path)
        if img is not None:
            _drop_loaded_image()
            STATE.loaded = img
    if img is None:
        img = _generated_from_preview(path, ftype)
        if img is None:
            return False
    if img is STATE.image:
        _drop_loaded_image()
    if space.image is not img:
        space.image = img
        region = _window_region(pane)
        try:
            with bpy.context.temp_override(window=win, screen=win.screen, area=pane, region=region):
                bpy.ops.image.view_all(fit_view=True)
        except Exception:
            pass
    pane.tag_redraw()
    return True


def _clear_pane(win, pane):
    space = pane.spaces.active
    if space.image is STATE.loaded or space.image is STATE.image:
        space.image = None
    _drop_loaded_image()
    pane.tag_redraw()


def _tick():
    if not STATE.enabled:
        return None
    win = _find_window(STATE.window)
    if win is None:
        _reset()
        return None
    pane = _find_area(win, STATE.pane)
    source = _find_area(win, STATE.source)
    if pane is None or pane.type != "IMAGE_EDITOR":
        _reset()
        return None
    if source is None or source.type != "FILE_BROWSER":
        _reset()
        return None
    space = source.spaces.active
    if space.params is None:
        return TICK_SECONDS
    entry = _active_entry(win, source)
    if entry is None:
        key = None
        path = None
        ftype = None
    else:
        path = _file_path(space, entry)
        ftype = _file_kind(path) if path else None
        key = (path, ftype, os.path.getmtime(path) if path and os.path.exists(path) else 0.0)
    if key != STATE.key:
        STATE.key = key
        if path and ftype:
            if not _apply_preview(win, pane, path, ftype):
                _clear_pane(win, pane)
        else:
            _clear_pane(win, pane)
    else:
        # Image datablocks are not stored in the screen, restore after reload.
        pane_space = pane.spaces.active
        if pane_space.image is None and path and ftype:
            _apply_preview(win, pane, path, ftype)
    return TICK_SECONDS


def _begin_tick():
    try:
        bpy.app.timers.unregister(_tick)
    except (ValueError, Exception):
        pass
    bpy.app.timers.register(_tick, first_interval=TICK_SECONDS, persistent=True)


def _space_snapshot(space):
    params = space.params
    if params is None:
        return None
    return {
        "directory": params.directory,
        "display_type": params.display_type,
        "display_size_discrete": params.display_size_discrete,
    }


def _restore_snapshot(space, snapshot):
    if not snapshot:
        return
    params = space.params
    if params is None:
        return
    for key, value in snapshot.items():
        try:
            setattr(params, key, value)
        except Exception:
            pass


def _conclude_split():
    win = _find_window(STATE.window)
    if win is None:
        _reset()
        return None
    STATE.pending_tries += 1
    if STATE.pending_tries > 60:
        _reset()
        return None
    pair = _new_area_pair(win, STATE.pending_before)
    if pair is None:
        return 0.05
    left, right = pair
    pane = right
    source = left
    if pane.type != "IMAGE_EDITOR":
        pane.type = "IMAGE_EDITOR"
    if source.type != "FILE_BROWSER":
        _reset()
        return None
    _restore_snapshot(source.spaces.active, STATE.pending_snapshot)
    space = pane.spaces.active
    for attr, value in (("show_region_header", False),
                        ("show_region_toolbar", False),
                        ("show_region_ui", False)):
        try:
            setattr(space, attr, value)
        except Exception:
            pass
    STATE.source = source.as_pointer()
    STATE.pane = pane.as_pointer()
    STATE.enabled = True
    STATE.key = None
    STATE.pending = None
    _begin_tick()
    return None


def _new_area_pair(win, before_ptrs):
    """Find the freshly created area and the area it was split from."""
    new_area = None
    for area in win.screen.areas:
        if area.as_pointer() not in before_ptrs:
            new_area = area
            break
    if new_area is None or new_area.width <= 0 or new_area.height <= 0:
        return None
    for other in win.screen.areas:
        if other is new_area or other.width <= 0 or other.height <= 0:
            continue
        if abs(other.y - new_area.y) > 2 or abs(other.height - new_area.height) > 2:
            continue
        gap = max(other.x, new_area.x) - min(other.x + other.width,
                                             new_area.x + new_area.width)
        if -2 <= gap <= 16:
            left, right = (other, new_area) if other.x < new_area.x else (new_area, other)
            return left, right
    return None


def _adjacent_image_editor(win, fb_area):
    """Return a headerless Image Editor sitting next to ``fb_area`` (our pane)."""
    for area in win.screen.areas:
        if area.type != "IMAGE_EDITOR":
            continue
        try:
            if area.spaces.active.show_region_header:
                continue
        except Exception:
            continue
        if abs(area.y - fb_area.y) > 2 or abs(area.height - fb_area.height) > 2:
            continue
        gap = max(area.x, fb_area.x) - min(area.x + area.width, fb_area.x + fb_area.width)
        if -2 <= gap <= 16:
            return area
    return None


def _adopt(win, source, pane):
    STATE.window = win.as_pointer()
    STATE.screen = win.screen.as_pointer()
    STATE.source = source.as_pointer()
    STATE.pane = pane.as_pointer()
    STATE.enabled = True
    STATE.key = None
    STATE.pending = None
    _begin_tick()


class FILEPREVIEW_OT_toggle(Operator):
    bl_idname = "file_preview_pane.toggle"
    bl_label = "Preview Pane"
    bl_description = "Show or hide the file preview pane next to the File Browser"

    @classmethod
    def poll(cls, context):
        if context.area is not None and context.area.type == "FILE_BROWSER":
            return True
        return any(a.type == "FILE_BROWSER" for a in context.window.screen.areas)

    def execute(self, context):
        win = context.window
        if STATE.enabled and STATE.window == win.as_pointer():
            pane = _find_area(win, STATE.pane)
            if pane is not None:
                try:
                    with bpy.context.temp_override(window=win, screen=win.screen,
                                                   area=pane, region=_window_region(pane)):
                        bpy.ops.screen.area_close()
                except Exception as exc:
                    _log("close failed", exc)
            _reset()
            return {"FINISHED"}

        area = context.area if context.area is not None and context.area.type == "FILE_BROWSER" else None
        if area is None:
            candidates = _file_browser_areas(win)
            if not candidates:
                self.report({"WARNING"}, _t("No File Browser area found"))
                return {"CANCELLED"}
            area = max(candidates, key=lambda a: a.width * a.height)

        # A pane may already exist from a saved window layout (e.g. after a restart).
        existing = _adjacent_image_editor(win, area)
        if existing is not None:
            _adopt(win, area, existing)
            return {"FINISHED"}

        before = {a.as_pointer() for a in win.screen.areas}
        region = _window_region(area)
        snapshot = _space_snapshot(area.spaces.active)
        # ``factor`` is the fraction kept by the left (file browser) part.
        factor = min(max(1.0 - _pane_fraction(), 0.40), 0.90)
        try:
            with bpy.context.temp_override(window=win, screen=win.screen, area=area, region=region):
                bpy.ops.screen.area_split(direction="VERTICAL", factor=factor)
        except Exception as exc:
            self.report({"WARNING"}, "Could not split the area: %s" % exc)
            return {"CANCELLED"}

        STATE.pending = True
        STATE.pending_before = before
        STATE.pending_snapshot = snapshot
        STATE.pending_tries = 0
        STATE.window = win.as_pointer()
        STATE.screen = win.screen.as_pointer()
        bpy.app.timers.register(_conclude_split, first_interval=0.05)
        return {"FINISHED"}


def _draw_toggle(self, context):
    layout = self.layout
    area = getattr(context, "area", None)
    active = (STATE.enabled and area is not None and context.window is not None
              and STATE.window == context.window.as_pointer())
    layout.separator()
    layout.operator("file_preview_pane.toggle", text=_t("Preview Pane"), icon="IMAGE_DATA",
                    depress=active)


class FILEPREVIEW_PT_settings(Panel):
    bl_idname = "FILEPREVIEW_PT_settings"
    bl_label = "Preview Pane"
    bl_space_type = "FILE_BROWSER"
    bl_region_type = "TOOLS"
    bl_category = "Preview"

    def draw(self, context):
        layout = self.layout
        layout.operator("file_preview_pane.toggle",
                        text=_t("Hide Preview Pane") if STATE.enabled else _t("Show Preview Pane"),
                        icon="IMAGE_DATA")


class FILEPREVIEW_PT_dialog(Panel):
    """Preview panel for the modal file dialog (File > Open / Save / Import...)."""

    bl_idname = "FILEPREVIEW_PT_dialog"
    bl_label = "Preview"
    bl_space_type = "FILE_BROWSER"
    bl_region_type = "TOOL_PROPS"
    bl_order = 0

    @classmethod
    def poll(cls, context):
        if not _option("dialog_preview", True):
            return False
        space = getattr(context, "space_data", None)
        if space is None or getattr(space, "type", None) != "FILE_BROWSER":
            return False
        if getattr(space, "active_operator", None) is None:
            return False
        return getattr(space, "browse_mode", "FILES") == "FILES"

    def draw(self, context):
        layout = self.layout
        entry = getattr(context, "active_file", None)
        if entry is None:
            layout.label(text=_t("No file selected"), icon="INFO")
            return
        path = _file_path(context.space_data, entry)
        icon = _ICON_CACHE.get(_icon_key(path)) if path else 0
        if not icon and path:
            key = _icon_key(path)
            if key not in _ICON_TRIED:
                _ICON_TRIED.add(key)
                icon = _ensure_icon(path)
                if len(_ICON_TRIED) > 256:
                    _ICON_TRIED.clear()
        if not icon:
            icon = getattr(entry, "preview_icon_id", 0)
        if icon:
            try:
                scale = max(4.0, min(12.0, (context.region.width - 40) / 32.0))
            except Exception:
                scale = 8.0
            layout.template_icon(icon_value=icon, scale=scale)
        else:
            layout.label(text=_t("No preview"), icon="INFO")
        layout.label(text=entry.name)
        if path:
            try:
                stat = os.stat(path)
                layout.label(text="%.1f KB" % (stat.st_size / 1024.0), icon="FILE")
            except OSError:
                pass


_DIALOG_SEEN = set()
_ICON_CACHE = {}
_ICON_TRIED = set()


def _icon_key(path):
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = 0.0
    return (path, mtime)


def _ensure_icon(path):
    """Return a preview icon id for ``path`` (cached), generating it if needed."""
    if not path:
        return 0
    key = _icon_key(path)
    icon = _ICON_CACHE.get(key)
    if icon:
        return icon
    ftype = _file_kind(path)
    if not ftype:
        return 0
    try:
        coll = _collection()
        name = _preview_key(path, ftype)
        try:
            preview = coll[name]
        except KeyError:
            preview = coll.load(name, path, ftype)
        icon = preview.icon_id
    except Exception:
        return 0
    if icon:
        if len(_ICON_CACHE) > 96:
            _ICON_CACHE.clear()
        _ICON_CACHE[key] = icon
    return icon


def _dialog_tick():
    """Prepare preview icons and open the dialog sidebar once per file dialog."""
    try:
        if not _option("dialog_preview", True):
            return 0.6
        auto = _option("dialog_auto_open", True)
        for win in bpy.context.window_manager.windows:
            if win.screen is None:
                continue
            for area in win.screen.areas:
                if area.type != "FILE_BROWSER":
                    continue
                space = area.spaces.active
                if space is None or getattr(space, "active_operator", None) is None:
                    continue
                params = space.params
                if params is not None:
                    name = params.filename
                    if name:
                        try:
                            directory = os.fsdecode(params.directory)
                        except Exception:
                            directory = ""
                        if directory:
                            _ensure_icon(os.path.normpath(os.path.join(directory, name)))
                key = (win.as_pointer(), space.as_pointer())
                if key in _DIALOG_SEEN:
                    continue
                _DIALOG_SEEN.add(key)
                if auto and not space.show_region_tool_props:
                    space.show_region_tool_props = True
                    area.tag_redraw()
    except Exception:
        pass
    if len(_DIALOG_SEEN) > 128:
        _DIALOG_SEEN.clear()
    return 0.6


classes = (
    FILEPREVIEW_OT_toggle,
    FILEPREVIEW_PT_settings,
    FILEPREVIEW_PT_dialog,
)


class FILEPREVIEW_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = ADDON_ID

    pane_fraction: bpy.props.FloatProperty(
        name="Pane Width",
        description="Width of the preview pane as a fraction of the File Browser area",
        default=PANE_FRACTION_DEFAULT,
        min=0.10,
        max=0.60,
        subtype="FACTOR",
    )
    direct_images: bpy.props.BoolProperty(
        name="Full Resolution Images",
        description="Show image files at full resolution instead of using the generated thumbnail",
        default=True,
    )
    dialog_preview: bpy.props.BoolProperty(
        name="Preview in File Dialogs",
        description="Show a preview panel in the right sidebar of File > Open / Save dialogs",
        default=True,
    )
    dialog_auto_open: bpy.props.BoolProperty(
        name="Auto Open Sidebar in File Dialogs",
        description="Open the dialog sidebar once so the preview panel is visible",
        default=True,
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "pane_fraction", text=_t("Pane Width"))
        layout.prop(self, "direct_images", text=_t("Full Resolution Images"))
        layout.separator()
        layout.prop(self, "dialog_preview", text=_t("Preview in File Dialogs"))
        row = layout.row()
        row.enabled = self.dialog_preview
        row.prop(self, "dialog_auto_open", text=_t("Auto Open Sidebar in File Dialogs"))


def _menus_append():
    for cls in (bpy.types.FILEBROWSER_MT_view, bpy.types.FILEBROWSER_MT_context_menu):
        try:
            cls.append(_draw_toggle)
        except Exception as exc:
            _log("menu append failed", exc)


def _menus_remove():
    for cls in (bpy.types.FILEBROWSER_MT_view, bpy.types.FILEBROWSER_MT_context_menu):
        try:
            cls.remove(_draw_toggle)
        except Exception:
            pass


def register():
    try:
        bpy.app.translations.register(__name__, TRANSLATIONS)
    except Exception as exc:
        _log("translation register failed", exc)
    _menus_append()
    # Remove stale timers from a previous registration.
    for fn in (_tick, _conclude_split, _dialog_tick):
        try:
            bpy.app.timers.unregister(fn)
        except Exception:
            pass
    _DIALOG_SEEN.clear()
    for cls in classes + (FILEPREVIEW_AddonPreferences,):
        try:
            bpy.utils.register_class(cls)
        except Exception as exc:
            _log("register failed", cls, exc)
    try:
        bpy.app.timers.register(_dialog_tick, first_interval=1.0, persistent=True)
    except Exception as exc:
        _log("dialog timer failed", exc)


def unregister():
    try:
        bpy.app.translations.unregister(__name__)
    except Exception:
        pass
    _menus_remove()
    for fn in (_tick, _conclude_split, _dialog_tick):
        try:
            bpy.app.timers.unregister(fn)
        except Exception:
            pass
    _DIALOG_SEEN.clear()
    _reset()
    _drop_pane_image()
    if STATE.pcoll is not None:
        import bpy.utils.previews as previews
        try:
            previews.remove(STATE.pcoll)
        except Exception:
            pass
        STATE.pcoll = None
    for cls in reversed(classes + (FILEPREVIEW_AddonPreferences,)):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()
