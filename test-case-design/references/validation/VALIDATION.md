# 验证记录

## Unreleased

- [x] 完整模式移除 `状态与依据`，字段为 11 个
- [x] 待确认用例统一用标题 `[待确认]` 标记
- [x] examples 已移除 `状态与依据` 并通过校验
- [x] 已增加覆盖门禁
- [x] 已增加用户旅程用例组织规则
- [x] 契约和专项文档已归入 `references/` 子目录
- [x] 覆盖包具备最小必测、补充项和示例矩阵行
- [x] 新增跨覆盖包组合规则

当前版本：`1.4.0`（正式版）

## 验证结果

- [x] 精简模式：8 个用例字段，只输出用例、极简摘要和未决问题
- [x] 完整模式：12 个用例字段，保留需求来源、UI 模型和覆盖矩阵
- [x] `examples` 已迁移到当前完整字段，校验通过
- [x] `validate_cases.py --mode auto/concise/full` 均已实际测试
- [x] 旧字段、非法状态、空文件和未放入代码块的用例会被拒绝
- [x] `自动化状态` 已从字段和摘要中移除
- [x] WorkBuddy / 豆包上传所需 frontmatter 字段完整
- [x] 发布 zip 由 `package_release.py` 生成，包含 `scripts/` 和 `references/validation/VALIDATION.md`
- [x] `assets/` 已提供需求表格、用例表格和单条用例模板

## 最近校验

```text
examples:
Validation passed: 7 file(s), 66 matrix row(s), 23 case(s).

完整版 26/28:
Validation passed: 2 file(s), 99 matrix row(s), 111 case(s).

精简模式:
Validation passed: 1 file(s), 0 matrix row(s), 1 case(s).
```

历史版本记录见 `CHANGELOG.md`。
