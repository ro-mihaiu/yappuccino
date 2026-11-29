# Troubleshooting Yappuccino

## The wallpaper is a solid color

Check that DMS points to the image in Pictures/Wallpapers. In niri, the workspace layout needs `background-color "transparent"` so the wallpaper can show through. Check included layout files for an override and run `niri validate`. To reselect the wallpaper in the active graphical session:

```bash
dms ipc call wallpaper set "$HOME/Pictures/Wallpapers/yappuccino-espresso-waves.png"
```

If the bar has reverted to purple, reselect the custom DMS theme described in [setup](setup.md).

## A shortcut does nothing

Run the matching launcher from a terminal inside your desktop session to see its error:

```bash
~/.local/bin/diskscope
# Or run ~/.local/bin/keyglow or ~/.local/bin/profile-links
```

If the launcher works directly, check the compositor’s PATH, conflicting bindings and the output of `niri validate`. DiskScope selects Qt when PySide6 is installed, otherwise it uses GTK 4. KeyGlow and Profile links use Python with GTK 4 through PyGObject.

## The keyboard stays one color

Select **Gradient cycle** and click **Apply to keyboard**. Try **Fast** and the green–red preset to make transitions easy to see. Check the status line after authorizing the write. KeyGlow targets the ASUS keyboard interface at `/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode`. A missing interface requires a different hardware backend. The gradient changes the whole keyboard over time.
