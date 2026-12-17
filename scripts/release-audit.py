#!/usr/bin/env python3
"""Offline candidate inventory gate; not a security, licensing or live-install certification."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
ORIGINS = {"omarchy-upstream", "owner-declared-ai-generated", "project-overlay-review"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key: " + key)
        result[key] = value
    return result


def load_json(path):
    return json.loads(path.read_text(), object_pairs_hook=unique_object)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def relative(value):
    require(isinstance(value, str), "Expected relative path string")
    p = PurePosixPath(value)
    require(not p.is_absolute() and bool(p.parts) and ".." not in p.parts
            and "\\" not in value and p.as_posix() == value, "Unsafe relative path: " + value)
    return p


def checked_source(root, value):
    p = relative(value)
    current = root
    for part in p.parts:
        current /= part
        require(not current.is_symlink(), "Symlink refused: " + value)
    require(current.is_file(), "Missing or nonregular resource: " + value)
    return current


def inventory(root):
    manifest = load_json(root / "manifest.json")
    require(manifest.get("schema") == 1, "Unsupported configuration manifest schema")
    modules, profiles = manifest["modules"], manifest["profiles"]
    require(set(profiles) == {"foundation", "desktop", "developer", "ai", "full"}, "Unexpected configuration profiles")
    for name, selected in profiles.items():
        require(isinstance(selected, list) and len(selected) == len(set(selected)) and set(selected) <= set(modules),
                "Invalid profile: " + name)
    require(set(profiles["full"]) == set(modules), "Full profile must include every module")
    sources, targets = {}, set()
    for module, entries in modules.items():
        require(relative(module).parts == (module,), "Invalid module name")
        require(isinstance(entries, list) and bool(entries), "Empty or invalid module: " + module)
        for item in entries:
            require(set(item) == {"source", "target", "mode"}, "Unexpected manifest entry shape")
            src, target = item["source"], item["target"]
            source_path, target_path = relative(src), relative(target)
            require(source_path.parts[:2] == ("modules", module)
                    and source_path.parts[2:] == target_path.parts, "Source/target mismatch: " + src)
            require(target_path.parts[0] == ".config" or target_path.parts[:2] == (".local", "bin"),
                    "Unexpected configuration target: " + target)
            require(src not in sources and target not in targets, "Duplicate source or target: " + src)
            require(item["mode"] in ("file", "template"), "Unknown manifest mode: " + src)
            path = checked_source(root, src)
            data = path.read_bytes()
            if item["mode"] == "template":
                require(b"@@HOME@@" in data, "Template has no HOME placeholder: " + src)
            sources[src] = sha256(data)
            targets.add(target)
    found = set()
    module_root = root / "modules"
    require(not module_root.is_symlink(), "Symlink refused: modules")
    for path in module_root.rglob("*"):
        require(not path.is_symlink(), "Symlink in modules: " + str(path.relative_to(root)))
        if path.is_file():
            found.add(path.relative_to(root).as_posix())
        elif not path.is_dir():
            raise ValueError("Nonregular module resource: " + str(path.relative_to(root)))
    require(found == set(sources), "Manifest/resource coverage differs: " + ", ".join(sorted(found ^ set(sources))))
    return sources, {name: sum(len(modules[module]) for module in selected) for name, selected in profiles.items()}


def audit(root):
    sources, counts = inventory(root)
    provenance = load_json(root / "manifests/provenance.json")
    require(provenance.get("schema") == 1 and COMMIT.fullmatch(provenance["reviewed_baseline"]),
            "Invalid provenance manifest")
    upstream = provenance["upstream"]
    require(COMMIT.fullmatch(upstream["revision"]) and upstream["license"] == "MIT", "Invalid upstream pin")
    notice = (root / "docs/UPSTREAM-NOTICE.txt").read_bytes().split(b"\n\n", 1)[1]
    require(sha256(notice) == upstream["license_sha256"], "Upstream license notice hash differs")
    seen, totals = set(), {origin: 0 for origin in sorted(ORIGINS)}
    for item in provenance["resources"]:
        path, origin = item["path"], item["origin"]
        require(path in sources and path not in seen, "Unknown or repeated provenance resource: " + path)
        require(origin in ORIGINS and SHA256.fullmatch(item["sha256"]), "Invalid provenance entry: " + path)
        require(sources[path] == item["sha256"], "Resource changed since provenance review: " + path)
        if origin == "omarchy-upstream":
            relative(item["upstream_path"])
            require(SHA256.fullmatch(item["upstream_sha256"]), "Invalid upstream file hash: " + path)
            relationship = "identical" if item["sha256"] == item["upstream_sha256"] else "adapted"
            require(item["relationship"] == relationship and item["license"] == "MIT",
                    "Invalid upstream relationship: " + path)
        seen.add(path)
        totals[origin] += 1
    require(seen == set(sources), "Provenance does not cover every managed resource")
    lock_inputs = upstream["lockscreen_patch_inputs"]
    require(len(lock_inputs) == 2 and len({i["upstream_path"] for i in lock_inputs}) == 2,
            "Expected two distinct lockscreen patch inputs")
    system = (root / "bin/elkashyel-system").read_text()
    require(upstream["revision"] in system, "Lockscreen revision differs from provenance")
    for item in lock_inputs:
        relative(item["upstream_path"])
        require(SHA256.fullmatch(item["sha256"]) and item["sha256"] in system, "Lockscreen source pin differs")
    pins = provenance["external_git_pins"]
    expected_repos = {"https://github.com/junegunn/fzf-git.sh", "https://github.com/Aloxaf/fzf-tab",
                      "https://github.com/dannysequeira-dev/ignideck", "https://github.com/actions/checkout"}
    require(len(pins) == len(expected_repos) and {p["repository"] for p in pins} == expected_repos,
            "Missing, duplicate or unexpected external Git pin")
    for pin in pins:
        require(pin["repository"].startswith("https://github.com/") and COMMIT.fullmatch(pin["commit"]),
                "Invalid external Git pin")
    # These pins are explicit release inputs, not a complete transitive lockfile.
    for relative_path in ("bin/elkashyel-plugins", "manifests/ignideck.json", ".github/workflows/ci.yml"):
        text = (root / relative_path).read_text()
        required = [pin["commit"] for pin in pins if (
            (relative_path.endswith("elkashyel-plugins") and "fzf-" in pin["repository"])
            or (relative_path.endswith("ignideck.json") and pin["repository"].endswith("/ignideck"))
            or (relative_path.endswith("ci.yml") and pin["repository"].endswith("/checkout")))]
        require(required and all(value in text for value in required), "External Git pins differ: " + relative_path)
    return {"managed_resources": len(sources), "profiles": counts, "provenance": totals,
            "qualification": "Offline integrity gate only; live acceptance and rights review remain separate."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emit machine-readable result")
    args = parser.parse_args()
    result = audit(ROOT)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Release inventory verified:", result["managed_resources"], "managed resources")
        print("Profiles:", ", ".join(f"{k}={v}" for k, v in result["profiles"].items()))
        print("Provenance:", ", ".join(f"{k}={v}" for k, v in result["provenance"].items()))
        print(result["qualification"])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        print("Release audit:", error, file=sys.stderr)
        sys.exit(1)
