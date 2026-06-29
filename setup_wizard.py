#!/usr/bin/env python3
"""
Unity Project Setup Wizard
Renames template placeholders (namespaces, asmdefs, folders, project settings)
to match your new project identity.
"""

from __future__ import annotations

import os
import re
import sys
import shutil
from pathlib import Path
from dataclasses import dataclass

# ── Template tokens ────────────────────────────────────────────────────────────
TEMPLATE_COMPANY_FOLDER = "Banger LLC"
TEMPLATE_SHORT_NAME     = "VS"          # used in folder path and C# namespace root
TEMPLATE_ASMDEF_PREFIX  = "UEPT"        # used as asmdef "name" prefix
TEMPLATE_PRODUCT_NAME   = "ecs-sample"
TEMPLATE_COMPANY_NAME   = "DefaultCompany"
TEMPLATE_UNITY_DIR      = "VS-Ecs.Unity"

# ── File extensions that contain text we want to patch ─────────────────────────
TEXT_EXTENSIONS = {
    ".cs", ".asmdef", ".csproj", ".sln", ".asset", ".json",
    ".txt", ".md", ".meta", ".conf", ".DotSettings", ".DotSettings.user",
}

BINARY_EXTENSIONS = {".png", ".jpg", ".jpeg", ".unitypackage", ".dll", ".bin",
                     ".db", ".asset.bin", ".pid"}

# ── Paths that should never be touched ─────────────────────────────────────────
SKIP_DIRS = {"Library", "Temp", "obj", "bin", ".git", "PackageCache"}


# ─── Data ──────────────────────────────────────────────────────────────────────

@dataclass
class Config:
    company_folder: str   # e.g. "Acme Games"
    short_name: str       # e.g. "Thermo"  (PascalCase, no spaces)
    asmdef_prefix: str    # e.g. "Thermo"  (PascalCase, no spaces)
    product_name: str     # e.g. "thermometers-ecs"
    company_name: str     # Unity ProjectSettings companyName, e.g. "Acme Games"

    def replacements(self) -> list[tuple[str, str]]:
        """Return ordered (old, new) string pairs.  Order matters: longer/more-specific first."""
        return [
            # asmdef assembly names  UEPT.Runtime → Thermo.Runtime
            (TEMPLATE_ASMDEF_PREFIX + ".", self.asmdef_prefix + "."),
            # namespace root  VS.  → Thermo.
            (TEMPLATE_SHORT_NAME + ".",   self.short_name + "."),
            # folder-level short name used standalone (e.g. inside JSON "name": "VS.Editor")
            ('"' + TEMPLATE_SHORT_NAME + ".", '"' + self.short_name + "."),
            # Unity product / company settings
            (f"productName: {TEMPLATE_PRODUCT_NAME}", f"productName: {self.product_name}"),
            (f"companyName: {TEMPLATE_COMPANY_NAME}", f"companyName: {self.company_name}"),
            # solution / csproj filenames referenced as strings
            (TEMPLATE_UNITY_DIR, self.unity_dir),
        ]

    @property
    def unity_dir(self) -> str:
        """New name for the VS-Ecs.Unity folder."""
        return self.short_name + ".Unity"


# ─── Wizard prompts ────────────────────────────────────────────────────────────

def ask(prompt: str, default: str | None = None, validator=None) -> str:
    suffix = f" [{default}]" if default else ""
    while True:
        raw = input(f"  {prompt}{suffix}: ").strip()
        value = raw or default or ""
        if not value:
            print("    ✗  Value cannot be empty.")
            continue
        if validator:
            error = validator(value)
            if error:
                print(f"    ✗  {error}")
                continue
        return value


def pascal_validator(value: str):
    if not re.match(r'^[A-Z][A-Za-z0-9]*$', value):
        return "Must be PascalCase (start with uppercase, no spaces or special chars)."


def slug_validator(value: str):
    if not re.match(r'^[a-z0-9][a-z0-9\-]*$', value):
        return "Must be a lowercase slug (letters, digits, hyphens)."


def gather_config() -> Config:
    print()
    print("╔══════════════════════════════════════════════════════╗")
    print("║        Unity Project Setup Wizard                    ║")
    print("╚══════════════════════════════════════════════════════╝")
    print()
    print("  This wizard renames template placeholders throughout")
    print("  the codebase.  Press Enter to accept defaults.\n")

    company_folder = ask("Studio / company folder name (e.g. 'Acme Games')", "My Studio")
    short_name     = ask("Project short name, PascalCase (e.g. 'Thermo')",
                         validator=pascal_validator)
    asmdef_prefix  = ask("Assembly prefix, PascalCase (leave blank = same as short name)",
                         default=short_name, validator=pascal_validator)
    product_name   = ask("Product slug, lowercase-with-hyphens (e.g. 'thermometers-ecs')",
                         validator=slug_validator)
    company_name   = ask("Unity company name (shown in ProjectSettings)", company_folder)

    cfg = Config(
        company_folder=company_folder,
        short_name=short_name,
        asmdef_prefix=asmdef_prefix,
        product_name=product_name,
        company_name=company_name,
    )

    print()
    print("  ┌─ Summary ──────────────────────────────────────────")
    print(f"  │  Company folder   : {TEMPLATE_COMPANY_FOLDER!r}  →  {cfg.company_folder!r}")
    print(f"  │  Short name       : {TEMPLATE_SHORT_NAME!r}  →  {cfg.short_name!r}")
    print(f"  │  Asmdef prefix    : {TEMPLATE_ASMDEF_PREFIX!r}  →  {cfg.asmdef_prefix!r}")
    print(f"  │  Product name     : {TEMPLATE_PRODUCT_NAME!r}  →  {cfg.product_name!r}")
    print(f"  │  Company name     : {TEMPLATE_COMPANY_NAME!r}  →  {cfg.company_name!r}")
    print(f"  │  Unity dir        : {TEMPLATE_UNITY_DIR!r}  →  {cfg.unity_dir!r}")
    print("  └────────────────────────────────────────────────────")
    print()
    confirm = input("  Proceed? [y/N] ").strip().lower()
    if confirm not in ("y", "yes"):
        print("  Aborted.")
        sys.exit(0)
    return cfg


