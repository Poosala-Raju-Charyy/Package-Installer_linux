#Full source code is generated and owned by Developer - Poosala Raju Chary. Free to Distribute under GNU General Public license. :)

Support Developer: [https://buymeacoffee.com/poosalaraju](https://buymeacoffee.com/poosalaraju)

# Universal Package Installer

A cross-platform Python/Tkinter GUI for installing packages on Linux distributions and macOS.

## Supported package formats

- Debian/Ubuntu: `.deb`
- Arch Linux: `.pkg.tar.zst`, `.pkg.tar.xz`
- Fedora/RHEL: `.rpm`
- openSUSE: `.rpm`
- Alpine: package names through `apk`
- macOS: `.pkg`
- AppImage: file execution and desktop integration are manual

## Run

```bash
python3 package_installer.py
```

For Debian/Ubuntu, Debian package dependencies are resolved using `apt`. On most systems, the app uses `pkexec` or `sudo` for elevation.

## macOS

macOS `.pkg` files are opened through `osascript` and the macOS installer. Package removal requires package-specific uninstallation and is not guaranteed.

## Dependencies

Only Python's standard library is used. Tkinter must be installed:

```bash
# Debian/Ubuntu
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch
sudo pacman -S tk
```











