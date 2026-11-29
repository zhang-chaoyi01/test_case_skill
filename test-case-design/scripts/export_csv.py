#!/usr/bin/env python3
"""把 Markdown 用例文档导出为 CSV。

用法：
    python scripts/export_csv.py <用例文档.md> [更多.md ...]
    python scripts/export_csv.py --matrix-file <矩阵文件> --output-dir <目录> <用例文档.md>

约定：
- 默认先校验源用例；未通过时拒绝导出，`--force` 可跳过
- 输出文件与源文档同名、同目录（除非 --output-dir 指定），后缀 .csv
- 编码 UTF-8 BOM，Excel 直接打开不乱码
- 精简输出：用例编号 + 8 字段；完整输出：用例编号 + 11 字段
- 用例编号取自三级标题；`[待确认]` 标记并入编号列
- 多行字段保留原编号与单元格内换行；危险公式前缀加单引号，防止 Excel 执行
- 不修改源 Markdown，可反复运行
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

from validate_cases import validate_file

# 这 8 个字段与 validate_cases.CONCISE_CASE_FIELDS 一致
CASE_FIELDS = (
    "用例描述", "用例性质", "优先级", "前置条件",
    "测试数据", "操作步骤", "预期结果", "执行结果",
)
# 完整输出额外字段；保留顺序与 SCHEMA 一致
EXTRA_FIELDS = ("覆盖项", "需求来源", "对象")
# 历史字段：识别后忽略，不能并入前一个字段
IGNORED_FIELDS = ("后置与清理", "严重级别")
NUMBERED_FIELDS = ("前置条件", "操作步骤", "预期结果")

DANGEROUS_PREFIXES = ("=", "+", "-", "@")


def safe_cell(value: str) -> str:
    """Prevent spreadsheet formula execution while keeping the original text visible."""
    if value.startswith(DANGEROUS_PREFIXES):
        return "'" + value
    return value

FIELD_LINE_RE = re.compile(r"^([\u4e00-\u9fa5]+)：")


def parse_case_body(body: str) -> dict[str, str]:
    """从用例代码块提取字段；多行字段保留换行与原编号。"""
    lines = body.splitlines()
    fields: dict[str, str] = {}
    current: str | None = None
    buffer: list[str] = []

    def flush() -> None:
        if current is not None:
            value = "\n".join(buffer).strip()
            if current in NUMBERED_FIELDS:
                # 兼容旧用例把 1. 2. 3. 用两个空格写在同一行的情况
                value = re.sub(r"(?<=\S)[ \t]{2,}(?=\d+\.\s)", "\n", value)
            fields[current] = value

    for line in lines:
        match = FIELD_LINE_RE.match(line)
        field = match.group(1) if match else None
        if field in IGNORED_FIELDS:
            flush()
            current = None
            buffer = []
        elif field in CASE_FIELDS + EXTRA_FIELDS:
            flush()
            current = field
            # 去掉字段名与冒号，保留同一行的首个值（如 "操作步骤：1. 打开首页"）
            first_value = line.split("：", 1)[1].strip()
            buffer = [first_value] if first_value else []
        elif current is not None:
            buffer.append(line)
    flush()
    return fields


def case_id_from_heading(heading: str) -> str:
    """把 '### TC-001 [待确认] <!-- covers: C01 -->' 归一为编号列。

    去掉 Markdown 内部的 covers 注释；保留 [待确认] 标记。
    """
    cleaned = re.sub(r"<!--.*?-->", "", heading).strip()
    return cleaned or "(无编号)"


def extract_cases(text: str) -> list[tuple[str, dict[str, str]]]:
    """返回 (用例编号, 字段字典) 列表，顺序与文档一致。"""
    cases: list[tuple[str, dict[str, str]]] = []
    for match in re.finditer(r"```(?:text|markdown)\s*\n(.*?)```", text, re.S):
        body = match.group(1)
        if "用例描述：" not in body:
            continue
        heading = ""
        for line in reversed(text[: match.start()].splitlines()):
            if line.startswith("### "):
                heading = line[4:].strip()
                break
        cases.append((case_id_from_heading(heading), parse_case_body(body)))
    return cases


def validate_source(
    source: Path, matrix_path: Path | None, legacy: bool
) -> list[str]:
    _rows, _cases, errors = validate_file(source, "auto", legacy, matrix_path)
    return errors


def export_csv(
    source: Path,
    output_dir: Path | None = None,
    matrix_path: Path | None = None,
    legacy: bool = False,
    force: bool = False,
) -> tuple[Path, int]:
    if not force:
        errors = validate_source(source, matrix_path, legacy)
        if errors:
            raise ValueError("源用例未通过校验：\n" + "\n".join(f"- {error}" for error in errors))

    text = source.read_text(encoding="utf-8")
    cases = extract_cases(text)
    if not cases:
        raise ValueError(f"未找到用例块：{source}")

    target_dir = output_dir or source.parent
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"{source.stem}.csv"

    has_full_fields = any(
        any(field in fields for field in EXTRA_FIELDS)
        for _case_id, fields in cases
    )
    output_fields = CASE_FIELDS + (EXTRA_FIELDS if has_full_fields else ())
    columns = ("用例编号",) + output_fields

    with target.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\r\n")
        writer.writeheader()
        for case_id, fields in cases:
            row = {"用例编号": safe_cell(case_id)}
            row.update({key: safe_cell(fields.get(key, "")) for key in output_fields})
            writer.writerow(row)
    return target, len(cases)


def main() -> int:
    parser = argparse.ArgumentParser(description="Markdown 用例文档 → CSV（精简 8 字段 / 完整 11 字段）")
    parser.add_argument("sources", nargs="+", type=Path, help="一个或多个用例 .md 文件")
    parser.add_argument("--output-dir", type=Path, help="CSV 输出目录（默认与源文件同目录）")
    parser.add_argument("--matrix-file", type=Path, help="外置矩阵文件；用于校验精简用例")
    parser.add_argument("--legacy", action="store_true", help="校验历史精简用例时跳过矩阵要求")
    parser.add_argument("--force", action="store_true", help="跳过源用例校验，直接导出")
    args = parser.parse_args()

    total = 0
    for source in args.sources:
        if not source.is_file():
            print(f"文件不存在：{source}", file=sys.stderr)
            return 1
        try:
            target, count = export_csv(
                source,
                args.output_dir,
                args.matrix_file,
                args.legacy,
                args.force,
            )
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(f"已导出 {count} 条：{target}")
        total += count
    print(f"合计 {total} 条")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
