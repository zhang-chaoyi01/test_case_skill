from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


MATRIX_COLUMNS = {
    "id",
    "method",
    "target",
    "description",
    "required",
    "required_reason",
    "source_refs",
    "component_id",
}
REQUIRED_REASONS = {"明确需求", "已批准约定", "强制风险", "补充项"}
METHOD_FIELDS = {
    "等价类": ("class_type",),
    "边界值": ("boundary_type",),
    "判定表": ("rule_id", "condition_combo", "expected"),
    "状态迁移": ("from_state", "event", "to_state", "allowed"),
    "场景法": ("flow_type",),
    "错误推测": ("experience_type",),
    "正交/组合": ("factors", "levels", "orthogonal_row"),
    "安全测试": ("attack_type",),
    "异常/容错": ("failure_type",),
}
# 1.3.4 之前的旧字段，只用于历史样例兼容；正式输出不得使用。
OLD_CASE_FIELDS = (
    "用例描述",
    "执行状态",
    "依据类型",
    "覆盖项（coverage_ids）",
    "平台/组件",
    "需求来源编号",
    "执行方式",
    "重要性",
    "类型",
    "需求依据",
    "前置条件",
    "测试数据",
    "操作步骤",
    "预期结果",
    "后置条件",
    "清理方式",
    "生成方式",
    "设计人",
)
CONCISE_CASE_FIELDS = (
    "用例描述",
    "用例性质",
    "优先级",
    "前置条件",
    "测试数据",
    "操作步骤",
    "预期结果",
    "后置与清理",
)
FULL_CASE_FIELDS = CONCISE_CASE_FIELDS + (
    "状态与依据",
    "覆盖项",
    "需求来源",
    "对象",
)


@dataclass(frozen=True)
class MatrixRow:
    id: str
    method: str
    required: bool
    required_reason: str
    source_refs: str


def split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse_matrix(text: str) -> tuple[list[MatrixRow], list[str]]:
    rows: list[MatrixRow] = []
    errors: list[str] = []
    lines = text.splitlines()
    seen_headers: set[tuple[str, ...]] = set()

    for index, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        cells = split_row(line)
        normalized = tuple(cell.strip("`").lower() for cell in cells)
        if not MATRIX_COLUMNS.issubset(set(normalized)):
            continue
        if normalized in seen_headers:
            continue
        seen_headers.add(normalized)
        positions = {name: normalized.index(name) for name in MATRIX_COLUMNS}

        for row_number, row_line in enumerate(lines[index + 2 :], start=index + 3):
            if not row_line.lstrip().startswith("|"):
                break
            values = split_row(row_line)
            if len(values) < len(cells):
                errors.append(
                    f"第 {row_number} 行：矩阵列数少于表头 "
                    f"({len(values)} < {len(cells)})"
                )
                continue
            row_id = values[positions["id"]].strip("` ")
            required_value = values[positions["required"]].lower()
            method = values[positions["method"]].strip()
            reason = values[positions["required_reason"]].strip()
            source_refs = values[positions["source_refs"]].strip()
            if required_value not in {"true", "false"}:
                errors.append(
                    f"第 {row_number} 行：required 必须是 true 或 false"
                )
                continue
            required = required_value == "true"
            if reason not in REQUIRED_REASONS:
                errors.append(
                    f"第 {row_number} 行：无效 required_reason：{reason}"
                )
            if required and reason == "补充项":
                errors.append(
                    f"第 {row_number} 行：required: true 不能使用“补充项”"
                )
            if not required and reason != "补充项":
                errors.append(
                    f"第 {row_number} 行：required: false 应使用“补充项”"
                )
            if required and not source_refs:
                errors.append(
                    f"第 {row_number} 行：必测项缺少 source_refs"
                )
            method_fields = METHOD_FIELDS.get(method)
            if method_fields:
                header_values = set(normalized)
                row_text = " ".join(values)
                has_named_columns = all(field in header_values for field in method_fields)
                has_combined_fields = all(field in row_text for field in method_fields)
                if not has_named_columns and not has_combined_fields:
                    errors.append(
                        f"第 {row_number} 行：方法“{method}”缺少字段 "
                        f"{', '.join(method_fields)}"
                    )
            rows.append(
                MatrixRow(
                    id=row_id,
                    method=method,
                    required=required,
                    required_reason=reason,
                    source_refs=source_refs,
                )
            )

    ids = [row.id for row in rows]
    duplicates = sorted({item for item in ids if ids.count(item) > 1})
    if duplicates:
        errors.append(f"矩阵 ID 重复：{', '.join(duplicates)}")
    return rows, errors


def parse_cases(text: str) -> list[tuple[int, str]]:
    cases: list[tuple[int, str]] = []
    for match in re.finditer(r"```(?:text|markdown)\s*\n(.*?)```", text, re.S):
        body = match.group(1)
        if "用例描述：" in body:
            line_number = text[: match.start()].count("\n") + 1
            cases.append((line_number, body))
    return cases


def field_value(body: str, field: str) -> str:
    match = re.search(
        rf"(?m)^{re.escape(field)}：\s*(.+?)\s*$",
        body,
    )
    return match.group(1).strip() if match else ""


