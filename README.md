# Test Case Skill

[![Version](https://img.shields.io/badge/version-1.4.0-2563eb?style=flat-square)](https://github.com/zhang-chaoyi01/test_case_skill/releases/tag/v1.4.0)
[![License](https://img.shields.io/badge/license-MIT-16a34a?style=flat-square)](LICENSE)
[![WorkBuddy](https://img.shields.io/badge/WorkBuddy-ready-7c3aed?style=flat-square)](https://github.com/zhang-chaoyi01/test_case_skill/releases/latest)
[![Codex](https://img.shields.io/badge/Codex-ready-111827?style=flat-square)](test-case-design/README.md)

> 把页面需求，变成一套能执行、能追溯、能交付的 UI 测试用例。

不是让模型随手列几条用例。先拆需求、建 UI 模型、做覆盖矩阵，再按覆盖项生成用例。每条用例都能说明：测什么、为什么测、依据在哪、哪些还没确认。

支持 Web、响应式 Web、移动 Web。纯接口、性能、专业安全测试不在范围内。

## 适合这些场景

- 新页面、表单、列表、表格验收前，快速补齐边界和异常场景
- 登录、注册、上传、弹窗、抽屉等常见页面
- 需求评审时，需要把“需求 → 覆盖项 → 用例”讲清楚
- 用 AI 生成初稿，再人工确认，而不是直接替代测试判断

## 为什么值得用

- **不是用例堆量**：先建覆盖矩阵，再生成用例，减少漏测和重复。
- **每条用例可追溯**：需求编号 → 覆盖项 → 用例 → 后置条件。
- **该确认的会标出来**：需求没给的文案、阈值、平台，不硬编，统一标“待确认”。
- **方法真的落地**：等价类、边界值、判定表、状态迁移、场景法、错误推测、正交组合，每种都有操作卡。
- **风险按需加载**：安全、弱网/断网/超时、可访问性、响应式，不默认铺满所有页面。
- **样例能直接看**：登录、注册、数据表格、文件上传、弹窗/抽屉、可访问性都有完整示例。

## 和直接让 AI 写用例的区别

| | 直接提问 | 这个 skill |
|---|---|---|
| 覆盖方式 | 想到哪写到哪 | 先建覆盖矩阵，再按方法补齐 |
| 依据 | 容易顺手补文案 | 需求没给就标“待确认” |
| 追溯 | 用例散落 | 需求编号 → 覆盖项 → 用例 |
| 交付 | 常见只有步骤 | 前置、数据、步骤、预期、后置、清理 |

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

## 它会产出什么

```text
需求条目 R02
  ↓
覆盖矩阵：reg-username-length（边界值：2 / 3 / 20 / 21）
  ↓
用例：TC-006（可执行，含前置、数据、步骤、预期、后置）
```

除用例本身，还会给出需求来源、UI 模型、覆盖矩阵、校验摘要和未决问题。

## 先看样例

- [注册表单](test-case-design/examples/registration-form.md)
- [数据表格](test-case-design/examples/data-table.md)
- [文件上传](test-case-design/examples/file-upload.md)
- [弹窗与抽屉](test-case-design/examples/modal-navigation.md)
- [可访问性与响应式](test-case-design/examples/accessibility-responsive.md)
- [覆盖矩阵](test-case-design/examples/coverage-matrix.md)

## 目录

```text
test-case-design/
  SKILL.md             技能主说明：输入、流程、输出契约
  METHODS.md           7 种测试设计方法操作卡
  SECURITY.md          UI 层安全测试，按页面风险触发
  RELIABILITY.md       弱网、断网、超时、重试、重复提交
  VALIDATION.md        已验证内容与验证边界
  agent-prompt.md      通用单文件完整版
  agent-prompt-lite.md 小上下文精简版
  AGENT_COMPATIBILITY.md  各 Agent 接入方式
  CHANGELOG.md         版本记录
  LICENSE              MIT
  agents/              Codex / OpenAI 技能元数据
  checklists/          交付前质量检查清单
  examples/            登录、注册、表格、上传、浮层等完整样例
  references/          UI 模型、覆盖矩阵、用例契约和组件覆盖包
  scripts/             build_agent_prompt.py、validate_cases.py

validation/
  registration-acceptance-v1.3.0.md  历史验收输出
```

## 已验证

当前示例校验结果：

```text
Validation passed: 7 file(s), 66 matrix row(s), 23 case(s).
```

覆盖矩阵、用例字段、需求来源和后置条件都会经过校验，不是只靠提示词“感觉生成”。

## 支持这个项目

如果它帮你少写几条重复用例，点个 ⭐ Star，让更多测试同学看到。

[![Star](https://img.shields.io/github/stars/zhang-chaoyi01/test_case_skill?style=social)](https://github.com/zhang-chaoyi01/test_case_skill/stargazers)

## 版本

当前版本：`1.4.0`（正式版）

变更记录见 `test-case-design/CHANGELOG.md`。
