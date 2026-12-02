# Prototype capture

Run the capture script on the working Omarchy machine as its normal user:

```sh
python3 scripts/capture-prototype.py
```

The script creates a private temporary directory and copies a narrowly scoped set of candidate files. It does not change the desktop, install packages, invoke sudo, or upload anything. Review the output locally before making an archive or sharing it. The capture is NOT a distributable installer.

Review every text file for credentials, local usernames, personal paths, network details and private history. Review image assets and upstream code provenance. Do not commit the raw capture. Convert approved configurations to portable modules, preserving upstream notices and using version-specific patches instead of redistributing authentication components.

The script skips symbolic links, records missing candidates, and deliberately excludes full home directories, shell histories, environment dumps, notification state, editor session data, package caches, SSH, Claude configuration and credentials. It captures selected editor overlays rather than the entire Neovim directory.

Native idle and About integration, upstream license review, clean install testing and optional Plymouth support are pending.
