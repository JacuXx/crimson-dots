# Crimson Dots

**A black and red desktop for Hyprland + Caelestia.** A vertical bar, soft gradients, crimson accents and anime details.

[![Crimson Dots animated desktop and vertical bar](docs/demos/desktop-preview.gif)](docs/demos/desktop.mp4)

[Desktop video](docs/demos/desktop.mp4) · [Windows and workspaces](docs/demos/workflow.mp4) · [Dashboard, launcher and menus](docs/demos/panels.mp4)

These are recordings of the running desktop, with a custom wallpaper and staged windows. The installer ships an original abstract black and red wallpaper; use `--wallpaper` to choose your own image. The anime backdrop shown in the demos is not bundled as an installer asset.

<details>
<summary>Dashboard, app launcher, notification panel and session menu</summary>

[![Dashboard, launcher, notification sidebar and animated session menu](docs/demos/panels-preview.gif)](docs/demos/panels.mp4)

[Watch the full panel tour](docs/demos/panels.mp4)

Notifications and media titles are hidden for this recording. The launcher is filtered to Kitty. These recording-only filters are not part of the installed theme.

</details>

<details>
<summary>Windows, workspaces and theme selection</summary>

[![Workspaces, windows, theme selection and session menu](docs/demos/workflow-preview.gif)](docs/demos/workflow.mp4)

[Watch the full workflow video](docs/demos/workflow.mp4)

</details>

## Features

- Vertical bar with a compact active application label.
- Panels with charcoal-to-dark-red gradients and crimson borders.
- `✦`, `◇` and `·` workspace indicators, a larger star and up to three application icons per workspace.
- A 12-hour clock with a calendar icon, directly above the audio, network and battery indicators.
- Dark status capsule with a subtle red border.
- Dashboard, application launcher, notification sidebar and session menu.
- Animated transparent Horikita chibi in the session menu.
- Monochrome anime logo and an original abstract wallpaper.
- Theme and wallpaper pickers, region screenshots and hide/restore window shortcuts.
- Optional native wallpaper animation: gentle movement, a red pulse and floating embers.
- Optional XCursor Pro Red cursor, including XCursor and Hyprcursor variants.
- Installer with dry runs, backups, rollback on failure and an uninstaller.

