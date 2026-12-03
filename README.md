# k-os

Full K-OS rebranding kit and custom Dracula purple-and-green theme for Omarchy Linux.

[![Arch Linux](https://img.shields.io/badge/Arch%20Linux-Omarchy-bd93f9?style=flat-square&logo=archlinux&logoColor=white)](https://omarchy.org/)
[![Bash and Python](https://img.shields.io/badge/Bash%20%2B%20Python-Scripts-50fa7b?style=flat-square&logo=gnubash&logoColor=282a36)](#project-layout)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-bd93f9?style=flat-square)](https://github.com/jukefr/k-os/blob/main/LICENSE)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Support-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white)](https://ko-fi.com/cmoswipe)

<p align="center">
  <img src="assets/k-os-ascii-emblem.gif" alt="K-OS ASCII emblem with diagonal sheen animation" width="260" height="260" />
</p>

![K-OS Dracula Omarchy theme desktop preview](assets/theme-ultrawide.png)

## What it changes

Every branding surface is installed through `/usr/local`, `/etc` drop-ins, and `~/.config` overrides. Nothing under `/usr/share/omarchy/` is modified, so `omarchy update` can run normally and a pacman hook re-applies system overrides automatically.

- Limine bootloader: sets `interface_branding` to `K-OS Bootloader`, themes `/boot/limine.conf` in Dracula colors (purple branding `#bd93f9`, green help text `#50fa7b`, dark background `#282a36`), and installs `/etc/limine-entry-tool.d/zz-k-os.conf` with `TARGET_OS_NAME="K-OS"`.
- Boot splash and LUKS unlock: installs an initcpio hook (`/etc/initcpio/install/k-os-splash` and `/etc/mkinitcpio.conf.d/zz-k-os-splash.conf`) that swaps `Logo.qml` inside the initramfs buildroot to the K-OS wordmark.
- Login screen (greetd) and desktop startup cover: wraps the greeter through `/usr/local/libexec/k-os-greeter` and the startup cover through `/usr/local/bin/omarchy-launch-shell` (activated in `~/.config/uwsm/env.d/99-k-os`), keeping upstream QML files symlinked while loading K-OS `Logo.qml`.
- Shutdown splash and Plymouth: installs the `k-os` Plymouth theme under `/usr/share/plymouth/themes/k-os/`, sets `Theme=k-os` in `/etc/plymouth/plymouthd.conf`, renders `/var/lib/omarchy/login/shutdown.png` with `/usr/local/bin/k-os-splash-icon`, and installs a `theme-set.d` hook so theme switches keep the K-OS shutdown emblem.
- OS identity: writes `/etc/os-release` (`NAME="K-OS"`, `PRETTY_NAME="K-OS"`, `ID=k-os`, `ID_LIKE="omarchy arch"`, `LOGO=k-os`), `/etc/lsb-release`, and distributor icons in `/usr/share/icons/hicolor/scalable/apps/k-os.svg` and `/usr/share/pixmaps/k-os.png`.
- Screensaver, About, and terminal banner: installs the K-OS block wordmark to `~/.config/omarchy/branding/screensaver.txt`, the 54x26 cyber K emblem (compatible with `omarchy-branding-about-animation`) to `~/.config/omarchy/branding/about.txt`, patches `/etc/fastfetch/config.jsonc` to report `K-OS <version>` with a Dracula purple logo, and adds `/usr/local/bin/omarchy-show-logo`.
- Icon font and menu: installs a user font override at `~/.local/share/fonts/omarchy.ttf` that replaces `U+E900` with the K-OS emblem while keeping all other icon glyphs intact, and overrides the update menu entry in `~/.config/omarchy/extensions/omarchy-menu.jsonc`.
- K-OS Dracula theme: installs `~/.config/omarchy/themes/k-os-dracula/` with a purple-and-green `colors.toml` (`accent = "#bd93f9"`, `green = "#50fa7b"`, 45-degree purple-to-green Hyprland borders), completely transparent top bar (`shell.toml`), almost-solid windows with subtle transparency (`hyprland.lua`, keeping Chromium/browsers, web apps, media players, games, and fullscreen fully solid), and four native 21:9 ultrawide wallpapers (`3440x1440` to `6720x2880`).
- Update persistence: installs `/etc/pacman.d/hooks/89-k-os-branding.hook` (runs before `91-omarchy-initcpio-rebuild.hook`) and `~/.config/omarchy/hooks/post-update.d/99-k-os-branding`.

## Requirements

- Omarchy Linux with Limine and `omarchy-splash` (tested on Omarchy 4.6)
- Python 3, `sudo` or `pkexec`, `fc-cache`, `visudo`
- `rsvg-convert` and `magick` (ImageMagick) only if regenerating assets from `scripts/build-assets.py`

## Installation

Clone the repository and run the installer:

```bash
git clone https://github.com/jukefr/k-os.git
cd k-os
./install.sh
```

The installer applies user branding, installs the `K-OS Dracula` theme, runs a single elevated pass for system files and boot image rebuilds (`omarchy-boot-rebuild` and `limine-snapper-sync`), and switches the active theme to `K-OS Dracula`.

## Usage

Check every branding surface:

```bash
k-os-brand status
```

Re-apply only user files or system files:

```bash
k-os-brand apply-user
k-os-brand apply-system
```

Regenerate all SVG, PNG, QML, ASCII, and icon font assets after editing `scripts/build-assets.py`:

```bash
python3 scripts/build-assets.py
```

Restore stock Omarchy branding and rebuild boot images:

```bash
./uninstall.sh
```

## Project layout

```text
assets/     Vector wordmark, emblem, distributor icon, and preview images
bin/        k-os-brand CLI, k-os-splash-icon renderer, and shell/logo wrappers
branding/   Terminal art for screensaver.txt and about.txt
config/     Limine, mkinitcpio, Plymouth, sudoers, and pacman hook templates
fonts/      Patched user omarchy.ttf with K-OS emblem at U+E900
hooks/      Omarchy theme-set.d and post-update.d scripts
plymouth/   Custom k-os Plymouth theme and fallback images
scripts/    Single-source asset generator (build-assets.py)
splash/     Quickshell Logo.qml, greetd greeter wrapper, and startup-cover.qml
theme/      Standalone K-OS Dracula Omarchy theme (colors.toml + backgrounds)
```

## License

Licensed under the GNU General Public License v3.0 or later (`GPL-3.0-or-later`). See [LICENSE](./LICENSE) for the full text.
