# Set up Yappuccino

These files target an existing Arch Linux desktop with niri and DankMaterialShell (DMS). Run the commands from the repository root as your desktop user. Repository paths mirror your home directory. The older pink desktop has its own [legacy profile](../legacy/README.md).

## Install the theme and utilities

The following commands create missing directories and copy new files. Existing files are skipped. On an existing installation, compare the skipped files with your copies before merging updates.

```bash
mkdir -p ~/.local/{bin,share/yappuccino,share/applications} ~/Pictures/Wallpapers
cp -an .local/share/yappuccino/. ~/.local/share/yappuccino/
cp -an .local/bin/. ~/.local/bin/
cp -an .local/share/applications/diskscope.desktop ~/.local/share/applications/
cp -an Pictures/Wallpapers/yappuccino-espresso-waves.png ~/Pictures/Wallpapers/
```

In DMS **Settings → Theme & Colors**, choose **Custom** and select `~/.local/share/yappuccino/dms.json`. Open the wallpaper picker and select the espresso waves image from Pictures/Wallpapers.

## Match the desktop transparency

Kitty’s included palette uses 60% background opacity. In DMS settings, use 60% opacity for popups, floating windows, the top bar background and its widget backgrounds. To reproduce these values in `~/.config/DankMaterialShell/settings.json`, set `popupTransparency` and `floatingWindowTransparency` to `0.6`. Within the existing top bar entry in `barConfigs`, set `transparency` and `widgetTransparency` to `0.6`. Keep the rest of the entry, including its widgets and layout.

## Connect niri

Back up your active configuration before editing it:

```bash
cp -a ~/.config/niri/config.kdl ~/.config/niri/config.kdl.backup-"$(date +%Y%m%d-%H%M%S)"
```

Compare your config with the [exported niri config](../.config/niri/config.kdl). Merge the Yappuccino include, the three utility bindings and their floating window rules. Keep the include path relative to your config file. Check any included DMS bindings for existing assignments to Mod+D, Mod+L and Mod+P. The exported launch commands expect the compositor to have `~/.local/bin` on its PATH. An absolute launcher path in your personal config also works.

Run `niri validate` after merging. Open the three utilities using the [shortcut guide](desktop.md).

## Add application colors

Merge the Kitty include from the [Kitty config](../.config/kitty/kitty.conf). For GTK, review the color definitions in the repository’s GTK 3 and GTK 4 directories before merging them with existing styles. For VS Code, copy the local theme from `.vscode/extensions/` into your user extensions directory, reload the editor and choose **Yappuccino** under **Color Theme**.
