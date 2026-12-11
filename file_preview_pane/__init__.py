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
        ("*", "No File Browser area found"): "找不到文件浏览器区域",
        ("*", "Could not split the area"): "无法切分区域",
        ("*", "Show or hide the file preview pane next to the File Browser"):
            "在文件浏览器旁边显示或隐藏文件预览面板",
        ("*", "Pane Width"): "面板宽度",
        ("*", "Width of the preview pane as a fraction of the File Browser area"):
            "预览面板宽度占文件浏览器区域的比例",
        ("*", "Full Resolution Images"): "图片按原图显示",
        ("*", "Show image files at full resolution instead of using the generated thumbnail"):
            "图片以原分辨率显示，而不是使用生成的缩略图",
    },
    "zh_HANT": {
        ("*", "Preview Pane"): "預覽面板",
        ("*", "Preview"): "預覽",
        ("*", "Show Preview Pane"): "顯示預覽面板",
        ("*", "Hide Preview Pane"): "隱藏預覽面板",
        ("*", "No file selected"): "未選擇檔案",
        ("*", "No File Browser area found"): "找不到檔案瀏覽器區域",
        ("*", "Could not split the area"): "無法切分區域",
        ("*", "Show or hide the file preview pane next to the File Browser"):
            "在檔案瀏覽器旁顯示或隱藏檔案預覽面板",
        ("*", "Pane Width"): "面板寬度",
        ("*", "Width of the preview pane as a fraction of the File Browser area"):
            "預覽面板寬度佔檔案瀏覽器區域的比例",
        ("*", "Full Resolution Images"): "圖片按原圖顯示",
        ("*", "Show image files at full resolution instead of using the generated thumbnail"):
            "圖片以原解析度顯示，而非使用產生的縮圖",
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
        with bpy.context.temp_override(window=win, area=area, region=region):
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
    # What the pane draws (the pane itself never shows an Image datablock).
    preview_image = None
    preview_texture = None
    preview_name = None
    preview_size = None
    draw_handle = None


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
    STATE.preview_image = None
    STATE.preview_texture = None
    STATE.preview_name = None
    STATE.preview_size = None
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


def _pane_texture():
    """GPU texture for the current preview image (cached until it changes)."""
    img = STATE.preview_image
    if img is None:
        return None
    if STATE.preview_texture is not None:
        return STATE.preview_texture
    try:
        import gpu
        texture = gpu.texture.from_image(img)
    except Exception as exc:
        _log("texture failed", exc)
        return None
    STATE.preview_texture = texture
    return texture


def _fit_text(text, font_id, max_width):
    try:
        import blf
        if blf.dimensions(font_id, text)[0] <= max_width:
            return text
        while len(text) > 4 and blf.dimensions(font_id, text + "…")[0] > max_width:
            text = text[:-1]
        return text + "…"
    except Exception:
        return text


def _draw_pane():
    """Draw the preview ourselves; the pane area never shows an Image datablock."""
    area = getattr(bpy.context, "area", None)
    if not STATE.enabled or area is None or area.as_pointer() != STATE.pane:
        return
    region = getattr(bpy.context, "region", None)
    if region is None or getattr(region, "type", None) != "WINDOW":
        return
    try:
        import blf
        import gpu
        from gpu_extras.batch import batch_for_shader
        from gpu_extras.presets import draw_texture_2d
    except Exception:
        return
    try:
        width = float(region.width)
        height = float(region.height)
        ui = bpy.context.preferences.system.ui_scale
        pad = 10.0 * ui
        font_id = 0
        text_size = max(9, int(12 * ui))
        line_h = text_size + 6.0 * ui

        shader = gpu.shader.from_builtin("UNIFORM_COLOR")
        gpu.state.blend_set("ALPHA")

        def fill(x, y, w, h, color):
            batch = batch_for_shader(
                shader, "TRI_FAN",
                {"pos": [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]})
            shader.bind()
            shader.uniform_float("color", color)
            batch.draw(shader)

        fill(0.0, 0.0, width, height, (0.11, 0.11, 0.12, 1.0))

        name = STATE.preview_name
        size = STATE.preview_size
        texture = _pane_texture()
        bottom = pad + (line_h * 2.0 if name else line_h)

        if texture is not None and STATE.preview_image is not None:
            img_w, img_h = STATE.preview_image.size
            avail_w = width - 2.0 * pad
            avail_h = height - bottom - pad
            if img_w > 0 and img_h > 0 and avail_w > 1.0 and avail_h > 1.0:
                factor = min(avail_w / float(img_w), avail_h / float(img_h))
                draw_w = img_w * factor
                draw_h = img_h * factor
                x = pad + (avail_w - draw_w) * 0.5
                y = bottom + (avail_h - draw_h) * 0.5
                draw_texture_2d(texture, (x, y), draw_w, draw_h)
        elif name is None:
            blf.size(font_id, text_size)
            blf.color(font_id, 0.62, 0.62, 0.65, 1.0)
            label = _t("No file selected")
            text_w = blf.dimensions(font_id, label)[0]
            blf.position(font_id, max(pad, (width - text_w) * 0.5), height * 0.5, 0)
            blf.draw(font_id, label)

        if name:
            blf.size(font_id, text_size)
            blf.color(font_id, 0.90, 0.90, 0.92, 1.0)
            blf.position(font_id, pad, pad + line_h, 0)
            blf.draw(font_id, _fit_text(name, font_id, width - 2.0 * pad))
            if size is not None:
                blf.color(font_id, 0.62, 0.62, 0.65, 1.0)
                blf.position(font_id, pad, pad, 0)
                blf.draw(font_id, "%.1f KB" % (size / 1024.0))

        gpu.state.blend_set("NONE")
    except Exception as exc:
        _log("draw failed", exc)


def _apply_preview(win, pane, path, ftype):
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
    STATE.preview_image = img
    STATE.preview_texture = None
    STATE.preview_name = os.path.basename(path) if path else None
    try:
        STATE.preview_size = os.path.getsize(path)
    except OSError:
        STATE.preview_size = None
    pane.tag_redraw()
    return True


def _clear_pane(win, pane):
    _drop_loaded_image()
    STATE.preview_image = None
    STATE.preview_texture = None
    STATE.preview_name = None
    STATE.preview_size = None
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
        if STATE.preview_image is None and path and ftype:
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
    # The pane is only a host area; everything inside is drawn by this add-on.
    for attr, value in (("show_region_header", False),
                        ("show_region_toolbar", False),
                        ("show_region_ui", False),
                        ("show_gizmo", False),
                        ("show_gizmo_navigate", False),
                        ("image", None)):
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
                    with bpy.context.temp_override(window=win,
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
            with bpy.context.temp_override(window=win, area=area, region=region):
                bpy.ops.screen.area_split(direction="VERTICAL", factor=factor)
        except Exception as exc:
            self.report({"WARNING"}, _t("Could not split the area") + ": %s" % exc)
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
        enabled = (STATE.enabled and context.window is not None
                   and STATE.window == context.window.as_pointer())
        layout.operator("file_preview_pane.toggle",
                        text=_t("Hide Preview Pane") if enabled else _t("Show Preview Pane"),
                        icon="IMAGE_DATA")


classes = (
    FILEPREVIEW_OT_toggle,
    FILEPREVIEW_PT_settings,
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
    def draw(self, context):
        layout = self.layout
        layout.prop(self, "pane_fraction", text=_t("Pane Width"))
        layout.prop(self, "direct_images", text=_t("Full Resolution Images"))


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


def _add_draw_handler():
    if STATE.draw_handle is not None:
        return
    try:
        STATE.draw_handle = bpy.types.SpaceImageEditor.draw_handler_add(
            _draw_pane, (), "WINDOW", "POST_PIXEL")
    except Exception as exc:
        _log("draw handler add failed", exc)


def _remove_draw_handler():
    handle = STATE.draw_handle
    STATE.draw_handle = None
    if handle is None:
        return
    try:
        bpy.types.SpaceImageEditor.draw_handler_remove(handle, "WINDOW")
    except Exception:
        pass


def register():
    try:
        bpy.app.translations.register(__name__, TRANSLATIONS)
    except Exception as exc:
        _log("translation register failed", exc)
    _add_draw_handler()
    _menus_append()
    # Remove stale timers from a previous registration.
    for fn in (_tick, _conclude_split):
        try:
            bpy.app.timers.unregister(fn)
        except Exception:
            pass
    for cls in classes + (FILEPREVIEW_AddonPreferences,):
        try:
            bpy.utils.register_class(cls)
        except Exception as exc:
            _log("register failed", cls, exc)


def unregister():
    try:
        bpy.app.translations.unregister(__name__)
    except Exception:
        pass
    _remove_draw_handler()
    _menus_remove()
    for fn in (_tick, _conclude_split):
        try:
            bpy.app.timers.unregister(fn)
        except Exception:
            pass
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
