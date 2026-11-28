# 通用 UI 测试用例设计 Skill

从 Web 页面需求生成可执行、可追溯的 UI 测试用例。

当前完整支持 Web、响应式 Web 和移动 Web；原生桌面与原生移动应用不在当前版本范围。

## 能力

- 提取页面、字段、动作、状态、流程和需求来源
- 使用等价类、边界值、判定表、状态迁移、场景法、错误推测和正交组合设计覆盖
- 通过覆盖项编号把用例追溯到矩阵
- 完整模式用 `状态与依据` 区分可执行与待确认内容
- 标注正例/反例和优先级
- 按页面风险选择性补充 UI 安全与容错用例
- 按组件加载表格、文件传输、导航/浮层、可访问性和多端/国际化覆盖包
- 记录需求来源、后置与清理方式

不用于纯接口、性能或专业安全测试。

## 文件说明

```text
SKILL.md                         技能主说明和输出契约
agents/openai.yaml               Codex UI 元数据
METHODS.md                       测试设计方法操作卡
references/schema.md             统一 UI 模型、矩阵和用例契约
references/data-display.md       表格、列表、筛选、排序和分页
references/file-transfer.md      上传、下载、导入和导出
references/navigation-overlay.md 弹窗、抽屉、菜单和导航
references/accessibility.md      键盘、焦点、读屏和视觉可访问性
references/platform-i18n.md      多端、响应式、语言、时区和 RTL
SECURITY.md                      按需触发的 UI 层安全测试
RELIABILITY.md                   按需触发的异常/容错测试
agent-prompt.md                  通用单文件完整版
agent-prompt-lite.md             小上下文精简版
AGENT_COMPATIBILITY.md           各 Agent 接入方式
scripts/build_agent_prompt.py    生成完整单文件版（仅源码仓库）
scripts/validate_cases.py        校验矩阵、字段和覆盖追溯（仅源码仓库）
scripts/package_release.py       生成不含脚本和验证记录的发布 zip（仅源码仓库）
checklists/quality.md            发布和交付前检查清单
examples/                        表单、表格、文件和抽屉验收样例
VALIDATION.md                    当前版本验证摘要（仅源码仓库）
CHANGELOG.md                     版本记录
LICENSE                          MIT
```

## 在 WorkBuddy 中使用

WorkBuddy 可直接导入本目录，或使用 Releases 中的压缩包。导入时保留目录结构和全部 Markdown 文件。

校验示例输出：

```powershell
python -X utf8 scripts\validate_cases.py examples
```

## 在其他 Agent 中使用

- 豆包 / 豆包工作：选择「上传技能」，上传 Releases 中的 zip 包
- 只能上传一个文件：使用 `agent-prompt.md`
- 上下文较小或只支持规则文件：使用 `agent-prompt-lite.md`
- 各平台接入方式见 `AGENT_COMPATIBILITY.md`

## 在 Codex 中使用

将 `test-case-design` 目录放入 Codex skills 目录：

```text
%USERPROFILE%\.codex\skills\test-case-design
```

`SKILL.md` 负责发现、组件路由和主流程；具体覆盖包按页面实际组件读取。

## 输出

默认使用精简模式。

精简模式只输出：

1. UI 测试用例
2. 极简摘要
3. 未决问题

完整模式输出：

1. 需求来源
2. UI 模型与识别组件
3. 覆盖矩阵
4. UI 测试用例
5. 完整摘要
6. 未决问题

矩阵行必须包含 `id`、`method`、`target`、`description`、`required`、`required_reason`、`source_refs`、`component_id` 和方法专属字段；仅完整模式输出。

精简模式用例字段：

```text
用例描述
用例性质：正例 / 反例
优先级：P0 / P1 / P2
前置条件
测试数据
操作步骤
预期结果
后置与清理
```

完整模式在上述字段后追加：

```text
状态与依据
覆盖项
需求来源
对象
```

待确认用例在精简模式中用标题 `[待确认]` 标记。

测试类型、平台、生成方式、设计人写在文档开头，不逐条重复。

精简模式默认用例可执行；完整模式只有关键预期和数据都有依据时，用例才能标为“可执行”。页面实现观察可用于确认现状和准备数据，但不能替代产品预期。

`用例描述` 用完整中文句子写清“页面 + 条件 + 操作 + 可观察结果”，使用逗号、句号，不要只写功能名或短语。

## 设计原则

- UI 与接口分开
- 先识别组件，再按需加载覆盖包
- 先提取模型，再建覆盖矩阵
- 每个必覆盖项至少被一条用例引用
- 需求没给的精确文案和阈值标“待确认”
- 安全与容错按风险触发，不默认铺满所有页面
- 可选字段的空值行为按需求判断
- 修改类用例必须在 `后置与清理` 中说明变化和清理方式
- 示例不作为业务规则

## 运行依赖

生成用例不依赖 Python。`scripts/validate_cases.py` 和 `scripts/build_agent_prompt.py` 需要 Python 3.10+，只使用标准库。发布 zip 不包含 `scripts/` 和 `VALIDATION.md`。没有 Python 时仍可生成用例，但需要按 `checklists/quality.md` 人工自查字段和覆盖。

## 版本

当前版本：`1.4.0`（正式版）

详细变更见 `CHANGELOG.md`。
