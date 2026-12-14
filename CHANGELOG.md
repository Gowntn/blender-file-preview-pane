# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [2.3.3] - 2026-12-14

### Changed

- The file size under the preview now uses the same units as Blender's file
  browser (KiB/MiB on Windows, KB/MB on Linux and macOS) instead of always
  showing KB.

## [2.3.2] - 2026-12-14

### Removed

- The timer that opened the right sidebar automatically in file dialogs, as
  requested during review. The add-on no longer opens any panel: the right
  sidebar is shown only when the user opens it.

## [2.3.1] - 2026-12-11

### Added

- Automated release pipeline (`.github/workflows/release.yml`): bumping the
  version in `blender_manifest.toml` and pushing builds the extension zip and
  publishes a GitHub release with the matching changelog section.

## [2.3.0] - 2026-12-11

### Changed

- Split the panel in two: **Preview Settings** (left sidebar, *Enable Preview* and
  *Preview Size* only) and **Preview** (right sidebar, the thumbnail, file name and
  size).
- Turning the preview off in the left panel removes the right panel, and the
  dialog no longer opens the right sidebar when the preview is disabled.

## [2.2.0] - 2026-12-11

### Changed

- The preview panel moved to the **left sidebar of the File Browser** — the same
  place as *Bookmarks*, *System*, *Volumes* and *Recent* — instead of the right
  options sidebar of the dialogs.
- It is pinned to the **top** of that sidebar: the built-in bookmark panels are
  re-registered after it, because this region lists panels in registration order
  and ignores `bl_order`.
- Removed the auto-opening of the right options sidebar; the add-on no longer
  touches it at all.

## [2.1.0] - 2026-12-11

### Added

- The panel now carries its own settings at the top: an **Enable Preview**
  checkbox and a **Preview Size** slider.
- The add-on preferences gained the matching **Enable Preview** switch. Both
  places edit the same properties, so they always stay in sync.
- Turning the preview off keeps the two controls visible but hides the preview
  content and stops the dialog from opening the sidebar.

## [2.0.0] - 2026-12-11

### Changed

- **Back to a pure UI panel.** The movable split pane (which had to host an Image
  Editor area) is gone; the preview is once again a panel that draws the
  thumbnail, file name and file size.
- The panel appears in the right sidebar of Open/Save dialogs (opened
  automatically once per dialog) and at the bottom of the sidebar of a standalone
  File Browser.

### Removed

- Split-area machinery, the custom GPU drawing, the toggle operator and its menu
  entries. Nothing in the add-on touches editor types any more.

## [1.3.0] - 2026-12-11

### Changed

- The pane no longer hosts an Image Editor with an assigned image. It is now a
  plain area that the add-on draws itself (thumbnail, file name, file size), so
  no editor toolbar, gizmos, zoom or paint tools appear, and editing an image can
  no longer stop live updates.

### Fixed

- Switching files could stop updating the pane after a paint stroke was made on
  the preview image.

## [1.2.0] - 2026-12-11

### Changed

- The preview pane now works inside the modal **File → Open / Save** dialogs,
  so there is a single preview surface everywhere. The separate sidebar preview
  panel (and its two settings) was removed.

### Fixed

- The pane opened from the dialog's sidebar button stayed empty: the selected
  file could not be read from a temporary window, because the context override
  passed the temporary screen.

## [1.1.0] - 2026-12-11

### Added

- Bilingual interface: English, Simplified Chinese (简体中文) and Traditional
  Chinese (繁體中文), following Blender's *Interface → Translation → Language*
  setting. Covered strings: menus, panels, preferences and status messages.

## [1.0.0] - 2026-12-11

### Added

- Preview pane for the standalone File Browser: splits the area, shows the
  selected file's preview, remembers its width and can be toggled from the
  View menu, the context menu and the File Browser sidebar.
- Preview panel in the right sidebar of the modal Open/Save dialogs, with an
  option to expand the sidebar automatically.
- Full-resolution previews for image files; `.blend`, font and movie previews
  through Blender's own thumbnail generator.
- Preferences: pane width, full-resolution images, dialog preview, auto-open
  dialog sidebar.
- Adopting an existing pane from a saved window layout instead of splitting
  again.
