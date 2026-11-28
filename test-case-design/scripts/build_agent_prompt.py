from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "agent-prompt.md"
SOURCES = (
    "SKILL.md",
    "references/SCHEMA.md",
    "references/README.md",
    "references/methods/METHODS.md",
    "references/packs/data-display.md",
    "references/packs/file-transfer.md",
    "references/packs/navigation-overlay.md",
    "references/packs/accessibility.md",
    "references/packs/platform-i18n.md",
    "references/security/SECURITY.md",
    "references/reliability/RELIABILITY.md",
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
