```python
# package_installer.py

import os
import platform
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class PackageInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("Universal Package Installer")
        self.root.geometry("760x540")
        self.root.minsize(640, 420)

        self.package_path = tk.StringVar()
        self.status_text = tk.StringVar(value="Ready")

        self.create_widgets()

    def create_widgets(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill="both", expand=True)

        title = ttk.Label(
            main,
            text="Universal Package Installer",
            font=("TkDefaultFont", 16, "bold"),
        )
        title.pack(anchor="w")

        info = ttk.Label(
            main,
            text=f"Detected system: {self.detect_system()}",
        )
        info.pack(anchor="w", pady=(4, 12))

        selector = ttk.Frame(main)
        selector.pack(fill="x")

        ttk.Label(selector, text="Package:").grid(row=0, column=0, padx=(0, 8))
        ttk.Entry(selector, textvariable=self.package_path).grid(
            row=0, column=1, sticky="ew"
        )
        ttk.Button(selector, text="Browse", command=self.browse_package).grid(
            row=0, column=2, padx=(8, 0)
        )
        selector.columnconfigure(1, weight=1)

        actions = ttk.Frame(main)
        actions.pack(fill="x", pady=12)

        ttk.Button(actions, text="Install", command=lambda: self.run_action("install")).pack(
            side="left"
        )
        ttk.Button(actions, text="Uninstall", command=lambda: self.run_action("uninstall")).pack(
            side="left", padx=8
        )
        ttk.Button(actions, text="Clear Output", command=self.clear_output).pack(side="right")

        output_frame = ttk.LabelFrame(main, text="Command Output", padding=8)
        output_frame.pack(fill="both", expand=True)

        self.output = tk.Text(output_frame, wrap="word", height=16)
        self.output.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(output_frame, command=self.output.yview)
        scrollbar.pack(side="right", fill="y")
        self.output.configure(yscrollcommand=scrollbar.set)

        status = ttk.Label(main, textvariable=self.status_text, anchor="w")
        status.pack(fill="x", pady=(10, 0))

    def browse_package(self):
        path = filedialog.askopenfilename(
            title="Select a package",
            filetypes=[
                ("Supported packages", "*.deb *.rpm *.pkg.tar.zst *.AppImage *.pkg *.sh"),
                ("Debian packages", "*.deb"),
                ("RPM packages", "*.rpm"),
                ("Arch packages", "*.pkg.tar.zst *.pkg.tar.xz"),
                ("macOS packages", "*.pkg"),
                ("AppImage packages", "*.AppImage"),
                ("All files", "*"),
            ],
        )
        if path:
            self.package_path.set(path)

    def detect_system(self):
        if sys.platform == "darwin":
            return "macOS"

        distro = "Unknown Linux distro"
        if os.path.exists("/etc/os-release"):
            values = {}
            with open("/etc/os-release", encoding="utf-8") as file:
                for line in file:
                    if "=" in line:
                        key, value = line.rstrip().split("=", 1)
                        values[key] = value.strip('"')
            distro = values.get("PRETTY_NAME") or values.get("NAME") or distro

        return distro

    def append_output(self, text):
        self.output.insert("end", text)
        self.output.see("end")

    def clear_output(self):
        self.output.delete("1.0", "end")

    def run_action(self, action):
        package = self.package_path.get().strip()

        if action == "install" and not package:
            messagebox.showwarning("Package missing", "Choose a package first.")
            return

        if action == "uninstall" and not package:
            package = ""

        if action == "uninstall":
            answer = messagebox.askyesno(
                "Confirm uninstall",
                "Uninstallation is package-manager dependent.\n"
                "Enter the package name in the Package field, or cancel.",
            )
            if not answer:
                return

        self.status_text.set("Running command...")
        threading.Thread(target=self.execute_action, args=(action, package), daemon=True).start()

    def build_command(self, action, package):
        package = os.path.abspath(package) if package else ""

        if sys.platform == "darwin":
            if action == "install":
                if package.lower().endswith(".pkg"):
                    command = ["osascript", "-e", f'do shell script "installer -pkg {self.shell_quote(package)} -target /" with administrator privileges']
                else:
                    command = ["osascript", "-e", f'do shell script "open {self.shell_quote(package)}" with administrator privileges']
            else:
                command = ["osascript", "-e", 'display dialog "Enter the package name to uninstall:" default answer "" buttons {"Cancel","Continue"} default button 2']
            return command

        if os.path.exists("/etc/arch-release"):
            if action == "install":
                command = ["pacman", "-U", "--noconfirm", package]
            else:
                command = ["pacman", "-R", "--noconfirm", package]
            return self.with_privilege(command)

        if os.path.exists("/etc/debian_version") or shutil.which("apt"):
            if action == "install":
                if package.lower().endswith(".deb"):
                    command = ["apt", "install", "-y", f"./{package}"]
                else:
                    command = ["apt", "install", "-y", package]
            else:
                command = ["apt", "remove", "-y", package]
            return self.with_privilege(command)

        if shutil.which("dnf"):
            command = ["dnf", "install" if action == "install" else "remove", "-y", package]
            return self.with_privilege(command)

        if shutil.which("yum"):
            command = ["yum", "install" if action == "install" else "remove", "-y", package]
            return self.with_privilege(command)

        if shutil.which("zypper"):
            command = ["zypper", "--non-interactive", "install" if action == "install" else "remove", package]
            return self.with_privilege(command)

        if shutil.which("apk"):
            command = ["apk", "add" if action == "install" else "del", package]
            return self.with_privilege(command)

        raise RuntimeError("No supported package manager was detected")

    def shell_quote(self, value):
        return "'" + value.replace("'", "'\\''") + "'"

    def with_privilege(self, command):
        if os.geteuid() == 0:
            return command
        if shutil.which("pkexec"):
            return ["pkexec", *command]
        if shutil.which("sudo"):
            return ["sudo", "-S", *command]
        raise RuntimeError("Neither pkexec nor sudo is available")

    def execute_action(self, action, package):
        self.output.after(0, lambda: self.append_output("Preparing command...\n"))

        try:
            command = self.build_command(action, package)
            self.output.after(0, lambda: self.append_output("$ " + " ".join(command) + "\n\n"))

            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )

            for line in process.stdout:
                text = line
                self.output.after(0, lambda value=text: self.append_output(value))

            return_code = process.wait()
            status = "Completed successfully" if return_code == 0 else f"Failed (exit code {return_code})"
            self.status_text.set(status)
            self.output.after(0, lambda: self.append_output(f"\n[{status}]\n"))
        except Exception as error:
            self.status_text.set("Error")
            self.output.after(0, lambda: self.append_output(f"Error: {error}\n"))


def main():
    root = tk.Tk()

    if sys.platform == "darwin":
        pass

    PackageInstaller(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

```text name=README.md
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

macOS `.pkg` files are opened through `osascript` and the macOS installer. Package removal requires an appropriate package-specific uninstaller and is not guaranteed to be available.

## Dependencies

Only Python's standard library is used. Tkinter must be installed on your system:

```bash
# Debian/Ubuntu
sudo apt install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch
sudo pacman -S tk
```
```

```text name=requirements.txt
# No third-party Python packages are required.
``` 