def parse_ids(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def parse_source_ids(text: str) -> set[str]:
    ids: set[str] = set()
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = split_row(line)
        if cells and re.fullmatch(r"R\d{2,}", cells[0]):
            ids.add(cells[0])
    return ids


def source_tokens(value: str) -> list[str]:
    return re.findall(r"\bR\d{2,}\b", value)


def validate_file(path: Path, requested_mode: str = "auto") -> tuple[int, int, list[str]]:
    text = path.read_text(encoding="utf-8")
    matrix_rows, errors = parse_matrix(text)
    matrix_ids = {row.id for row in matrix_rows}
    required_ids = {row.id for row in matrix_rows if row.required}
    source_ids = parse_source_ids(text)
    covered_ids: set[str] = set()
    cases = parse_cases(text)

    mode = requested_mode
    if mode == "auto":
        mode = "full" if (matrix_rows or source_ids) else "concise"

    if "用例标题：" in text:
        errors.append("检测到旧字段“用例标题”，1.3.4 起须改为“用例描述”")
    if "用例描述：" in text and not cases:
        errors.append(
            "存在“用例描述：”字段但未解析到用例："
            "用例必须放在 ```text 或 ```markdown 代码块中"
        )
    if not cases and not matrix_rows:
        errors.append("文件中没有可解析的覆盖矩阵或用例")

    if mode == "full":
        if cases and not matrix_rows:
            errors.append("完整模式存在用例但没有可解析的覆盖矩阵")
        if cases and not source_ids:
            errors.append("完整模式存在用例但没有可解析的需求来源表")
        for row in matrix_rows:
            for source_id in source_tokens(row.source_refs):
                if source_id not in source_ids:
                    errors.append(
                        f"矩阵 {row.id}：引用了未定义来源 {source_id}"
                    )

    for line_number, body in cases:
        case_label = f"第 {line_number} 行用例"
        is_old = bool(re.search(r"(?m)^执行状态：", body))
        is_full = mode == "full"

        if is_old:
            fields = OLD_CASE_FIELDS
        elif is_full:
            fields = FULL_CASE_FIELDS
        else:
            fields = CONCISE_CASE_FIELDS

        for field in fields:
            if not re.search(rf"(?m)^{re.escape(field)}：", body):
                errors.append(f"{case_label}：缺少字段 {field}")

        if not is_old:
            nature = field_value(body, "用例性质")
            if nature not in {"正例", "反例"}:
                errors.append(f"{case_label}：无效用例性质 {nature!r}")

            priority = field_value(body, "优先级")
            if priority not in {"P0", "P1", "P2"}:
                errors.append(f"{case_label}：无效优先级 {priority!r}")

        if is_old:
            status = field_value(body, "执行状态")
            if status not in {"可执行", "待确认"}:
                errors.append(f"{case_label}：无效执行状态 {status!r}")
            if field_value(body, "类型") != "UI":
                errors.append(f"{case_label}：类型必须是 UI")

            coverage_field = "覆盖项（coverage_ids）"
            source_field = "需求来源编号"
            required_fields = ("平台/组件", "后置条件", "清理方式")
        elif is_full:
            status_raw = field_value(body, "状态与依据")
            if status_raw in {"可执行-需求原文", "可执行-项目约定"}:
                status = "可执行"
            elif status_raw == "待确认":
                status = "待确认"
            else:
                status = ""
                errors.append(f"{case_label}：无效状态与依据 {status_raw!r}")

            coverage_field = "覆盖项"
            source_field = "需求来源"
            required_fields = ("对象", "后置与清理")
        else:
            status = "可执行"
            coverage_field = None
            source_field = None
            required_fields = ("后置与清理",)

        if is_full and status == "可执行" and "待确认" in body:
            errors.append(f"{case_label}：可执行用例仍包含“待确认”")

        if is_full:
            coverage_ids = parse_ids(field_value(body, coverage_field))
            if not coverage_ids:
                errors.append(f"{case_label}：覆盖项为空")
            covered_ids.update(coverage_ids)
            for coverage_id in coverage_ids:
                if coverage_id not in matrix_ids:
                    errors.append(f"{case_label}：未定义覆盖项 {coverage_id}")

            source_refs = field_value(body, source_field)
            tokens = source_tokens(source_refs)
            if not tokens:
                errors.append(f"{case_label}：缺少有效 R 编号")
            for source_id in tokens:
                if source_id not in source_ids:
                    errors.append(f"{case_label}：引用了未定义来源 {source_id}")

        for field in required_fields:
            if not field_value(body, field):
                errors.append(f"{case_label}：{field} 不能为空")

    if mode == "full":
        missing = sorted(required_ids - covered_ids)
        if cases and missing:
            errors.append(f"必覆盖项未被用例引用：{', '.join(missing)}")
    return len(matrix_rows), len(cases), errors


def discover(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw_path in paths:
        path = Path(raw_path)
        if path.is_dir():
            files.extend(
                sorted(
                    p for p in path.glob("*.md")
                    if p.name.lower() != "readme.md"
                )
            )
        else:
            files.append(path)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate UI case coverage matrices and case blocks."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["examples"],
        help="Markdown files or directories. Defaults to examples.",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "concise", "full"),
        default="auto",
        help="Validation mode. auto detects full when a matrix/source table exists.",
    )
    args = parser.parse_args()

    missing = [raw for raw in args.paths if not Path(raw).exists()]
    if missing:
        print("输入路径不存在：" + ", ".join(missing), file=sys.stderr)
        return 1

    files = discover(args.paths)
    if not files:
        print("No Markdown files found.", file=sys.stderr)
        return 1

    total_rows = 0
    total_cases = 0
    all_errors: list[str] = []
    for path in files:
        rows, cases, errors = validate_file(path, args.mode)
        total_rows += rows
        total_cases += cases
        all_errors.extend(f"{path}: {error}" for error in errors)

    if all_errors:
        print(f"Validation failed with {len(all_errors)} error(s):")
        for error in all_errors:
            print(f"- {error}")
        return 1

    print(
        f"Validation passed: {len(files)} file(s), "
        f"{total_rows} matrix row(s), {total_cases} case(s)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
