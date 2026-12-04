#!/usr/bin/env python3
"""Manage more than one Instagram account for the pack.

Each account gets its own folder with its own voice.md, swipe.md, plan.md and
log.md, so a personal page and a business page never share a voice, a swipe
file or a posting history.

  ~/.claude/instagram/
      active                    one line: the name of the active account
      accounts/
          personal/voice.md swipe.md plan.md log.md
          business/voice.md swipe.md plan.md log.md

Usage:
  python3 account.py                         status: active account and its files
  python3 account.py list                    every account, active one marked
  python3 account.py new business --type business
  python3 account.py new personal --type personal
  python3 account.py use business            make it the active account
  python3 account.py path                    print the active account's folder
  python3 account.py path personal           print a named account's folder
  python3 account.py migrate personal        move single-account files into
                                             accounts/personal and activate it

Set IG_HOME to use a folder other than ~/.claude/instagram (handy for tests).
No dependencies, no network.
"""

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

FILES = ("voice.md", "swipe.md", "plan.md", "log.md")
TYPES = ("personal", "business")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}$")
HERE = Path(__file__).resolve().parent


def home() -> Path:
    return Path(os.environ.get("IG_HOME", "~/.claude/instagram")).expanduser()


def accounts_dir() -> Path:
    return home() / "accounts"


def all_accounts() -> list:
    d = accounts_dir()
    if not d.is_dir():
        return []
    return sorted(p.name for p in d.iterdir() if p.is_dir() and NAME_RE.match(p.name))


def active_name():
    f = home() / "active"
    if f.is_file():
        name = f.read_text(encoding="utf-8").strip()
        return name or None
    return None


def legacy_files() -> list:
    return [n for n in FILES if (home() / n).is_file()]


def check_name(name: str) -> str:
    name = name.strip().lower().lstrip("@")
    if not NAME_RE.match(name):
        sys.exit(f"error: '{name}' is not a usable account name. Use lowercase "
                 "letters, digits, - or _, up to 40 characters.")
    return name


def resolve(name=None):
    """Return (folder, how) using the same order the skills follow."""
    if name:
        name = check_name(name)
        return accounts_dir() / name, f"named: {name}"
    active = active_name()
    if active:
        return accounts_dir() / active, f"active: {active}"
    accts = all_accounts()
    if len(accts) == 1:
        return accounts_dir() / accts[0], f"only account: {accts[0]}"
    if len(accts) > 1:
        return None, "several accounts and none active: name one, or run 'use'"
    return home(), "single-account mode (no accounts/ folder yet)"


def account_type(folder: Path) -> str:
    voice = folder / "voice.md"
    if not voice.is_file():
        return "?"
    m = re.search(r"\*\*Account type:\*\*\s*([A-Za-z]+)", voice.read_text(encoding="utf-8"))
    return m.group(1).lower() if m else "?"


def cmd_status(_args) -> None:
    folder, how = resolve()
    print(f"IG home:  {home()}")
    print(f"resolved: {how}")
    if folder is None:
        print("accounts: " + ", ".join(all_accounts()))
        sys.exit(1)
    print(f"folder:   {folder}")
    for n in FILES:
        mark = "ok" if (folder / n).is_file() else "--"
        print(f"  {mark}  {n}")
    if not (folder / "voice.md").is_file():
        print("\nNo voice.md yet. Fill it in before writing anything for this account.")
    if all_accounts() and legacy_files():
        print("\nNote: single-account files are still in the IG home folder "
              f"({', '.join(legacy_files())}). Run 'migrate <name>' to move them.")


def cmd_list(_args) -> None:
    accts = all_accounts()
    if not accts:
        if legacy_files():
            print(f"single-account mode: {', '.join(legacy_files())} in {home()}")
            print("Run 'migrate <name>' to turn it into a named account.")
        else:
            print("No accounts yet. Run: account.py new <name> --type personal|business")
        return
    active = active_name()
    for a in accts:
        folder = accounts_dir() / a
        have = [n.split(".")[0] for n in FILES if (folder / n).is_file()]
        star = "*" if a == active else " "
        print(f"{star} {a:<20} {account_type(folder):<9} {' '.join(have) or '(empty)'}")
    if active and active not in accts:
        print(f"\nwarning: 'active' names '{active}', which has no folder.")


def cmd_new(args) -> None:
    name = check_name(args.name)
    folder = accounts_dir() / name
    voice = folder / "voice.md"
    if voice.exists():
        sys.exit(f"error: {voice} already exists. Nothing changed.")
    template = HERE / f"voice-{args.type}.md"
    if not template.is_file():
        sys.exit(f"error: template {template} is missing.")
    folder.mkdir(parents=True, exist_ok=True)
    text = template.read_text(encoding="utf-8")
    text = text.replace("{{account name}}", name)
    voice.write_text(text, encoding="utf-8")
    print(f"created {voice}  ({args.type})")
    if not active_name() or args.use:
        (home() / "active").write_text(name + "\n", encoding="utf-8")
        print(f"active account: {name}")


def cmd_use(args) -> None:
    name = check_name(args.name)
    if not (accounts_dir() / name).is_dir():
        sys.exit(f"error: no account '{name}'. Have: {', '.join(all_accounts()) or 'none'}")
    home().mkdir(parents=True, exist_ok=True)
    (home() / "active").write_text(name + "\n", encoding="utf-8")
    print(f"active account: {name}")


def cmd_path(args) -> None:
    folder, how = resolve(args.name)
    if folder is None:
        sys.exit(f"error: {how}")
    print(folder)


def cmd_migrate(args) -> None:
    name = check_name(args.name)
    found = legacy_files()
    if not found:
        sys.exit(f"Nothing to migrate: no {', '.join(FILES)} directly in {home()}.")
    folder = accounts_dir() / name
    clash = [n for n in found if (folder / n).exists()]
    if clash:
        sys.exit(f"error: {folder} already has {', '.join(clash)}. Nothing moved.")
    folder.mkdir(parents=True, exist_ok=True)
    for n in found:
        shutil.move(str(home() / n), str(folder / n))
        print(f"moved {n} -> {folder / n}")
    (home() / "active").write_text(name + "\n", encoding="utf-8")
    print(f"active account: {name}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Manage Instagram accounts for the pack.")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("status")
    sub.add_parser("list")
    p = sub.add_parser("new")
    p.add_argument("name")
    p.add_argument("--type", choices=TYPES, required=True)
    p.add_argument("--use", action="store_true", help="make it active even if one is set")
    p = sub.add_parser("use")
    p.add_argument("name")
    p = sub.add_parser("path")
    p.add_argument("name", nargs="?")
    p = sub.add_parser("migrate")
    p.add_argument("name")
    args = ap.parse_args()
    {"status": cmd_status, "list": cmd_list, "new": cmd_new, "use": cmd_use,
     "path": cmd_path, "migrate": cmd_migrate, None: cmd_status}[args.cmd](args)


if __name__ == "__main__":
    main()
