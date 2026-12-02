#!/usr/bin/env python3
"""Local-only candidate capture. Review all output before sharing."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile

HOME = Path.home()
os.umask(0o077)
OUT = Path(tempfile.mkdtemp(prefix="elkashyel-capture-"))
FILES = [
    ".config/hypr/looknfeel.lua",
    ".config/omarchy/shell.json",
    ".config/omarchy/shell.toml",
    ".config/omarchy/extensions/omarchy-menu.jsonc",
    ".config/midnight-azure/starship.toml",
    ".config/midnight-azure/zsh/interactive.zsh",
    ".config/midnight-azure/fastfetch/config.jsonc",
    ".config/midnight-azure/fastfetch/logo.png",
    ".config/midnight-azure/screensaver/shell.qml",
    ".config/omarchy/themes/midnight-azure/colors.toml",
    ".config/omarchy/themes/midnight-azure/icons.theme",
    ".config/omarchy/themes/midnight-azure/backgrounds/01-promised-mountain.png",
    ".config/foot/foot.ini",
    ".config/tmux/tmux.conf",
    ".config/nvim/lua/plugins/zz-midnight-azure.lua",
    ".config/nvim/lua/plugins/zz-midnight-azure-claude.lua",
    ".config/nvim/after/lsp/angularls.lua",
    ".local/bin/omarchy-launch-screensaver",
]
DIRS = [
    ".config/nvim/lua/midnight_azure",
    ".config/omarchy/plugins/dannysequeira-dev.clock",
    ".config/omarchy/plugins/dannysequeira-dev.workspaces",
    ".config/omarchy/plugins/dannysequeira-dev.menu",
]
EXT = {".qml", ".js", ".json", ".lua", ".py", ".sh", ".md"}
report = {"files": [], "skipped": []}

def safe(path):
    return all(not p.is_symlink() for p in [path, *path.parents]
               if p != HOME and HOME in p.parents)

def copy(rel):
    source = HOME / rel
    if not safe(source) or not source.is_file():
        report["skipped"].append({"path": rel, "reason": "missing or symlink"})
        return
    if source.stat().st_size > 20 * 1024 * 1024:
        report["skipped"].append({"path": rel, "reason": "size limit"})
        return
    target = OUT / "candidates" / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    report["files"].append({"path": rel, "sha256": digest})

for rel in FILES:
    copy(rel)
for rel in DIRS:
    directory = HOME / rel
    if not safe(directory) or not directory.is_dir():
        report["skipped"].append({"path": rel, "reason": "missing or symlink"})
        continue
    for base, dirs, files in os.walk(directory, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".")
                         and not (Path(base) / d).is_symlink())
        for name in sorted(files):
            path = Path(base) / name
            if not name.startswith(".") and path.suffix in EXT and ".bak" not in name:
                copy(str(path.relative_to(HOME)))

(OUT / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
print("Private capture:", OUT)
print("Candidates:", len(report["files"]), "Skipped:", len(report["skipped"]))
print("Review every file before sharing. No upload performed.")
