#!/usr/bin/env python3
"""Re-apply the BlackHole Launcher branding on top of upstream Lawnchair.

Run from the repository root after syncing with upstream:

    python scripts/rebrand.py          # apply the branding
    python scripts/rebrand.py --check  # only report what still needs changing

The script is idempotent: running it twice changes nothing the second time.

What it changes:
  * every user-visible "Lawnchair" in strings.xml (all languages) -> "BlackHole Launcher"
  * app name and applicationId in build.gradle
  * a few visible strings and the GitHub links/updater in Kotlin code
  * the README title

What it deliberately leaves alone (GPL-3.0 requires keeping credit):
  * copyright headers, LICENSE, and Kotlin package/class names (app.lawnchair.*)

README.md is our own: if it conflicts during a sync, keep OUR version
(`git checkout --ours README.md`), unlike other files where you take upstream's.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OLD_NAME = "Lawnchair"
NEW_NAME = "BlackHole Launcher"
REPO_OWNER = "RenShirayuki"
REPO_NAME = "BlackHole-Launcher"
DISCORD_URL = "https://discord.gg/BhB8gPaVzN"

STRINGS_DIRS = ["lawnchair/res", "res", "quickstep/res"]

# (file, old text, new text). Each must be found either as `old` or already as `new`.
EXACT_RULES: list[tuple[str, str, str]] = [
    # App name and package IDs
    ("build.gradle",
     'resValue("string", "derived_app_name", "Lawnchair (Debug)")',
     f'resValue("string", "derived_app_name", "{NEW_NAME} (Debug)")'),
    ("build.gradle",
     'resValue("string", "derived_app_name", "Lawnchair")',
     f'resValue("string", "derived_app_name", "{NEW_NAME}")'),
    ("build.gradle", "applicationId 'app.lawnchair'", "applicationId 'app.blackhole'"),
    ("build.gradle", "applicationId 'app.lawnchair.nightly'", "applicationId 'app.blackhole.nightly'"),
    ("build.gradle", 'applicationId "app.lawnchair.play"', 'applicationId "app.blackhole.play"'),
    # Visible strings in code
    ("lawnchair/src/app/lawnchair/backup/LawnchairBackup.kt",
     '"Lawnchair_Backup ', '"BlackHole_Launcher_Backup '),
    ("lawnchair/src/app/lawnchair/ui/preferences/destinations/FeatureFlagsPreference.kt",
     "use Lawnchair's backup", f"use {NEW_NAME}'s backup"),
    # About screen links and the nightly updater
    ("lawnchair/src/app/lawnchair/ui/preferences/about/About.kt",
     "github.com/LawnchairLauncher/lawnchair/commit/", f"github.com/{REPO_OWNER}/{REPO_NAME}/commit/"),
    ("lawnchair/src/app/lawnchair/ui/preferences/about/ChangesDialog.kt",
     "github.com/LawnchairLauncher/lawnchair/commit/", f"github.com/{REPO_OWNER}/{REPO_NAME}/commit/"),
    ("lawnchair/src/app/lawnchair/ui/preferences/about/AboutViewModel.kt",
     'url = "https://github.com/LawnchairLauncher/lawnchair",',
     f'url = "https://github.com/{REPO_OWNER}/{REPO_NAME}",'),
    ("lawnchair/src/app/lawnchair/ui/preferences/about/GithubService.kt",
     "repos/LawnchairLauncher/lawnchair/releases", f"repos/{REPO_OWNER}/{REPO_NAME}/releases"),
    ("lawnchair/src/app/lawnchair/ui/preferences/about/NightlyBuildsRepository.kt",
     'getRepositoryCommits("LawnchairLauncher", "lawnchair"',
     f'getRepositoryCommits("{REPO_OWNER}", "{REPO_NAME}"'),
    ("lawnchair/src/app/lawnchair/ui/preferences/about/NightlyBuildsRepository.kt",
     '"Lawnchair-update.apk"', '"BlackHole-Launcher-update.apk"'),
    # Support and Discord links go to our own Discord server
    ("lawnchair/src/app/lawnchair/ui/preferences/about/AboutViewModel.kt",
     'url = "https://lawnchair.app/support",', f'url = "{DISCORD_URL}",'),
    ("lawnchair/src/app/lawnchair/ui/preferences/about/AboutViewModel.kt",
     'url = "https://discord.com/invite/3x8qNWxgGZ",', f'url = "{DISCORD_URL}",'),
]

# About screen links we don't use: each `Link(...)` entry with one of these
# URLs is removed from the list.
ABOUT_VIEW_MODEL = "lawnchair/src/app/lawnchair/ui/preferences/about/AboutViewModel.kt"
REMOVED_LINK_URLS = [
    "https://t.me/lawnchairci",                  # News (Telegram)
    "https://lawnchair.crowdin.com/lawnchair",   # Translate (Lawnchair's Crowdin)
    "https://opencollective.com/lawnchair",      # Donate (Lawnchair's Open Collective)
    "https://t.me/lccommunity",                  # Telegram community
    "https://x.com/lawnchairapp",                # X / Twitter
]

README_HEADER = (
    f"# {NEW_NAME}\n\n"
    f"{NEW_NAME} is a fork of [Lawnchair](https://github.com/LawnchairLauncher/lawnchair), "
    "licensed under GPL-3.0.\n"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, text: str) -> None:
    # newline="" keeps the file's existing line endings untouched
    with path.open("w", encoding="utf-8", newline="") as f:
        f.write(text)


def remove_about_links(text: str, urls: list[str]) -> str:
    for url in urls:
        # One `Link(` ... `),` block, matched lazily so it never spans two entries
        pattern = r"\n[ \t]*Link\(\n(?:(?![ \t]*Link\().*\n)*?[ \t]*url = \"" + re.escape(url) + r"\",\n[ \t]*\),"
        text = re.sub(pattern, "", text)
    return text


def rebrand_strings_file(text: str) -> str:
    out = []
    for line in text.splitlines(keepends=True):
        if OLD_NAME in line and "Copyright" not in line:
            line = line.replace(OLD_NAME, NEW_NAME)
        out.append(line)
    return "".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="report what needs changing without writing files")
    args = parser.parse_args()

    changed: list[str] = []
    problems: list[str] = []

    def update(path: Path, new_text: str) -> None:
        if new_text != read(path):
            changed.append(str(path.relative_to(ROOT)).replace("\\", "/"))
            if not args.check:
                write(path, new_text)

    # 1. strings.xml in every language
    for d in STRINGS_DIRS:
        for path in sorted((ROOT / d).glob("values*/strings.xml")):
            update(path, rebrand_strings_file(read(path)))

    # 2. exact replacements in build files and code
    pending: dict[Path, str] = {}
    for rel, old, new in EXACT_RULES:
        path = ROOT / rel
        if not path.exists():
            problems.append(f"{rel}: file not found")
            continue
        text = pending.get(path, read(path))
        if old in text:
            text = text.replace(old, new)
        elif new not in text:
            problems.append(f"{rel}: could not find {old!r}")
        pending[path] = text

    # 2b. drop About links we don't use
    about = ROOT / ABOUT_VIEW_MODEL
    text = pending.get(about, read(about))
    text = remove_about_links(text, REMOVED_LINK_URLS)
    for url in REMOVED_LINK_URLS:
        if url in text:
            problems.append(f"{ABOUT_VIEW_MODEL}: could not remove link {url}")
    pending[about] = text

    for path, text in pending.items():
        update(path, text)

    # 3. README title
    readme = ROOT / "README.md"
    text = read(readme)
    if not text.startswith(README_HEADER):
        first, _, rest = text.partition("\n")
        if first.startswith("# Lawnchair"):
            update(readme, README_HEADER + rest)
        else:
            problems.append("README.md: unexpected first line, title not updated")

    verb = "Needs changes" if args.check else "Changed"
    print(f"{verb}: {len(changed)} file(s)")
    for name in changed:
        print(f"  {name}")
    for p in problems:
        print(f"WARNING: {p}", file=sys.stderr)

    if problems:
        return 2
    if args.check and changed:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
