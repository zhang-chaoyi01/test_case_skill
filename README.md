# 🚀 Test Case Skill：告别 AI“流水账”用例，让大模型像资深架构师一样思考

用 AI 生成测试用例，你是否也经常遇到这些崩溃瞬间：**漏测关键边界、忽略异常分支、甚至凭空捏造需求里根本没有的规则？**

这个 Skill 专治各种“AI 幻觉”与“无效堆量”。它不仅能把你一句话需求变成**可直接执行的结构化用例**，更在底层内置了严谨的**“覆盖矩阵”**与**“需求追溯链”**。

无论你是要极简交付，还是应对严苛的测试评审，它都能让你用**最少的时间**，产出经得起推敲的高质量用例。

> “不要只让 AI 替你打字，要让 AI 替你把关。”

[![Version](https://img.shields.io/badge/version-2.5.3-2563eb?style=flat-square)](https://github.com/zhang-chaoyi01/test_case_skill/releases/tag/v2.5.3)
[![License](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE)
[![WorkBuddy](https://img.shields.io/badge/WorkBuddy-ready-7c3aed?style=flat-square)](https://github.com/zhang-chaoyi01/test_case_skill/releases/latest)
[![Codex](https://img.shields.io/badge/Codex-ready-111827?style=flat-square)](test-case-design/README.md)

(支持 Web、响应式及移动 Web 端；纯接口与性能测试请另寻他路)

## 目录

```text
test-case-design/
  SKILL.md             技能主说明：输入、流程、输出模式
  agent-prompt.md      通用单文件完整版
  agent-prompt-lite.md 小上下文精简版
  CHANGELOG.md         版本记录
  LICENSE              MIT
  assets/              输出模板与注册页精简/完整示例
  references/
    README.md          覆盖包索引与组合规则
    SCHEMA.md          UI 模型、覆盖矩阵和用例契约
    METHODS.md         测试设计方法
    SECURITY.md        UI 层安全测试
    RELIABILITY.md     弱网、断网、超时、重试
    packs/             组件覆盖包
  scripts/             build_agent_prompt.py、validate_cases.py、check_release.py、check_description_legacy.py、export_csv.py、package_release.py
```

## 两种输出

默认使用精简输出，适合测试同学直接执行；需要评审、审计或追溯时，再说“完整输出”。

### 精简输出示例

```text
### TC-001

用例描述：[注册页] 输入合法用户名、密码和确认密码并勾选协议后点击“注册”，注册成功并进入工作台首页。
用例性质：正例
优先级：P0
前置条件：1. 注册页可正常打开  2. 用户名 qa_new_001 未被注册
测试数据：用户名 qa_new_001；密码 Abc123!；确认密码 Abc123!；同意协议勾选
操作步骤：1. 填写四项  2. 勾选协议  3. 点击“注册”
预期结果：1. 注册成功  2. 进入工作台首页并保持登录

极简摘要：
用例总数：1；可执行：1；待确认：0；正例：1；反例：0
未决问题：无
```

### 完整输出示例

完整输出在精简用例前增加需求来源、UI 模型、覆盖矩阵，在用例末尾增加覆盖项、需求来源、对象。

```text
需求来源：
R04：提交注册：成功进入首页；失败停留并提示。

UI 模型：
注册页、用户名、密码、确认密码、同意协议、提交按钮、错误提示

覆盖矩阵：
| 覆盖项编号 | 方法 | 目标 | 说明 | 是否必测 | 必测原因 | 需求来源 | 组件编号 | 方法专属字段 |
|---|---|---|---|---|---|---|---|---|
| reg-submit-success | 场景法 | 注册流程 | 所有字段合法且勾选协议后提交 | true | 明确需求 | R04 | registration-flow | 流程类型：主流程 |

### TC-001

用例描述：[注册页] 输入合法用户名、密码和确认密码并勾选协议后点击“注册”，注册成功并进入工作台首页。
用例性质：正例
优先级：P0
前置条件：1. 注册页可正常打开  2. 用户名 qa_new_001 未被注册
测试数据：用户名 qa_new_001；密码 Abc123!；确认密码 Abc123!；同意协议勾选
操作步骤：1. 填写四项  2. 勾选协议  3. 点击“注册”
预期结果：1. 注册成功  2. 进入工作台首页并保持登录
覆盖项：reg-submit-success
需求来源：R04
对象：Web / 注册流程

完整摘要：
需求来源：1；覆盖矩阵：1；必覆盖项：1
未决问题：无
```

### CSV 导出（给其他人）

用例先按 Markdown 生成并校验，再导出 CSV 给同事或导入测试管理工具：

```text
python scripts/export_csv.py <用例文件.md>
python scripts/export_csv.py --matrix-file <矩阵文件> --output-dir <目录> <用例文件.md>
```

CSV 是 Markdown 的额外交付文件：默认交付 Markdown + 矩阵 + CSV 三个文件。默认先校验源用例，未通过时拒绝导出；精简外置矩阵用例需用 `--matrix-file` 指定矩阵，`--force` 可跳过校验。精简输出 9 列（用例编号 + 8 字段）；完整输出 12 列（用例编号 + 11 字段，保留覆盖项、需求来源、对象）。UTF-8 BOM 编码，Excel 打开不乱码；前置条件、操作步骤、预期结果保留单元格内换行和原编号；`[待确认]` 并入用例编号列；`covers` 等内部注释不导出；危险公式前缀加单引号。源文件与矩阵不受影响，可反复导出。

## 适合这些场景

- 新页面、表单、列表、表格验收前，快速补齐边界和异常场景
- 登录、注册、上传、弹窗、抽屉等常见页面
- 需求评审时，需要把“需求 → 覆盖项 → 用例”讲清楚
- 用 AI 生成初稿，再人工确认，而不是直接替代测试判断

## 为什么值得用

- **默认不啰嗦**：先给你能执行的用例，不把矩阵和模型塞满正文。
- **按旅程阅读**：多页面按用户实际流程排列，不按字段或矩阵顺序堆用例。
- **不是用例堆量**：内部仍先建覆盖矩阵，再生成用例，减少漏测和重复。
- **需要时可追溯**：完整输出保留需求编号 → 覆盖项 → 用例。
- **该确认的会标出来**：需求没给的文案、阈值、平台，不硬编。
- **方法真的落地**：等价类、边界值、判定表、状态迁移、场景法、错误推测、正交组合。
- **风险按需加载**：安全、弱网、断网、超时、可访问性、响应式。

## 和直接让 AI 写用例的区别

| | 直接提问 | 这个 skill |
|---|---|---|
| 输出 | 想到哪写到哪 | 默认一份结构稳定的用例清单 |
| 覆盖 | 容易漏边界 | 内部先建覆盖矩阵 |
| 依据 | 容易顺手补文案 | 需求没给就不硬编 |
| 追溯 | 用例散落 | 完整输出可追溯 |
| 交付 | 常见只有步骤 | 前置、数据、步骤、预期 |

## 30 秒上手

### WorkBuddy

- [下载 `test-case-design-skill-v2.5.3.zip`](https://github.com/zhang-chaoyi01/test_case_skill/releases/download/v2.5.3/test-case-design-skill-v2.5.3.zip) 并导入
- 或直接导入 `test-case-design/` 文件夹

### Codex

将 `test-case-design/` 放入：

```text
%USERPROFILE%\.codex\skills\test-case-design
```

### 其他 Agent

| Agent | 使用方式 |
|---|---|
| 豆包 / 豆包工作 | 选择「上传技能」，上传 Releases 中的 zip 包 |
| ChatGPT / Claude Projects | 上传完整目录，或使用 `agent-prompt.md` |
| Cursor / Cline / Windsurf | 规则文件 + `agent-prompt-lite.md` |
| Dify / Coze | 系统提示词 + 知识库 |

## 先看样例

[注册页用例模板](test-case-design/assets/registration-form-example.md) 同时展示精简输出、完整输出，以及需求来源、覆盖矩阵和用例的追溯关系。

## 已验证

```text
Validation passed: 1 file(s), 4 matrix row(s), 4 case(s).
```

- 精简输出只校验 8 个用例字段
- 完整输出校验 11 个字段、矩阵、来源和必覆盖项门禁
- 旧字段、空文件和未放入代码块的用例会被拒绝

## 支持这个项目

如果它帮你少写几条重复用例，点个 ⭐ Star，让更多测试同学看到。

[![Star](https://img.shields.io/github/stars/zhang-chaoyi01/test_case_skill?style=social)](https://github.com/zhang-chaoyi01/test_case_skill/stargazers)

## 版本

当前版本：`2.5.3`（正式版）

变更记录见 `test-case-design/CHANGELOG.md`。
