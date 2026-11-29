# Yappuccino dotfiles

Personal Arch Linux desktop theme for niri, DankMaterialShell, Kitty, Bash, GTK, Mako, Fastfetch and VS Code. Paths mirror the home directory. Back up existing settings and merge the components you want. The VS Code settings file contains only the theme preference.

In DMS, select Custom under Theme & Colors and choose `~/.local/share/yappuccino/dms.json`. Select the espresso waves image under Pictures/Wallpapers for the background. Monitor setup and DMS layout remain local.

With `~/.local/bin` on PATH, Mod+D opens DiskScope. It requires Python, GNU du and either PySide6 or PyGObject with GTK 4. Path buttons use Nautilus. The package breakdown uses Arch Linux’s local Pacman database.

Mod+L opens KeyGlow for ASUS keyboard lighting, including editable gradient cycles. Mod+P opens the public profile and contact links. Both popups use GTK 4.

The repository tracks an explicit list of files. To publish additional files, review their contents and add their paths to .gitignore’s allowlist.

The [legacy profile](legacy/README.md) contains the pre-Yappuccino pink desktop.

## Guides

- [Set up Yappuccino](docs/setup.md)
- [Desktop shortcuts and utilities](docs/desktop.md)
- [Troubleshooting](docs/troubleshooting.md)
