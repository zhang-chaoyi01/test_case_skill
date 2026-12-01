from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
DIST = REPO / "dist"
EXCLUDED_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db"}
ZIP_PREFIX = "ui-testcase-coverage-designer/"


def read_version() -> str:
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    match = re.search(
        r'(?ms)^metadata:\s*\n(?:(?:[ \t]+[^\n]*)\n?)*?'
        r'[ \t]+version:\s*"([^"]+)"',
        text,
    )
    if not match:
        raise SystemExit("SKILL.md metadata 中找不到 version")
    return match.group(1)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def require_text(path: Path, value: str, label: str, errors: list[str]) -> None:
    if not path.exists():
        errors.append(f"{path}: 文件不存在")
        return
    if value not in read(path):
        errors.append(f"{path}: 缺少{label} {value!r}")


def check_source(version: str, errors: list[str]) -> None:
    skill = ROOT / "SKILL.md"
    require_text(skill, f'version: "{version}"', "版本号", errors)

    root_readme = REPO / "README.md"
    for value, label in (
        (f"version-{version}-", "版本徽章"),
        (f"/releases/tag/v{version}", "Release 链接"),
        (f"/releases/download/v{version}/", "下载链接"),
        (f"test-case-design-skill-v{version}.zip", "压缩包文件名"),
        (f"当前版本：`{version}`", "当前版本"),
    ):
        require_text(root_readme, value, label, errors)

    require_text(ROOT / "README.md", f"当前版本：`{version}`", "当前版本", errors)
    require_text(ROOT / "agent-prompt-lite.md", f"版本：`{version}`", "版本", errors)
    require_text(ROOT / "CHANGELOG.md", f"## {version} ", "版本记录", errors)


def child_env() -> dict[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def check_agent_prompt(errors: list[str]) -> None:
    script = ROOT / "scripts" / "build_agent_prompt.py"
    result = subprocess.run(
        [sys.executable, str(script), "--check"],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=child_env(),
        capture_output=True,
    )
    if result.returncode != 0:
        detail = (result.stdout + result.stderr).strip()
        errors.append(f"agent-prompt.md 未同步：{detail}")


def check_description_legacy(errors: list[str]) -> None:
    """每次发布自检都跑旧描述抽查，确认描述规则改动后没有残留。"""
    script = ROOT / "scripts" / "check_description_legacy.py"
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=child_env(),
        capture_output=True,
    )
    if result.returncode != 0:
        detail = (result.stdout + result.stderr).strip()
        errors.append(f"check_description_legacy.py 未通过：{detail}")
    else:
        summary = result.stdout.strip().splitlines()
        print("[check_description_legacy.py] " + (summary[-1] if summary else "通过"))


def source_files() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in EXCLUDED_NAMES for part in relative.parts):
            continue
        files[relative.as_posix()] = path.read_bytes()
    return files


def check_dist(version: str, errors: list[str]) -> None:
    notes = DIST / f"release-notes-v{version}.md"
    archive_path = DIST / f"test-case-design-skill-v{version}.zip"
    if not notes.exists():
        errors.append(f"{notes}: 发布说明不存在")
    if not archive_path.exists():
        errors.append(f"{archive_path}: 发布包不存在")
        return

    with zipfile.ZipFile(archive_path) as archive:
        names = set(archive.namelist())
        required = {
            "SKILL.md",
            "README.md",
            "CHANGELOG.md",
            "agent-prompt.md",
            "agent-prompt-lite.md",
            "references/SCHEMA.md",
            "scripts/validate_cases.py",
            "scripts/build_agent_prompt.py",
            "scripts/check_release.py",
            "scripts/check_description_legacy.py",
            "scripts/export_csv.py",
        }
        for relative in sorted(required):
            if ZIP_PREFIX + relative not in names:
                errors.append(f"{archive_path}: 缺少 {relative}")
        for name in sorted(names):
            if name.endswith("/"):
                continue
            relative = name.removeprefix(ZIP_PREFIX)
            if relative.startswith(("agents/", "examples/", "checklists/", "packs/")):
                errors.append(f"{archive_path}: 包含已删除目录 {relative}")
            if len(relative.split("/")) > 2:
                errors.append(
                    f"{archive_path}: 目录层级超限 {relative}"
                    "（技能市场仅支持 根目录/二级目录/文件）"
                )

        zip_skill = archive.read(ZIP_PREFIX + "SKILL.md").decode("utf-8")
        if f'version: "{version}"' not in zip_skill:
            errors.append(f"{archive_path}: SKILL.md 版本与 {version} 不一致")

        expected = source_files()
        actual = {
            name.removeprefix(ZIP_PREFIX): archive.read(name)
            for name in names
            if not name.endswith("/") and name.startswith(ZIP_PREFIX)
        }
        missing = sorted(set(expected) - set(actual))
        extra = sorted(set(actual) - set(expected))
        changed = sorted(
            relative
            for relative in set(expected) & set(actual)
            if expected[relative] != actual[relative]
        )
        if missing:
            errors.append(f"{archive_path}: 缺少源文件 {', '.join(missing)}")
        if extra:
            errors.append(f"{archive_path}: 包含源文件之外的文件 {', '.join(extra)}")
        if changed:
            errors.append(f"{archive_path}: 文件内容未同步 {', '.join(changed)}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Preflight version, generated prompt and release package checks."
    )
    parser.add_argument(
        "--version",
        help="Expected version; defaults to SKILL.md version",
    )
    parser.add_argument(
        "--skip-dist",
        action="store_true",
        help="Only check source files; skip dist zip and release notes.",
    )
    args = parser.parse_args()

    version = read_version()
    errors: list[str] = []
    if args.version and args.version != version:
        errors.append(
            f"版本不一致：参数 {args.version}，SKILL.md {version}"
        )

    check_source(version, errors)
    check_agent_prompt(errors)
    check_description_legacy(errors)
    if not args.skip_dist:
        check_dist(version, errors)

    if errors:
        print(f"Release check failed with {len(errors)} error(s):", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Release check passed: v{version}")
    if args.skip_dist:
        print("Skipped dist package checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
