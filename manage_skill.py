#!/usr/bin/env python3
"""Validate, package, and install geoscience-spirit for Codex, Gemini, and Claude."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import stat
import sys
import zipfile
from pathlib import Path

SKILL_NAME = "geoscience-spirit"
NAME_PATTERN = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024

REPO_ROOT = Path(__file__).resolve().parent
SKILL_DIR = REPO_ROOT / "skills" / SKILL_NAME
SKILL_MD = SKILL_DIR / "SKILL.md"
CODEX_UI = Path("agents/openai.yaml")
SHARED_PROJECT_TARGETS = ("project-codex", "project-gemini")
UI_TARGETS = ("codex", *SHARED_PROJECT_TARGETS)
PLUGIN_JSON = REPO_ROOT / "plugin.json"
DIST_DIR = REPO_ROOT / "dist"


def _configure_utf8_stdio() -> None:
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def parse_frontmatter(raw_text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter (scalars and folded/literal block scalars) using stdlib only."""
    lines = raw_text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must begin with YAML frontmatter ('---' on line 1).")

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("YAML frontmatter closing '---' not found.")

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")

    fields: dict[str, str] = {}
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line or line[0].isspace():
            raise ValueError(f"Unexpected frontmatter line {i + 2}: {line!r}")

        key, rest = line.split(":", 1)
        key = key.strip()
        rest_stripped = rest.strip()

        if rest_stripped in (">", ">-", "|", "|-"):
            folded = rest_stripped.startswith(">")
            strip_trailing = rest_stripped.endswith("-")
            block_lines: list[str] = []
            i += 1
            indent: int | None = None
            while i < len(fm_lines):
                bline = fm_lines[i]
                if not bline.strip():
                    block_lines.append("")
                    i += 1
                    continue
                leading = len(bline) - len(bline.lstrip(" "))
                if leading == 0:
                    break
                if indent is None:
                    indent = leading
                block_lines.append(bline[min(leading, indent) :])
                i += 1

            if folded:
                paragraphs: list[str] = []
                current: list[str] = []
                for bl in block_lines:
                    if bl == "":
                        if current:
                            paragraphs.append(" ".join(current))
                            current = []
                    else:
                        current.append(bl.strip())
                if current:
                    paragraphs.append(" ".join(current))
                value = "\n".join(paragraphs)
            else:
                value = "\n".join(block_lines)

            if not strip_trailing and value:
                value += "\n"
            fields[key] = value
        else:
            val = rest_stripped
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                val = val[1:-1]
            fields[key] = val
            i += 1

    return fields, body


def validate_skill() -> tuple[dict[str, str], str]:
    """Validate the shared SKILL.md for Codex, Gemini, and Claude."""
    if not SKILL_MD.is_file():
        raise ValueError(f"Missing skill file: {SKILL_MD}")

    raw_bytes = SKILL_MD.read_bytes()
    if raw_bytes.startswith(b"\xef\xbb\xbf"):
        raise ValueError("SKILL.md must be UTF-8 without BOM.")

    try:
        raw_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"SKILL.md is not valid UTF-8: {exc}") from exc

    fields, body = parse_frontmatter(raw_text)

    name = fields.get("name", "")
    if not name:
        raise ValueError("Frontmatter 'name' is required.")
    if len(name) > MAX_NAME_LEN:
        raise ValueError(f"Frontmatter 'name' exceeds {MAX_NAME_LEN} chars ({len(name)}).")
    if not NAME_PATTERN.fullmatch(name):
        raise ValueError(
            f"Frontmatter 'name' ({name!r}) must contain only lowercase letters, digits, and single hyphens between them."
        )
    if name != SKILL_DIR.name:
        raise ValueError(
            f"Frontmatter 'name' ({name!r}) must match directory name ({SKILL_DIR.name!r})."
        )

    desc = fields.get("description", "")
    if not desc:
        raise ValueError("Frontmatter 'description' is required.")
    if len(desc) > MAX_DESC_LEN:
        raise ValueError(
            f"Frontmatter 'description' exceeds {MAX_DESC_LEN} chars ({len(desc)})."
        )
    if "<" in desc or ">" in desc:
        raise ValueError(
            "Frontmatter 'description' must not contain '<' or '>' (rejected by Claude skill validator)."
        )

    if not body.strip():
        raise ValueError("SKILL.md body is empty.")

    return fields, body


