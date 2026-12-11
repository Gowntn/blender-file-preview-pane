# SPDX-License-Identifier: GPL-3.0-or-later
"""File Preview Pane for Blender 5.x

Two parts:

* the **left** sidebar of the File Browser gets a *Preview Settings* panel with an
  *Enable Preview* checkbox and a *Preview Size* slider;
* the **right** sidebar gets the *Preview* panel that shows the thumbnail, file
  name and size of the selected file.

Turning the preview off in the left panel hides the right panel.
"""

import os

import bpy
from bpy.types import Panel

# Module name the add-on is registered under. For a Blender extension this is
# ``bl_ext.<repo>.<id>``; for a legacy install it is the folder/file name.
ADDON_ID = __package__ or __name__

IMAGE_EXT = {
    ".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".bmp", ".exr", ".hdr",
    ".psd", ".dds", ".jp2", ".webp", ".gif", ".avif",
}
MOVIE_EXT = {".mp4", ".mov", ".avi", ".mkv", ".webm", ".mpg", ".mpeg", ".flv", ".ogv"}
FONT_EXT = {".ttf", ".otf", ".woff", ".woff2", ".pfb", ".pfm"}
BLEND_EXT = {".blend"}

PREVIEW_SCALE_DEFAULT = 6.0
MAX_CACHED_PREVIEWS = 64

#: UI strings for non-English locales. Keys are ``(context, msgid)`` tuples as
#: documented for ``bpy.app.translations.register``; ``"*"`` matches any context.
TRANSLATIONS = {
    "zh_HANS": {
        ("*", "Preview"): "预览",
        ("*", "Preview Settings"): "预览设置",
        ("*", "Enable Preview"): "启用预览",
        ("*", "No file selected"): "未选择文件",
        ("*", "No preview"): "无预览",
        ("*", "Preview Size"): "预览大小",
        ("*", "Size of the preview thumbnail"): "预览缩略图的显示大小",
        ("*", "Show the preview thumbnail"): "是否显示预览缩略图",
    },
    "zh_HANT": {
        ("*", "Preview"): "預覽",
        ("*", "Preview Settings"): "預覽設定",
        ("*", "Enable Preview"): "啟用預覽",
        ("*", "No file selected"): "未選擇檔案",
        ("*", "No preview"): "無預覽",
        ("*", "Preview Size"): "預覽大小",
        ("*", "Size of the preview thumbnail"): "預覽縮圖的顯示大小",
        ("*", "Show the preview thumbnail"): "是否顯示預覽縮圖",
    },
}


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


def _preview_enabled():
    prefs = _prefs()
    return bool(getattr(prefs, "enabled", True)) if prefs else True


def _preview_scale():
    prefs = _prefs()
    value = getattr(prefs, "preview_scale", PREVIEW_SCALE_DEFAULT) if prefs else PREVIEW_SCALE_DEFAULT
    try:
        return min(max(float(value), 2.0), 16.0)
    except Exception:
        return PREVIEW_SCALE_DEFAULT


def _redraw_file_browsers():
    """Redraw every File Browser area so both panels react to a setting change."""
    try:
        for win in bpy.context.window_manager.windows:
            if win.screen is None:
                continue
            for area in win.screen.areas:
                if area.type == "FILE_BROWSER":
                    area.tag_redraw()
        for win in bpy.context.window_manager.windows:
            win.tag_redraw()
    except Exception:
        pass


def _on_setting_update(_self, _context):
    _redraw_file_browsers()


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


class _Cache:
    collection = None
    icons = {}


CACHE = _Cache()


def _collection():
    if CACHE.collection is None:
        import bpy.utils.previews as previews
        CACHE.collection = previews.new()
    return CACHE.collection


def _preview_key(path):
    try:
        mtime = os.path.getmtime(path)
    except OSError:
        mtime = 0.0
    return "%s|%.3f" % (path, mtime)


def _prune(collection):
    try:
        keys = list(collection.keys())
    except Exception:
        return
    while len(keys) > MAX_CACHED_PREVIEWS:
        key = keys.pop(0)
        try:
            del collection[key]
        except Exception:
            pass


def _icon_for(path, kind):
    """Preview icon id for ``path`` (Blender's own thumbnail generator)."""
    key = _preview_key(path)
    icon = CACHE.icons.get(key)
    if icon:
        return icon
    try:
        collection = _collection()
        try:
            preview = collection[key]
        except KeyError:
            preview = collection.load(key, path, kind)
        icon = preview.icon_id
    except Exception as exc:
        _log("preview failed", exc)
        return 0
    if icon:
        if len(CACHE.icons) > MAX_CACHED_PREVIEWS * 2:
            CACHE.icons.clear()
        CACHE.icons[key] = icon
        _prune(collection)
    return icon


class FILEPREVIEW_PT_settings(Panel):
    """Left sidebar: settings only."""

    bl_idname = "FILEPREVIEW_PT_settings"
    bl_label = "Preview Settings"
    bl_space_type = "FILE_BROWSER"
    bl_region_type = "TOOLS"
    bl_category = "Bookmarks"

    @classmethod
    def poll(cls, context):
        space = getattr(context, "space_data", None)
        return space is not None and getattr(space, "type", None) == "FILE_BROWSER"

    def draw(self, context):
        layout = self.layout
        prefs = _prefs()
        if prefs is None:
            layout.label(text=_t("Enable Preview"), icon="INFO")
            return
        layout.prop(prefs, "enabled", text=_t("Enable Preview"))
        row = layout.row()
        row.enabled = prefs.enabled
        row.prop(prefs, "preview_scale", text=_t("Preview Size"))


