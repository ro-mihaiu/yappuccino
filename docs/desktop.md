# Desktop shortcuts

| Shortcut | Opens | What you can do |
| --- | --- | --- |
| Mod+D | DiskScope | Find storage usage and open contributing directories |
| Mod+L | KeyGlow | Choose keyboard colors, effects and speed |
| Mod+P | Profile links | Open a social profile, portfolio or email draft |

Mod is normally the Super/Windows key in this desktop session. The popups open near the top right. Drag their headings to move them.

## Explore storage with DiskScope

Wait for the background scan, then search for an application or expand its row. In the GTK interface, click a path to open it in Nautilus. In the Qt interface, double-click the path. Expand **Packages** to see Pacman’s installed sizes. Package paths lead to local package metadata.

Each bar uses a fixed **100 GiB** scale. A 59 GiB entry fills 59 percent. Larger entries retain their numerical size even when the bar is full. System and Home cards show usage as a percentage of their respective filesystems.

Click the GTK footer to sort by size or name, or to show entries below 10 MiB. Qt puts these controls above the list. Use refresh to rescan after files change.

## Animate a keyboard palette

Open KeyGlow, choose **Yappuccino**, select **Gradient cycle**, choose a speed and click **Apply to keyboard**. Approve the system prompt if asked. The whole keyboard blends between colors in order. Click a swatch to edit it or **+** to add one, up to seven. Apply again after editing.

Closing the panel during a gradient keeps the animation running. Open it again and apply **Solid** to stop the cycle. Solid uses the first swatch. **RGB cycle** uses the firmware’s own colors. The custom gradient runs in KeyGlow for the current session.

## Change the profile menu

Edit the `LINKS` list in [profile-links](../.local/bin/profile-links). Each entry contains the service name, visible account and destination. The email entry uses a mailto link and opens the default mail application.