def resolve_target_path(target: str, project_dir: Path | None) -> tuple[Path, str]:
    """Return (destination_path, mode) where mode is 'skill' or 'plugin'."""
    home = Path.home()
    if target == "codex":
        return home / ".agents" / "skills" / SKILL_NAME, "skill"
    if target == "antigravity-plugin":
        return home / ".gemini" / "config" / "plugins" / SKILL_NAME, "plugin"
    if target == "antigravity":
        return home / ".gemini" / "config" / "skills" / SKILL_NAME, "skill"
    if target == "gemini-cli":
        return home / ".gemini" / "skills" / SKILL_NAME, "skill"
    if target == "claude-code":
        return home / ".claude" / "skills" / SKILL_NAME, "skill"
    if target in (*SHARED_PROJECT_TARGETS, "project-claude"):
        if project_dir is None:
            raise ValueError(f"--project <DIR> is required when --target={target}.")
        proj = project_dir.expanduser().resolve()
        if target in SHARED_PROJECT_TARGETS:
            return proj / ".agents" / "skills" / SKILL_NAME, "skill"
        return proj / ".claude" / "skills" / SKILL_NAME, "skill"
    raise ValueError(f"Unknown target: {target}")


def cmd_check(_args: argparse.Namespace) -> int:
    fields, body = validate_skill()
    body_lines = len(body.splitlines())
    desc_len = len(fields["description"])
    size_bytes = SKILL_MD.stat().st_size
    print(f"[OK] {SKILL_MD}")
    print(f"  name        : {fields['name']}")
    print(f"  description : {desc_len} / {MAX_DESC_LEN} chars")
    print(f"  body        : {body_lines} lines ({size_bytes} bytes total)")
    return 0


def cmd_build(_args: argparse.Namespace) -> int:
    _fields, body = validate_skill()
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Claude.ai / Claude Desktop uploadable ZIP (POSIX forward-slash paths required)
    zip_path = DIST_DIR / f"{SKILL_NAME}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(SKILL_DIR.rglob("*")):
            if not file_path.is_file() or file_path.name.startswith(".") or file_path == SKILL_DIR / CODEX_UI:
                continue
            rel_posix = file_path.relative_to(SKILL_DIR.parent).as_posix()
            zf.writestr(rel_posix, file_path.read_bytes())

    # 2. Standalone prompt Markdown (frontmatter stripped) for Gemini Gems / Claude Projects
    prompt_path = DIST_DIR / "geoscience_spirit_prompt.md"
    prompt_path.write_text(body.rstrip() + "\n", encoding="utf-8", newline="\n")

    print(f"[OK] Built Claude skill archive : {zip_path}")
    print(f"[OK] Built standalone prompt    : {prompt_path}")
    return 0


def _clear_read_only(root: Path) -> None:
    """Make a tree writable.

    OneDrive marks synced folders read-only, copytree() carries that attribute over,
    and Windows then refuses to remove the installed folder.
    """
    for path in (root, *root.rglob("*")):
        os.chmod(path, path.stat().st_mode | stat.S_IWRITE)


def _remove_tree(root: Path) -> None:
    _clear_read_only(root)
    shutil.rmtree(root)


def _copy_skill_tree(src: Path, dst: Path, *, include_ui: bool = False) -> None:
    def ignore(directory: str, names: list[str]) -> set[str]:
        if include_ui:
            return set()
        root = Path(directory)
        ui = src / CODEX_UI
        if root == ui.parent:
            return {ui.name}
        if root == src and ui.is_file() and not any(p != ui for p in ui.parent.iterdir()):
            return {ui.parent.name}
        return set()

    if dst.exists():
        _remove_tree(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src, dst, ignore=ignore)
    _clear_read_only(dst)


def cmd_install(args: argparse.Namespace) -> int:
    validate_skill()
    if any(t in UI_TARGETS for t in args.target) and not (SKILL_DIR / CODEX_UI).is_file():
        raise ValueError(f"Missing Codex UI metadata: {SKILL_DIR / CODEX_UI}")
    project_dir = Path(args.project) if args.project else None

    installed = set()
    for target in args.target:
        dest, mode = resolve_target_path(target, project_dir)
        if dest in installed:
            continue
        installed.add(dest)
        if args.dry_run:
            print(f"[DRY-RUN] Would install ({mode}) -> {dest}")
            continue

        if mode == "plugin":
            if dest.exists():
                _remove_tree(dest)
            (dest / "skills").mkdir(parents=True, exist_ok=True)
            shutil.copy2(PLUGIN_JSON, dest / "plugin.json")
            _copy_skill_tree(SKILL_DIR, dest / "skills" / SKILL_NAME)
        else:
            _copy_skill_tree(SKILL_DIR, dest, include_ui=target in UI_TARGETS)

        print(f"[OK] Installed ({target}) -> {dest}")
    return 0


