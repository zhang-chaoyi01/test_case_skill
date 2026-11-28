# Test Case Skill

[![Version](https://img.shields.io/badge/version-1.4.0-2563eb?style=flat-square)](https://github.com/zhang-chaoyi01/test_case_skill/releases/tag/v1.4.0)
[![License](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE)
[![WorkBuddy](https://img.shields.io/badge/WorkBuddy-ready-7c3aed?style=flat-square)](https://github.com/zhang-chaoyi01/test_case_skill/releases/latest)
[![Codex](https://img.shields.io/badge/Codex-ready-111827?style=flat-square)](test-case-design/README.md)

> 把页面需求，变成能直接执行、也能按需追溯的 UI 测试用例。

默认只给你一份干净的用例清单；需要评审、审计或追溯时，再加一句“完整模式”。

支持 Web、响应式 Web、移动 Web。纯接口、性能、专业安全测试不在范围内。

## 两种输出模式

### 精简模式：默认

只输出：

```text
用例
极简摘要
未决问题
```

每条用例 8 个字段：

```text
用例描述
用例性质
优先级
前置条件
测试数据
操作步骤
预期结果
后置与清理
```

适合：

- 测试同学直接执行
- 喂给 AI 转自动化脚本
- 需求评审前快速过一遍
- 日常回归

### 完整模式：按需

在精简模式基础上，额外输出：

```text
需求来源
UI 模型
覆盖矩阵
完整摘要
```

每条用例再增加 4 个字段：

```text
状态与依据
覆盖项
需求来源
对象
```

适合：

- 正式评审
- 覆盖审计
- 需求到用例的追溯
- 对外交付测试设计

不知道怎么选时：**直接用默认精简模式。** 需要追溯时再说“完整模式”。

## 它会产出什么

### 默认：一份能直接执行的用例清单

```text
### TC-001

用例描述：[注册页] 输入合法用户名、密码和确认密码并勾选协议后点击“注册”，注册成功并进入工作台首页。
用例性质：正例
优先级：P0
前置条件：1. 注册页可正常打开  2. 用户名 qa_new_001 未被注册
测试数据：用户名 qa_new_001；密码 Abc123!；确认密码 Abc123!；同意协议勾选
操作步骤：1. 填写四项  2. 勾选协议  3. 点击“注册”
预期结果：1. 注册成功  2. 进入工作台首页并保持登录
后置与清理：创建账号 qa_new_001；测试后删除账号或重置数据
```

### 完整模式：再给一套追溯材料

```text
需求来源：可引用的 R 编号
UI 模型：注册页、用户名、密码、确认密码、协议、按钮、错误提示、Toast
覆盖矩阵：边界值、判定表、状态迁移、异常与安全风险
用例：每条带状态、覆盖项、需求来源、对象
摘要：需求来源、组件、覆盖缺口、正例/反例
```

## 适合这些场景

- 新页面、表单、列表、表格验收前，快速补齐边界和异常场景
- 登录、注册、上传、弹窗、抽屉等常见页面
- 需求评审时，需要把“需求 → 覆盖项 → 用例”讲清楚
- 用 AI 生成初稿，再人工确认，而不是直接替代测试判断

## 为什么值得用

- **默认不啰嗦**：先给你能执行的用例，不把矩阵和模型塞满正文。
- **不是用例堆量**：内部仍先建覆盖矩阵，再生成用例，减少漏测和重复。
- **需要时可追溯**：完整模式保留需求编号 → 覆盖项 → 用例。
- **该确认的会标出来**：需求没给的文案、阈值、平台，不硬编。
- **方法真的落地**：等价类、边界值、判定表、状态迁移、场景法、错误推测、正交组合。
- **风险按需加载**：安全、弱网、断网、超时、可访问性、响应式。

## 和直接让 AI 写用例的区别

| | 直接提问 | 这个 skill |
|---|---|---|
| 输出 | 想到哪写到哪 | 默认一份结构稳定的用例清单 |
| 覆盖 | 容易漏边界 | 内部先建覆盖矩阵 |
| 依据 | 容易顺手补文案 | 需求没给就不硬编 |
| 追溯 | 用例散落 | 完整模式可追溯 |
| 交付 | 常见只有步骤 | 前置、数据、步骤、预期、后置与清理 |

## 30 秒上手

### WorkBuddy

- [下载 `test-case-design-skill-v1.4.0.zip`](https://github.com/zhang-chaoyi01/test_case_skill/releases/download/v1.4.0/test-case-design-skill-v1.4.0.zip) 并导入
- 或直接导入 `test-case-design/` 文件夹

### Codex

将 `test-case-design/` 放入：

```text
%USERPROFILE%\.codex\skills\test-case-design
```

### 其他 Agent

- 豆包 / 豆包工作：选择「上传技能」，上传 Releases 中的 `test-case-design-skill-v1.4.0.zip`
- 只能上传一个文件：使用 `test-case-design/agent-prompt.md`
- 上下文较小或只支持规则文件：使用 `test-case-design/agent-prompt-lite.md`
- 各平台接入方式见 [AGENT_COMPATIBILITY.md](test-case-design/AGENT_COMPATIBILITY.md)

## 先看样例

示例目录使用完整模式，便于展示追溯关系：

- [注册表单](test-case-design/examples/registration-form.md)
- [数据表格](test-case-design/examples/data-table.md)
- [文件上传](test-case-design/examples/file-upload.md)
- [弹窗与抽屉](test-case-design/examples/modal-navigation.md)
- [可访问性与响应式](test-case-design/examples/accessibility-responsive.md)
- [覆盖矩阵](test-case-design/examples/coverage-matrix.md)

## 目录

```text
test-case-design/
  SKILL.md             技能主说明：输入、流程、输出模式
  METHODS.md           7 种测试设计方法操作卡
  SECURITY.md          UI 层安全测试，按页面风险触发
  RELIABILITY.md       弱网、断网、超时、重试、重复提交
  VALIDATION.md        当前版本验证摘要（仅源码仓库）
  agent-prompt.md      通用单文件完整版
  agent-prompt-lite.md 小上下文精简版
  AGENT_COMPATIBILITY.md  各 Agent 接入方式
  CHANGELOG.md         版本记录
  LICENSE              MIT
  agents/              Codex / OpenAI 技能元数据
  checklists/          交付前质量检查清单
  examples/            完整模式示例
  references/          UI 模型、覆盖矩阵、用例契约和组件覆盖包
  scripts/             build_agent_prompt.py、validate_cases.py、package_release.py（仅源码仓库）
```

发布 zip 只包含 Agent 使用所需文件，不包含 `scripts/` 和 `VALIDATION.md`。

## 运行依赖

生成用例本身不依赖脚本。WorkBuddy、豆包、Codex 导入 skill 后即可使用。

源码仓库里的两个脚本需要 Python 3.10+，只使用标准库：

```text
scripts/validate_cases.py      校验用例字段、矩阵和覆盖
scripts/build_agent_prompt.py  维护者重新生成单文件提示词
```

发布 zip 不包含 `scripts/` 和 `VALIDATION.md`。

没有 Python 也可以生成用例，但会失去自动校验：

- 不检查字段是否齐全
- 不检查覆盖矩阵是否有缺口
- 不检查非法状态、旧字段和空文件
- 需要按 `checklists/quality.md` 人工自查

建议：生成可以用任何 Agent；正式交付前，在有 Python 的机器上跑一次校验。

## 已验证

```text
Validation passed: 7 file(s), 66 matrix row(s), 23 case(s).
```

- 精简模式只校验 8 个用例字段
- 完整模式校验 12 个字段、矩阵、来源和覆盖缺口
- 非法状态、旧字段、空文件和未放入代码块的用例会被拒绝

## 支持这个项目

如果它帮你少写几条重复用例，点个 ⭐ Star，让更多测试同学看到。

[![Star](https://img.shields.io/github/stars/zhang-chaoyi01/test_case_skill?style=social)](https://github.com/zhang-chaoyi01/test_case_skill/stargazers)

## 版本

当前版本：`1.4.0`（正式版）

变更记录见 `test-case-design/CHANGELOG.md`。
