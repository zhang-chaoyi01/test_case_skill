#!/usr/bin/env python3
"""抽查 skill 文档中是否残留旧式用例描述或旧规则表述。

用法：
    python scripts/check_description_legacy.py [目录]

默认扫描脚本所在 skill 根目录的所有 .md 文件。
CHANGELOG.md 中的历史条目默认跳过（它们记录旧规则是合理的）。
本脚本只读，不修改任何文件。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_cases import (  # noqa: E402
    DESCRIPTION_MIN_CHARS,
    DESCRIPTION_PUNCTUATION,
    DESCRIPTION_RESULT_WORDS,
)

ROOT = Path(__file__).resolve().parent.parent
SKIP_FILES = {"CHANGELOG.md"}
OLD_RULE_PATTERN = "页面 + 条件 + 操作 + 可观察结果"


def check_file(path: Path) -> list[tuple[int, str, str]]:
    hits: list[tuple[int, str, str]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if "用例描述：" in line:
            value = line.split("用例描述：", 1)[1].strip()
            if not value:  # 模板空字段，不是旧式描述
                continue
            if re.match(r"^\[[^\]]+\]", value):
                hits.append((number, "方括号模块前缀", value))
            compact = re.sub(r"\s+", "", value)
            if len(compact) < DESCRIPTION_MIN_CHARS:
                hits.append((number, f"少于 {DESCRIPTION_MIN_CHARS} 字", value))
            if not any(ch in value for ch in DESCRIPTION_PUNCTUATION):
                hits.append((number, "无中文标点", value))
            for word in DESCRIPTION_RESULT_WORDS:
                if word in value:
                    hits.append((number, f"结果措辞“{word}”", value))
                    break
        if OLD_RULE_PATTERN in line:
            hits.append((number, "旧规则表述", line.strip()))
    return hits


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    if not target.is_dir():
        print(f"目录不存在：{target}", file=sys.stderr)
        return 1

    files = sorted(
        p for p in target.rglob("*.md")
        if p.name not in SKIP_FILES and "__pycache__" not in p.parts
    )
    total: list[tuple[str, int, str, str]] = []
    for path in files:
        for number, kind, value in check_file(path):
            total.append((str(path.relative_to(target)), number, kind, value))

    if not total:
        print(f"抽查通过：扫描 {len(files)} 个 Markdown 文件，未发现旧式描述。")
        return 0

    print(f"发现 {len(total)} 处疑似旧式描述（扫描 {len(files)} 个文件）：")
    for relative, number, kind, value in total:
        print(f"- {relative}:{number}  [{kind}]  {value[:100]}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