# ─── Filesystem helpers ────────────────────────────────────────────────────────

def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIRS for part in path.parts)


def is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_EXTENSIONS


def apply_text_replacements(text: str, replacements: list[tuple[str, str]]) -> str:
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def patch_file(path: Path, replacements: list[tuple[str, str]], dry_run: bool) -> bool:
    """Replace template strings inside a text file.  Returns True if changed."""
    if not is_text_file(path):
        return False
    try:
        original = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return False
    patched = apply_text_replacements(original, replacements)
    if patched == original:
        return False
    if not dry_run:
        path.write_text(patched, encoding="utf-8")
    return True


def rename_path(old: Path, new_name: str, dry_run: bool) -> Path:
    """Rename a file or folder and its .meta sidecar.  Returns new path."""
    new = old.parent / new_name
    if old == new:
        return old
    meta_old = old.parent / (old.name + ".meta")
    meta_new = old.parent / (new_name + ".meta")
    if not dry_run:
        old.rename(new)
        if meta_old.exists():
            meta_old.rename(meta_new)
    return new


def new_name_for(name: str, cfg: Config) -> str:
    """Compute new filename/dirname for a given name."""
    result = name
    result = result.replace(TEMPLATE_COMPANY_FOLDER, cfg.company_folder)
    result = result.replace(TEMPLATE_SHORT_NAME + ".", cfg.short_name + ".")
    result = result.replace(TEMPLATE_ASMDEF_PREFIX + ".", cfg.asmdef_prefix + ".")
    result = result.replace(TEMPLATE_ASMDEF_PREFIX + " ", cfg.asmdef_prefix + " ")
    # standalone replacement for names that ARE the short name (e.g. folder "VS")
    if result == TEMPLATE_SHORT_NAME:
        result = cfg.short_name
    result = result.replace(TEMPLATE_UNITY_DIR, cfg.unity_dir)
    result = result.replace(TEMPLATE_PRODUCT_NAME, cfg.product_name)
    return result


# ─── Main rename logic ─────────────────────────────────────────────────────────

def collect_renames(root: Path, cfg: Config) -> list[tuple[Path, str]]:
    """
    Walk the tree bottom-up and collect (path, new_name) pairs for anything
    that needs renaming.  Bottom-up ensures child renames happen before parents.
    """
    renames = []
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        dp = Path(dirpath)
        if should_skip(dp.relative_to(root)):
            dirnames.clear()
            continue

        # filter out skipped subdirs so os.walk doesn't descend into them
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]

        for fname in filenames:
            new = new_name_for(fname, cfg)
            if new != fname:
                renames.append((dp / fname, new))

        # rename the directory itself (after its children)
        dname = dp.name
        new = new_name_for(dname, cfg)
        if new != dname and dp != root:
            renames.append((dp, new))

    return renames


def run(root: Path, cfg: Config, dry_run: bool):
    replacements = cfg.replacements()

    print(f"\n  {'[DRY RUN] ' if dry_run else ''}Starting in: {root}\n")

    # ── 1. Patch file contents ─────────────────────────────────────────────────
    print("  ── Patching file contents ──")
    changed_files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dp = Path(dirpath)
        rel = dp.relative_to(root)
        if should_skip(rel):
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            fpath = dp / fname
            if patch_file(fpath, replacements, dry_run):
                print(f"    patched  {fpath.relative_to(root)}")
                changed_files += 1
    print(f"  → {changed_files} file(s) patched\n")

    # ── 2. Rename files & folders ──────────────────────────────────────────────
    print("  ── Renaming paths ──")
    renames = collect_renames(root, cfg)
    for old_path, new_name in renames:
        print(f"    rename   {old_path.relative_to(root)}  →  {new_name}")
        rename_path(old_path, new_name, dry_run)
    print(f"  → {len(renames)} path(s) renamed\n")

    # ── 3. Rename the Unity project root folder itself ─────────────────────────
    unity_root = root / TEMPLATE_UNITY_DIR
    if unity_root.exists():
        new_unity_name = cfg.unity_dir
        print(f"  ── Renaming Unity project folder ──")
        print(f"    rename   {TEMPLATE_UNITY_DIR}  →  {new_unity_name}")
        rename_path(unity_root, new_unity_name, dry_run)
        print()

    if dry_run:
        print("  ── Dry run complete.  No files were changed. ──\n")
    else:
        print("  ── Done!  Re-open the project in Unity. ──\n")


# ─── Entry point ───────────────────────────────────────────────────────────────

def main():
    repo_root = Path(__file__).parent.resolve()

    cfg = gather_config()

    print()
    mode = input("  Run as dry-run first? [Y/n] ").strip().lower()
    dry_run = mode not in ("n", "no")

    run(repo_root, cfg, dry_run=dry_run)

    if dry_run:
        print()
        apply = input("  Apply for real now? [y/N] ").strip().lower()
        if apply in ("y", "yes"):
            run(repo_root, cfg, dry_run=False)


if __name__ == "__main__":
    main()
