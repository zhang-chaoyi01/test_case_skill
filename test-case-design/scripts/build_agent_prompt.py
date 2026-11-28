from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "agent-prompt.md"
SOURCES = (
    "SKILL.md",
    "SCHEMA.md",
    "references/README.md",
    "METHODS.md",
    "references/data-display.md",
    "references/file-transfer.md",
    "references/navigation-overlay.md",
    "references/accessibility.md",
    "references/platform-i18n.md",
    "SECURITY.md",
    "RELIABILITY.md",
    "checklists/quality.md",
)


def main() -> None:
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

    OUTPUT.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Generated {OUTPUT} ({OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
