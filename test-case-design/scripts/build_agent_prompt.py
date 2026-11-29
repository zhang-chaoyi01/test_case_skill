from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "agent-prompt.md"
SOURCES = (
    "SKILL.md",
    "references/SCHEMA.md",
    "references/README.md",
    "references/METHODS.md",
    "references/packs/data-display.md",
    "references/packs/file-transfer.md",
    "references/packs/navigation-overlay.md",
    "references/packs/accessibility.md",
    "references/packs/platform-i18n.md",
    "references/SECURITY.md",
    "references/RELIABILITY.md",
)


def render() -> str:
    source_list = "、".join(SOURCES)
    parts = [
        "# 通用 UI 测试用例设计 Skill · 单文件版",
        "",
        f"> 本文件由 {source_list} 合并生成。",
        "",
        "---",
    ]

    for relative_path in SOURCES:
        content = (ROOT / relative_path).read_text(encoding="utf-8").strip()
        parts.extend(("", content, "", "---"))

    return "\n".join(parts) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate or check the single-file Agent prompt."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Fail if agent-prompt.md is missing or differs from the generated content.",
    )
    args = parser.parse_args()

    content = render()
    if args.check:
        if not OUTPUT.exists():
            print(f"ERROR: {OUTPUT} does not exist", file=sys.stderr)
            return 1
        current = OUTPUT.read_text(encoding="utf-8")
        if current != content:
            print(
                "ERROR: agent-prompt.md is out of date; run "
                "python scripts/build_agent_prompt.py",
                file=sys.stderr,
            )
            return 1
        print("agent-prompt.md is up to date.")
        return 0

    OUTPUT.write_text(content, encoding="utf-8")
    print(f"Generated {OUTPUT} ({OUTPUT.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
