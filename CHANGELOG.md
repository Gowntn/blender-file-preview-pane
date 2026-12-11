# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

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
