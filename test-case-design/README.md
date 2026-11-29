# 通用 UI 测试用例设计 Skill

从 Web 页面需求生成可执行、可追溯的 UI 测试用例。

当前完整支持 Web、响应式 Web 和移动 Web；原生桌面与原生移动应用不在当前版本范围。

## 能力

- 提取页面、字段、动作、状态、流程和需求来源
- 使用等价类、边界值、判定表、状态迁移、场景法、错误推测和正交组合设计覆盖
- 通过覆盖项编号把用例追溯到矩阵
- 口径待确认用例用标题 `[待确认]` 标记；文案待确认只断言行为，不整条标记
- 标注正例/反例和优先级
- 按页面风险选择性补充 UI 安全与容错用例
- 按组件加载表格、文件传输、导航/浮层、可访问性和多端/国际化覆盖包
- 记录需求来源

不用于纯接口、性能或专业安全测试。

## 文件说明

```text
SKILL.md                         技能主说明和输出契约
agent-prompt.md                  通用单文件完整版
agent-prompt-lite.md             小上下文精简版
assets/                          输出模板与注册页精简/完整示例
references/
  README.md                      覆盖包索引与跨包组合规则
  SCHEMA.md                      统一 UI 模型、矩阵和用例契约
  METHODS.md                     测试设计方法操作卡
  SECURITY.md                    按需触发的 UI 层安全测试
  RELIABILITY.md                 按需触发的异常/容错测试
  packs/                         组件覆盖包
scripts/build_agent_prompt.py    生成完整单文件版
scripts/validate_cases.py        校验矩阵、字段、覆盖和摘要；可回写摘要
scripts/check_release.py         检查版本、单文件版和发布包
scripts/check_description_legacy.py 抽查旧式用例描述和旧规则表述
scripts/export_csv.py            从 Markdown 导出 CSV（精简 8 字段 / 完整 11 字段）
scripts/package_release.py       生成发布 zip
CHANGELOG.md                     版本记录
LICENSE                          MIT
```

## 在 WorkBuddy 中使用

WorkBuddy 可直接导入本目录，或使用 Releases 中的压缩包。导入时保留目录结构和模板文件。

校验示例输出：

```powershell
python -X utf8 scripts\validate_cases.py assets\registration-form-example.md
python -X utf8 scripts\validate_cases.py --mode concise <精简用例文件>
python -X utf8 scripts\validate_cases.py --mode full <完整用例文件>
python -X utf8 scripts\validate_cases.py --mode concise --legacy <历史精简用例>
python -X utf8 scripts\validate_cases.py --fix-summary <用例文件>
python -X utf8 scripts\build_agent_prompt.py --check
python -X utf8 scripts\check_release.py --skip-dist
python -X utf8 scripts\check_release.py
python -X utf8 scripts\check_description_legacy.py
```

## 在其他 Agent 中使用

| Agent | 使用方式 |
|---|---|
| WorkBuddy | 导入本目录或 zip 包 |
| 豆包 / 豆包工作 | 上传技能 zip 包 |
| Codex | 放入 `%USERPROFILE%\.codex\skills\test-case-design` |
| Claude Code | 放入 `~/.claude/skills/test-case-design` 或项目 `.claude/skills/` |
| ChatGPT / Claude Projects | 上传完整目录，或使用 `agent-prompt.md` |
| Cursor / Cline / Windsurf | 规则文件 + `agent-prompt-lite.md` |
| Dify / Coze | 系统提示词 + 知识库 |

## 在 Codex 中使用

将 `test-case-design` 目录放入 Codex skills 目录：

```text
%USERPROFILE%\.codex\skills\test-case-design
```

`SKILL.md` 负责发现、组件路由和主流程；具体覆盖包按页面实际组件读取。

## 输出

生成阶段始终建立完整需求来源、UI 模型和覆盖矩阵；输出阶段才选择精简或完整。

默认使用精简输出。

精简输出只输出：

1. UI 测试用例（三级标题带 `covers` 标注）
2. 独立覆盖矩阵文件（与用例同目录的 `.matrix.md`）
3. 极简摘要
4. 未决问题

默认同时导出 CSV，交付 Markdown + 矩阵 + CSV 三个文件。

完整输出：

1. 需求来源
2. UI 模型与识别组件
3. 覆盖矩阵
4. UI 测试用例
5. 完整摘要
6. 未决问题

矩阵行必须包含 `id`、`method`、`target`、`description`、`required`、`required_reason`、`source_refs`、`component_id` 和方法专属字段；完整输出写在用例文档内，精简输出写在同目录的独立矩阵文件中。摘要数字由校验脚本从正文实测比对，不能手填估算。

精简输出用例字段：

```text
用例描述
用例性质：正例 / 反例
优先级：P0 / P1 / P2
前置条件
测试数据
操作步骤
预期结果
执行结果：未执行 / 通过 / 失败 / 阻塞 / 跳过
```

完整输出在上述字段后追加：

```text
覆盖项
需求来源
对象
```

口径待确认用例在两种模式中都用标题 `[待确认]` 标记；只影响文案的问题不整条标记，用例断言可观察行为，文案问题写入未决问题。

测试类型、平台、生成方式、设计人写在文档开头，不逐条重复。

精简输出默认用例可执行；完整输出只有关键预期和数据都有依据时，用例才能标为“可执行”。页面实现观察可用于确认现状和准备数据，但不能替代产品预期。

`用例描述` 用统一句式 `在{页面}，{条件}时，{操作}。`，逗号分段，不少于 10 字；条件写状态不写动作；结果只写在“预期结果”字段，不写进描述；不用 `[模块]` 方括号前缀。
- 反例：`四项全空点击注册`、`[注册页] 用户名为空时点击“注册”，页面提示“请输入用户名”且不提交注册。`
- 正例：`在注册页，用户名为空时，提交注册。`

校验器会给出描述质量**软告警**（方括号前缀、少于 10 字、无中文标点、含结果措辞），告警不影响校验通过与否。

## 设计原则

- UI 与接口分开
- 先识别组件，再按需加载覆盖包
- 先提取模型，再建覆盖矩阵
- 多页面有连续旅程时全局按用户旅程组织，独立模块按模块分组；单页面按实际操作顺序组织
- 每个必覆盖项至少被一条用例引用
- 需求没给的实现口径标“待确认”；只缺文案时断言行为，不整条标记
- 安全与容错按风险触发，不默认铺满所有页面
- 可选字段的空值行为按需求判断
- 示例不作为业务规则

## 版本

当前版本：`2.4.7`（正式版）

详细变更见 `CHANGELOG.md`。