def cmd_uninstall(args: argparse.Namespace) -> int:
    project_dir = Path(args.project) if args.project else None

    for target in args.target:
        dest, _mode = resolve_target_path(target, project_dir)
        if dest.name != SKILL_NAME:
            raise RuntimeError(f"Safety check failed for path: {dest}")
        if args.dry_run:
            print(f"[DRY-RUN] Would remove -> {dest}")
            continue
        if dest.exists():
            _remove_tree(dest)
            print(f"[OK] Removed ({target}) -> {dest}")
        else:
            print(f"[SKIP] Not installed ({target}) -> {dest}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    zip_path = DIST_DIR / f"{SKILL_NAME}.zip"
    prompt_path = DIST_DIR / "geoscience_spirit_prompt.md"
    print("Build artifacts:")
    print(f"  ZIP archive       : {'present' if zip_path.is_file() else 'not built'} ({zip_path})")
    print(f"  Standalone prompt : {'present' if prompt_path.is_file() else 'not built'} ({prompt_path})")

    if args.target:
        project_dir = Path(args.project) if args.project else None
        print("Install targets:")
        for target in args.target:
            dest, mode = resolve_target_path(target, project_dir)
            installed_md = (
                dest / "skills" / SKILL_NAME / "SKILL.md"
                if mode == "plugin"
                else dest / "SKILL.md"
            )
            state = "installed" if installed_md.is_file() else "not installed"
            if state == "installed" and SKILL_MD.is_file():
                in_sync = installed_md.read_bytes() == SKILL_MD.read_bytes()
                if target in UI_TARGETS:
                    ui = dest / CODEX_UI
                    in_sync = (in_sync and ui.is_file() and (SKILL_DIR / CODEX_UI).is_file()
                               and ui.read_bytes() == (SKILL_DIR / CODEX_UI).read_bytes())
                state += " (in sync)" if in_sync else " (OUT OF SYNC)"
            print(f"  {target:18s}: {state} -> {dest}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manage the geoscience-spirit skill for Codex, Gemini, and Claude."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("check", help="Validate SKILL.md frontmatter and encoding.")
    sub.add_parser(
        "build",
        help="Build dist/geoscience-spirit.zip (Claude upload) and dist/geoscience_spirit_prompt.md.",
    )

    target_choices = [
        "codex",
        "antigravity-plugin",
        "antigravity",
        "gemini-cli",
        "claude-code",
        *SHARED_PROJECT_TARGETS,
        "project-claude",
    ]

    p_install = sub.add_parser("install", help="Install or update the skill into target environment(s).")
    p_install.add_argument(
        "--target",
        nargs="+",
        choices=target_choices,
        required=True,
        help="Target environment(s) to install into.",
    )
    p_install.add_argument("--project", help="Target project root for project-* targets.")
    p_install.add_argument("--dry-run", action="store_true", help="Print actions without writing files.")

    p_uninstall = sub.add_parser("uninstall", help="Remove the installed skill from target environment(s).")
    p_uninstall.add_argument(
        "--target",
        nargs="+",
        choices=target_choices,
        required=True,
        help="Target environment(s) to remove from.",
    )
    p_uninstall.add_argument("--project", help="Target project root for project-* targets.")
    p_uninstall.add_argument("--dry-run", action="store_true", help="Print actions without deleting files.")

    p_status = sub.add_parser("status", help="Show build status and optional target sync status.")
    p_status.add_argument(
        "--target",
        nargs="*",
        choices=target_choices,
        help="Optional target environment(s) to inspect.",
    )
    p_status.add_argument("--project", help="Target project root for project-* targets.")

    return parser


def main() -> int:
    _configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "check":
            return cmd_check(args)
        if args.command == "build":
            return cmd_build(args)
        if args.command == "install":
            return cmd_install(args)
        if args.command == "uninstall":
            return cmd_uninstall(args)
        if args.command == "status":
            return cmd_status(args)
    except (ValueError, OSError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
