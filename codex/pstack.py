"""Install one local Codex skill collection from this checkout."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from build import HERE, build

BUILDS = HERE / "build"
WATCHER_DEPS = Path("skills/poteto-mode/scripts/node_modules")


def digest(root):
    sha = hashlib.sha256()
    for folder, dirs, files in os.walk(root):
        here = Path(folder)
        if (here / "node_modules" == root / WATCHER_DEPS and "node_modules" in dirs
                and not (here / "node_modules").is_symlink()):
            dirs.remove("node_modules")  # Bun installs these on first use.
        dirs.sort()
        for name in dirs + sorted(files):
            path = here / name
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError(f"Unexpected entry in generated tree: {path}")
            sha.update(os.fsencode(path.relative_to(root)) + b"\0")
            if path.is_file():
                sha.update(b"x" if path.stat().st_mode & 0o111 else b"-")
                sha.update(hashlib.sha256(path.read_bytes()).digest())
    return sha.hexdigest()


def current(link):
    if not link.is_symlink():
        if link.exists():
            raise ValueError(f"Refusing to replace {link}")
        return None
    target = link.readlink()
    if target.parent != BUILDS or not re.fullmatch("[0-9a-f]{64}", target.name):
        raise ValueError(f"Not a pstack-codex link from this checkout: {link}")
    return target


def check_tree(path):
    if path.is_symlink() or not path.is_dir() or digest(path) != path.name:
        raise ValueError(f"Missing or locally modified build. Preserve your edits and inspect {path}")


def manage(action, root):
    skills = root / ".agents/skills"
    link = skills / "pstack-codex"
    for parent in (skills.parent, skills, BUILDS):
        if parent.is_symlink():
            raise ValueError(f"Refusing symlinked directory: {parent}")
    previous = current(link)
    if action == "uninstall":
        if previous:
            link.unlink()
        print(f"No longer linked: {link}")
        return
    if previous:
        check_tree(previous)
    elif action == "update":
        raise ValueError(f"Install first: {link}")

    BUILDS.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=BUILDS) as tmp:
        staged = Path(tmp) / "tree"
        build(staged)
        for skill in (staged / "skills").iterdir():
            other = skills / skill.name
            if other.exists() or other.is_symlink():
                raise ValueError(f"Skill name already present: {other}")
        target = BUILDS / digest(staged)
        if previous == target:
            print(f"Already current: {link}")
            return
        if previous and action == "install":
            raise ValueError("A different build is installed. Use update after reviewing the changes.")
        if target.exists() or target.is_symlink():
            check_tree(target)
        else:
            staged.rename(target)

    skills.mkdir(parents=True, exist_ok=True)
    if previous:
        with TemporaryDirectory(dir=skills) as tmp:
            replacement = Path(tmp) / "new"
            replacement.symlink_to(target, target_is_directory=True)
            if current(link) != previous:
                raise ValueError(f"Link changed during update: {link}")
            replacement.replace(link)
    else:
        link.symlink_to(target, target_is_directory=True)
    print(f"Linked {link} -> {target}\nStart a new Codex session and invoke $poteto-mode.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "update", "uninstall"])
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--repo", type=Path, help="target Git repository root")
    scope.add_argument("--user", action="store_true", help="install under ~/.agents/skills")
    args = parser.parse_args()
    root = Path.home() if args.user else args.repo.expanduser().resolve()
    if args.repo:
        probe = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"],
                               capture_output=True, text=True)
        if probe.returncode or Path(probe.stdout.rstrip("\n")).resolve() != root:
            parser.error("--repo requires an existing Git repository root")
    try:
        manage(args.action, root)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
