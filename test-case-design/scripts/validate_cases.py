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
REQUIRED_REASONS = {"明确需求", "已批准约定", "强制风险", "方法推导", "补充项"}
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
    "执行结果",
)
FULL_CASE_FIELDS = CONCISE_CASE_FIELDS + (
    "覆盖项",
    "需求来源",
    "对象",
)
# 2.4.2 新增字段；历史用例通过 --legacy 豁免此项。
NEW_FIELDS_242 = ("执行结果",)
EXECUTION_RESULTS = {"未执行", "通过", "失败", "阻塞", "跳过"}
# 精简模式必须内嵌机器可读覆盖矩阵，否则无法验证覆盖完整性。
COVERAGE_BLOCK_MARKER = "<!-- COVERAGE_MATRIX_BEGIN"
# 摘要中可自动统计的字段；“识别组件”无法从文档机器统计，不参与校验。
SUMMARY_KEYS = (
    "用例总数", "可执行", "待确认", "正例", "反例",
    "可执行用例", "待确认用例",
    "需求来源", "覆盖矩阵", "必覆盖项",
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


def parse_cases(text: str) -> list[tuple[int, str, str]]:
    cases: list[tuple[int, str, str]] = []
    for match in re.finditer(r"```(?:text|markdown)\s*\n(.*?)```", text, re.S):
        body = match.group(1)
        if "用例描述：" in body:
            line_number = text[: match.start()].count("\n") + 1
            heading = ""
            for line in reversed(text[: match.start()].splitlines()):
                if line.startswith("### "):
                    heading = line[4:].strip()
                    break
            cases.append((line_number, heading, body))
    return cases


DESCRIPTION_MIN_CHARS = 10
DESCRIPTION_RESULT_WORDS = (
    "页面提示",
    "不提交注册",
    "不进入工作台",
    "跳转至",
    "注册成功",
    "页面显示",
    "光标聚焦",
    "被直接拦截",
    "系统生成",
)
DESCRIPTION_PUNCTUATION = "，。；、：！？"


def check_description_quality(cases: list[tuple[int, str, str]]) -> list[str]:
    """Return non-blocking warnings about case description wording."""
    warnings: list[str] = []
    for line_number, _heading, body in cases:
        description = field_value(body, "用例描述").strip()
        if not description:
            continue
        label = f"第 {line_number} 行用例"
        if re.match(r"^\[[^\]]+\]", description):
            warnings.append(
                f"{label}：用例描述使用 [模块] 方括号前缀，"
                "建议用“在注册页……”等自然表达带出页面"
            )
        compact = re.sub(r"\s+", "", description)
        if len(compact) < DESCRIPTION_MIN_CHARS:
            warnings.append(
                f"{label}：用例描述仅 {len(compact)} 字，"
                "疑似标签式短语，建议写成完整场景句"
            )
        if not any(char in description for char in DESCRIPTION_PUNCTUATION):
            warnings.append(f"{label}：用例描述没有中文标点，建议补逗号或句号")
        for word in DESCRIPTION_RESULT_WORDS:
            if word in description:
                warnings.append(
                    f"{label}：用例描述含结果措辞“{word}”，"
                    "结果应只写在“预期结果”字段"
                )
    return warnings


def field_value(body: str, field: str) -> str:
    match = re.search(
        rf"(?m)^{re.escape(field)}：\s*(.+?)\s*$",
        body,
    )
    return match.group(1).strip() if match else ""


def parse_ids(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def parse_summary(text: str) -> dict[str, int]:
    """从摘要代码块读取声明的统计数字。"""
    declared: dict[str, int] = {}
    for match in re.finditer(r"```(?:text|markdown)\s*\n(.*?)```", text, re.S):
        body = match.group(1)
        if "用例描述：" in body:
            continue
        for line in body.splitlines():
            m = re.match(r"^(.+?)：\s*(-?\d+)\s*$", line.strip())
            if m and m.group(1).strip() in SUMMARY_KEYS:
                declared[m.group(1).strip()] = int(m.group(2))
    return declared


def compute_actual_stats(
    cases: list[tuple[int, str, str]],
    matrix_rows: list[MatrixRow],
    source_ids: set[str],
) -> dict[str, int]:
    """从用例和矩阵实测统计数字，不依赖人工填写。"""
    total = len(cases)
    pending = sum(1 for _line, heading, _body in cases if "[待确认]" in heading)
    positive = sum(
        1 for _line, _heading, body in cases
        if field_value(body, "用例性质") == "正例"
    )
    negative = sum(
        1 for _line, _heading, body in cases
        if field_value(body, "用例性质") == "反例"
    )
    required_ids = {row.id for row in matrix_rows if row.required}
    return {
        "用例总数": total,
        "可执行": total - pending,
        "待确认": pending,
        "可执行用例": total - pending,
        "待确认用例": pending,
        "正例": positive,
        "反例": negative,
        "覆盖矩阵": len(matrix_rows),
        "必覆盖项": len(required_ids),
        "需求来源": len(source_ids),
    }


def parse_covers(heading: str) -> list[str]:
    """从用例标题的注释中读取覆盖项，如 <!-- covers: C01, C02 -->。"""
    match = re.search(r"<!--\s*covers:\s*([^>]+?)\s*-->", heading)
    return parse_ids(match.group(1)) if match else []


def load_external_matrix(path: Path) -> tuple[str, list[str]]:
    """Read a standalone matrix file; return its text and any load errors."""
    if not path.exists():
        return "", [f"矩阵文件不存在：{path}"]
    return path.read_text(encoding="utf-8"), []


def detect_mode(
    text: str,
    matrix_rows: list[MatrixRow],
    source_ids: set[str],
    requested_mode: str,
    external_matrix: bool = False,
) -> str:
    """Resolve auto mode without treating a hidden concise matrix as full output."""
    if requested_mode != "auto":
        return requested_mode
    if external_matrix or COVERAGE_BLOCK_MARKER in text:
        return "concise"
    return "full" if (matrix_rows or source_ids) else "concise"


def collect_covered_ids(
    cases: list[tuple[int, str, str]], mode: str, legacy: bool
) -> set[str]:
    covered: set[str] = set()
    for _line, heading, body in cases:
        if mode == "full":
            covered.update(parse_ids(field_value(body, "覆盖项")))
        elif not legacy:
            covered.update(parse_covers(heading))
    return covered


SUMMARY_FENCE_RE = re.compile(
    r"(?P<prefix>```(?:text|markdown)\s*\n)(?P<body>.*?)(?P<suffix>```)",
    re.S,
)


def fix_summary_file(
    path: Path,
    requested_mode: str,
    legacy: bool,
    matrix_path: Path | None = None,
) -> tuple[bool, str]:
    text = path.read_text(encoding="utf-8")
    matrix_text, load_errors = load_external_matrix(matrix_path) if matrix_path else (text, [])
    if load_errors:
        return False, load_errors[0]
    matrix_rows, _errors = parse_matrix(matrix_text)
    source_ids = parse_source_ids(text) | parse_source_ids(matrix_text)
    cases = parse_cases(text)
    actual = compute_actual_stats(cases, matrix_rows, source_ids)
    changed = 0

    def replace_block(match: re.Match[str]) -> str:
        nonlocal changed
        body = match.group("body")
        if "用例描述：" in body:
            return match.group(0)
        for key in SUMMARY_KEYS:
            pattern = rf"(?m)^({re.escape(key)}：)\s*-?\d+\s*$"
            body, count = re.subn(pattern, rf"\g<1>{actual[key]}", body)
            changed += count
        return match.group("prefix") + body + match.group("suffix")

    updated = SUMMARY_FENCE_RE.sub(replace_block, text)
    if changed == 0:
        return False, "未找到可更新的摘要块"
    if updated == text:
        return True, "摘要已是最新"
    path.write_text(updated, encoding="utf-8")
    return True, f"已更新 {changed} 个摘要数字"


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


def validate_file(
    path: Path,
    requested_mode: str = "auto",
    legacy: bool = False,
    matrix_path: Path | None = None,
) -> tuple[int, int, list[str]]:
    text = path.read_text(encoding="utf-8")
    matrix_text, load_errors = load_external_matrix(matrix_path) if matrix_path else (text, [])
    if load_errors:
        return 0, 0, load_errors
    matrix_rows, errors = parse_matrix(matrix_text)
    matrix_ids = {row.id for row in matrix_rows}
    required_ids = {row.id for row in matrix_rows if row.required}
    source_ids = parse_source_ids(text) | parse_source_ids(matrix_text)
    covered_ids: set[str] = set()
    cases = parse_cases(text)

    mode = detect_mode(text, matrix_rows, source_ids, requested_mode, bool(matrix_path))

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

    for line_number, _heading, body in cases:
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
            if legacy and field in NEW_FIELDS_242:
                continue
            if not re.search(rf"(?m)^{re.escape(field)}：", body):
                errors.append(f"{case_label}：缺少字段 {field}")

        if not is_old:
            nature = field_value(body, "用例性质")
            if nature not in {"正例", "反例"}:
                errors.append(f"{case_label}：无效用例性质 {nature!r}")

            priority = field_value(body, "优先级")
            if priority not in {"P0", "P1", "P2"}:
                errors.append(f"{case_label}：无效优先级 {priority!r}")

            if not legacy:
                execution = field_value(body, "执行结果")
                if execution not in EXECUTION_RESULTS:
                    errors.append(f"{case_label}：无效执行结果 {execution!r}")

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
            coverage_field = "覆盖项"
            source_field = "需求来源"
            required_fields = ("对象",)
        else:
            coverage_field = None
            source_field = None
            required_fields = ()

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

    # 精简输出仍须完成覆盖门禁：矩阵可内嵌，也可用 --matrix-file 外置。
    if mode == "concise" and cases and not legacy:
        matrix_ready = bool(matrix_path) or COVERAGE_BLOCK_MARKER in text
        if not matrix_ready:
            errors.append(
                "精简模式存在用例但没有覆盖矩阵："
                f"请在文档中加入 {COVERAGE_BLOCK_MARKER} 注释块，"
                "或用 --matrix-file 指定独立矩阵文件；"
                "每条用例标题仍需标注 <!-- covers: Cxx -->"
            )
        else:
            if not matrix_rows:
                origin = "外部矩阵文件" if matrix_path else "内嵌覆盖矩阵注释块"
                errors.append(f"精简模式{origin}未解析到有效矩阵行")
            for line_number, heading, body in cases:
                case_covers = parse_covers(heading)
                if not case_covers:
                    errors.append(
                        f"第 {line_number} 行用例：精简模式缺少 <!-- covers: Cxx --> 标注"
                    )
                covered_ids.update(case_covers)
                for coverage_id in case_covers:
                    if coverage_id not in matrix_ids:
                        errors.append(
                            f"第 {line_number} 行用例：未定义覆盖项 {coverage_id}"
                        )
            missing = sorted(required_ids - covered_ids)
            if cases and missing:
                errors.append(f"必覆盖项未被用例引用：{', '.join(missing)}")

    if mode == "full":
        missing = sorted(required_ids - covered_ids)
        if cases and missing:
            errors.append(f"必覆盖项未被用例引用：{', '.join(missing)}")

    # 摘要数字由脚本实测比对，防止手工填写与正文不一致。
    declared = parse_summary(text)
    if declared:
        actual = compute_actual_stats(cases, matrix_rows, source_ids)
        for key, value in declared.items():
            if value < 0:
                errors.append(f"摘要数字不能为负：{key} 声明 {value}")
            elif value != actual.get(key):
                errors.append(
                    f"摘要数字不符：{key} 声明 {value}，实际 {actual.get(key)}"
                )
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
        default=["assets/registration-form-example.md"],
        help="Markdown files or directories. Defaults to the registration example.",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "concise", "full"),
        default="auto",
        help="Validation mode. concise checks fields, embedded matrix and summary numbers; full also checks source table and traceability.",
    )
    parser.add_argument(
        "--legacy",
        action="store_true",
        help="Skip embedded-matrix requirement for legacy concise files; summary numbers are still verified.",
    )
    parser.add_argument(
        "--matrix-file",
        type=Path,
        help="Standalone coverage matrix file for concise output; avoids hidden comments in the case document.",
    )
    parser.add_argument(
        "--fix-summary",
        action="store_true",
        help="Rewrite summary numbers from measured case and matrix data before validation.",
    )
    args = parser.parse_args()

    if args.matrix_file and not args.matrix_file.exists():
        print(f"矩阵文件不存在：{args.matrix_file}", file=sys.stderr)
        return 1

    missing = [raw for raw in args.paths if not Path(raw).exists()]
    if missing:
        print("输入路径不存在：" + ", ".join(missing), file=sys.stderr)
        return 1

    files = discover(args.paths)
    if not files:
        print("No Markdown files found.", file=sys.stderr)
        return 1
    if args.matrix_file and len(files) != 1:
        print("--matrix-file 只能对应一个用例文件，请单独指定路径。", file=sys.stderr)
        return 1

    if args.fix_summary:
        fix_errors: list[str] = []
        for path in files:
            fixed, message = fix_summary_file(
                path, args.mode, args.legacy, args.matrix_file
            )
            if fixed:
                print(f"{path}: {message}")
            else:
                fix_errors.append(f"{path}: {message}")
        if fix_errors:
            for error in fix_errors:
                print(f"- {error}", file=sys.stderr)
            return 1

    total_rows = 0
    total_cases = 0
    all_errors: list[str] = []
    all_warnings: list[str] = []
    for path in files:
        rows, cases, errors = validate_file(
            path, args.mode, args.legacy, args.matrix_file
        )
        total_rows += rows
        total_cases += cases
        all_errors.extend(f"{path}: {error}" for error in errors)
        parsed_cases = parse_cases(path.read_text(encoding="utf-8"))
        all_warnings.extend(
            f"{path}: {warning}"
            for warning in check_description_quality(parsed_cases)
        )

    if all_warnings:
        shown = all_warnings[:10]
        print(f"Description warnings ({len(all_warnings)}, non-blocking):")
        for warning in shown:
            print(f"- {warning}")
        if len(all_warnings) > len(shown):
            print(f"- 另有 {len(all_warnings) - len(shown)} 条未展示")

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