This is a customization of [Caelestia Shell](https://github.com/caelestia-dots/shell), maintained independently of Caelestia. It runs on your existing EndeavourOS or Arch installation.

## Compatibility

Prepared for Arch Linux and EndeavourOS with Hyprland. Reference environment:

| Component | Reference version |
| --- | --- |
| Hyprland | 0.57.2, Lua configuration |
| Caelestia Shell | 2.5.0 |
| Caelestia CLI | 1.1.3 |
| Quickshell | 0.3.2, Git build |
| Qt Shader Tools | 6.12 |
| Python | 3.12 or later |

The installer checks patches against your installed Caelestia source **before changing files**. If an update changes the relevant shell code, installation stops rather than applying an incompatible patch. Other GPU configurations and future Hyprland releases have not all been tested.

## Installation

Download this repository using **Code → Download ZIP**, or clone it:

```sh
git clone https://github.com/JacuXx/crimson-dots.git
cd crimson-dots
```

Install the dependencies from the Arch repositories:

```sh
sudo pacman -S --needed hyprland kitty wofi thunar libnotify pavucontrol \
  qt6-shadertools patch fontconfig wireplumber xorg-xwayland \
  xdg-desktop-portal-hyprland hyprpolkitagent
```

Install Caelestia using your preferred AUR helper, after reviewing its PKGBUILDs:

```sh
yay -S --needed caelestia-shell caelestia-cli
```

Preview the installation first. Run the installer as your regular user:

```sh
./install.sh --dry-run
```

### Keep your Hyprland configuration

```sh
./install.sh
```

The default `overlay` mode preserves your main Lua file and adds a marked integration block. It replaces the Caelestia configuration used by the theme and backs up the previous files. The shortcuts listed below take the theme's bindings. Legacy `hyprland.conf` configurations are not merged or migrated.

### Use the complete profile

```sh
./install.sh --mode full --keyboard-layout us
```

This mode backs up and replaces `hyprland.lua` with the repository's profile. Monitor detection and scaling are automatic. Use `es` for a Spanish keyboard or specify another layout.

After installation, **log out and log back in to Hyprland**. The first startup applies the wallpaper and palette. Installation leaves your running compositor, applications and GSettings alone. If your own configuration starts another bar, disable that startup entry to avoid overlapping bars.

### Optional red cursor

```sh
./install.sh --cursor
```

This option requires `hyprcursor` and an Internet connection. It downloads the original XCursor Pro Red resources and their Hyprcursor adaptation, pinned to a version/commit and verified with SHA-256. It builds and installs the cursor for your user without running downloaded scripts or using `sudo`. Cursor files are not redistributed in this repository.

If GTK applications retain a cursor preference, update it after logging in:

```sh
gsettings set org.gnome.desktop.interface cursor-theme 'XCursor-Pro-Red'
gsettings set org.gnome.desktop.interface cursor-size 24
```

These GTK preferences are managed separately; the uninstaller leaves GSettings unchanged.

### Use your own wallpaper

```sh
./install.sh --wallpaper "$HOME/Pictures/my-wallpaper.png"
```

PNG, JPEG and WebP images are supported. The image is copied into your user data directory, outside the repository. The anime wallpaper shown in the demos is not included as a standalone asset because its authorship has not been documented. The bundled abstract wallpaper is in `assets/wallpapers/`.

## Optional animated wallpaper

```sh
./install.sh --animated-wallpaper
```

Animate your chosen image with gentle movement, a pulse in red areas and subtle embers. This works with the bundled abstract wallpaper or your own image. The original image is preserved, and no video player is needed.

Press **Super + Shift + W** to enable or pause the effect without restarting the shell. It updates at approximately 30 frames per second and pauses when the monitor is off or a maximized/fullscreen window occupies that monitor.

Settings are stored in `$XDG_CONFIG_HOME/caelestia/minimal/wallpaper-motion.json`, falling back to `~/.config/caelestia/minimal/wallpaper-motion.json`. `strength` accepts values from `0` to `1`; `particles: false` disables embers. You can also control the effect from a terminal:

```sh
python3 "${XDG_CONFIG_HOME:-$HOME/.config}/caelestia/minimal/wallpaper_motion.py" on
python3 "${XDG_CONFIG_HOME:-$HOME/.config}/caelestia/minimal/wallpaper_motion.py" off
```

Without `--animated-wallpaper`, the effect starts disabled until you enable it with the shortcut. The animation uses native Qt/Quickshell rendering, and the shaders are included as source code.

## Keyboard shortcuts

`Super` is the Windows or Command key, depending on your keyboard.

| Shortcut | Action |
| --- | --- |
| Super + R | App launcher |
| Super + T | Theme picker |
| Super + W | Wallpaper picker |
| Super + Shift + W | Enable or pause wallpaper animation |
| Super + D | Dashboard |
| Super + N | Notification sidebar |
| Super + Shift + M | Session menu |
| Super + L | Lock screen |
| Super + Shift + S | Region screenshot |
| Super + M | Hide the active window |
| Super + Shift + U | Restore the last hidden window |

The **complete** profile also binds Super + Enter/Q to Kitty, Super + E to Thunar, Super + C to close a window, Super + V to toggle floating, Super + 1…0 to switch workspaces and Super + Shift + 1…0 to move windows. Hiding uses a Hyprland special workspace and keeps the application running.

## Customize the appearance

- **Super + T → Negro y rojo - Carmesí** reapplies the crimson profile.
- Other choices include Monocromo, wallpaper-derived colors, Catppuccin, Tokyo Night and Rosé Pine.
- `config/caelestia/shell.json` controls the bar, clock, transparency and fonts.
- `config/caelestia/minimal/crimson_theme.py` contains the palette.
- `assets/shaders/crimson-surface.frag` defines the surface gradient.
- `assets/shaders/wallpaper-motion.frag` and the wallpaper patch implement the optional animation.
- `assets/wallpapers/crimson.svg` is the editable default wallpaper.
- The star uses a small font derived from DejaVu, with its license preserved.

The custom pickers currently use Spanish labels, as shown in the demos. Caelestia's own panels follow your session language. Theme fonts do not change browser/editor zoom, and application locale and weather location remain local settings.

## Uninstall and restore

```sh
./uninstall.sh --dry-run
./uninstall.sh
```

This restores the most recent active backup. To choose a specific backup:

```sh
./uninstall.sh --backup BACKUP_ID
```

Backups are stored in `$XDG_STATE_HOME/crimson-dots/backups`, falling back to `~/.local/state/crimson-dots/backups`. Before restoring, the uninstaller saves another copy of the current files in `uninstall-snapshots` so subsequent edits can be recovered. Log back in after restoring.

Keep your backups while you want the option to restore the previous setup.

## Privacy

The repository excludes private account data, machine hostnames, credentials, terminal history, Wi-Fi connections, window state, logs and backups from the original machine. Paths are resolved through `HOME` and XDG variables. The recordings use staged workspaces and terminal content, with notifications and personal media details hidden.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 scripts/check_privacy.py
```

This is a static check and should be supplemented by reviewing any files you add. Installer backups stay local and can contain personal configuration; keep them out of your repository. See [docs/PRIVACY.md](docs/PRIVACY.md).

## Development and tests

An optional GitHub Actions template is provided in [docs/github-actions.yml](docs/github-actions.yml). To enable it in your fork, place it at `.github/workflows/check.yml` using credentials with workflow permissions. Local tests do not require those permissions.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Tests use temporary directories and mocked commands. They cover installation, restoration, paths with spaces, symbolic links, overlay mode and rollback on failure. They do not modify a live desktop session.

To use another shell source directory:

```sh
./install.sh --shell-source /path/to/caelestia
```

`--skip-checks` prepares files without checking installed apps or validating Hyprland. Patch application and `qsb` compilation still run. This is intended for testing or review outside a desktop session; it does not ensure runtime dependencies are available.

## Publish your own copy

Create an empty repository and run these commands from a fresh copy of this folder:

```sh
git init -b main
git add .
git commit -m "Initial Crimson Dots release"
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

Review the contents before committing. Configure your own Git identity and remote URL when publishing a fork.

## Credits and licenses

- [Hyprland](https://github.com/hyprwm/Hyprland): compositor.
- [Caelestia Shell](https://github.com/caelestia-dots/shell) and [CLI](https://github.com/caelestia-dots/cli): desktop shell and controls.
- [Quickshell](https://quickshell.org/): shell framework.
- [XCursor Pro](https://github.com/ful1e5/XCursor-pro) and its [Hyprcursor adaptation](https://github.com/0xk1f0/XCursor-Pro-Hyprcursor): optional cursor.
- [DejaVu Fonts](https://dejavu-fonts.github.io/): symbol font.

Code, configuration and patches are licensed under GPL-3.0; [LICENSE](LICENSE) is preserved, including the license of the shell from which the patches derive. The font retains its license in [licenses/DejaVu.txt](licenses/DejaVu.txt). The anime artwork was prepared with AI assistance and is documented in [docs/ARTWORK.md](docs/ARTWORK.md). The code license does not grant rights to third-party characters or trademarks.