class FILEPREVIEW_PT_preview(Panel):
    """Right sidebar: the preview image itself."""

    bl_idname = "FILEPREVIEW_PT_preview"
    bl_label = "Preview"
    bl_space_type = "FILE_BROWSER"
    bl_region_type = "TOOL_PROPS"

    @classmethod
    def poll(cls, context):
        if not _preview_enabled():
            return False
        space = getattr(context, "space_data", None)
        if space is None or getattr(space, "type", None) != "FILE_BROWSER":
            return False
        return getattr(space, "params", None) is not None

    def draw(self, context):
        layout = self.layout
        entry = getattr(context, "active_file", None)
        if entry is None:
            layout.label(text=_t("No file selected"), icon="INFO")
            return

        path = _file_path(context.space_data, entry)
        kind = _file_kind(path) if path else None
        icon = _icon_for(path, kind) if (path and kind) else 0
        if not icon:
            icon = getattr(entry, "preview_icon_id", 0)

        if icon:
            layout.template_icon(icon_value=icon, scale=_preview_scale())
        else:
            layout.label(text=_t("No preview"), icon="INFO")

        layout.label(text=entry.name)
        if path:
            try:
                size = os.path.getsize(path)
            except OSError:
                size = None
            if size is not None:
                layout.label(text="%.1f KB" % (size / 1024.0), icon="FILE")


class FILEPREVIEW_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = ADDON_ID

    enabled: bpy.props.BoolProperty(
        name="Enable Preview",
        description="Show the preview thumbnail",
        default=True,
        update=_on_setting_update,
    )
    preview_scale: bpy.props.FloatProperty(
        name="Preview Size",
        description="Size of the preview thumbnail",
        default=PREVIEW_SCALE_DEFAULT,
        min=2.0,
        max=16.0,
        update=_on_setting_update,
    )

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "enabled", text=_t("Enable Preview"))
        row = layout.row()
        row.enabled = self.enabled
        row.prop(self, "preview_scale", text=_t("Preview Size"))


#: Built-in sidebar panels, in the order Blender registers them. They are
#: re-registered after our settings panel so it sits at the top of the sidebar.
_SIDEBAR_BUILTINS = (
    "FILEBROWSER_PT_bookmarks_favorites",
    "FILEBROWSER_PT_bookmarks_system",
    "FILEBROWSER_PT_bookmarks_volumes",
    "FILEBROWSER_PT_bookmarks_recents",
)

_DIALOG_SEEN = set()


def _register_settings_first():
    """Put the settings panel above the built-in bookmark panels.

    Panels of this region are listed in registration order and ``bl_order`` has
    no effect there, so the built-ins are re-registered after ours.
    """
    builtins = [getattr(bpy.types, name) for name in _SIDEBAR_BUILTINS
                if hasattr(bpy.types, name)]
    for cls in builtins:
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass
    try:
        bpy.utils.register_class(FILEPREVIEW_PT_settings)
    except Exception as exc:
        _log("register failed", exc)
    for cls in builtins:
        try:
            bpy.utils.register_class(cls)
        except Exception:
            pass


def _dialog_tick():
    """Open the right sidebar once per dialog so the preview panel is visible."""
    try:
        if not _preview_enabled():
            return 0.6
        for win in bpy.context.window_manager.windows:
            if win.screen is None:
                continue
            for area in win.screen.areas:
                if area.type != "FILE_BROWSER":
                    continue
                space = area.spaces.active
                if space is None or getattr(space, "active_operator", None) is None:
                    continue
                key = (win.as_pointer(), space.as_pointer())
                if key in _DIALOG_SEEN:
                    continue
                _DIALOG_SEEN.add(key)
                if not space.show_region_tool_props:
                    space.show_region_tool_props = True
                    area.tag_redraw()
    except Exception:
        pass
    if len(_DIALOG_SEEN) > 64:
        _DIALOG_SEEN.clear()
    return 0.6


def register():
    try:
        bpy.app.translations.register(__name__, TRANSLATIONS)
    except Exception as exc:
        _log("translation register failed", exc)
    _register_settings_first()
    for cls in (FILEPREVIEW_PT_preview, FILEPREVIEW_AddonPreferences):
        try:
            bpy.utils.register_class(cls)
        except Exception as exc:
            _log("register failed", exc)
    _DIALOG_SEEN.clear()
    try:
        bpy.app.timers.unregister(_dialog_tick)
    except Exception:
        pass
    try:
        bpy.app.timers.register(_dialog_tick, first_interval=1.0, persistent=True)
    except Exception as exc:
        _log("dialog timer failed", exc)


def unregister():
    try:
        bpy.app.translations.unregister(__name__)
    except Exception:
        pass
    try:
        bpy.app.timers.unregister(_dialog_tick)
    except Exception:
        pass
    _DIALOG_SEEN.clear()
    CACHE.icons.clear()
    if CACHE.collection is not None:
        import bpy.utils.previews as previews
        try:
            previews.remove(CACHE.collection)
        except Exception:
            pass
        CACHE.collection = None
    for cls in (FILEPREVIEW_AddonPreferences, FILEPREVIEW_PT_preview,
                FILEPREVIEW_PT_settings):
        try:
            bpy.utils.unregister_class(cls)
        except Exception:
            pass


if __name__ == "__main__":
    register()
