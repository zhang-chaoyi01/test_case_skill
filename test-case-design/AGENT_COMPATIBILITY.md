# Agent 接入说明

同一套 skill 提供三种形态：

| 形态 | 文件 | 适合 |
|---|---|---|
| 完整 skill | `test-case-design/` | 支持 skill 文件夹、能按需读取文件的 Agent |
| 单文件完整版 | `agent-prompt.md` | 只能上传一个提示词或一个知识文件的 Agent |
| 精简版 | `agent-prompt-lite.md` | 上下文较小、只支持规则文件或系统提示词的 Agent |

优先用完整 skill。单文件是兼容层，不会按页面组件按需加载。

## 常用 Agent

| Agent | 推荐方式 | 说明 |
|---|---|---|
| WorkBuddy | 导入 `test-case-design/` 文件夹或 zip | 保留目录结构和全部 Markdown 文件 |
| 豆包 / 豆包工作 | 上传技能，选择 zip 包 | 使用 Releases 中的 `test-case-design-skill-v1.3.5.zip` |
| Codex | 放入 `%USERPROFILE%\.codex\skills\test-case-design` | 使用 `SKILL.md` 和 `agents/openai.yaml` |
| Claude Code | 放入 `~/.claude/skills/test-case-design` 或项目 `.claude/skills/` | 保留完整目录 |
| ChatGPT / Claude Projects | 上传完整目录，或使用 `agent-prompt.md` | 云端 Agent 没有本地路径，只能上传或粘贴 |
| Cursor / Cline / Windsurf | 规则文件 + `agent-prompt-lite.md` | 通常不会自动发现 `SKILL.md` |
| Dify / Coze | 系统提示词 + 知识库 | 云端 Agent 没有本地路径 |

## 不是所有 Agent 都能用本地路径

“命令行 Agent + 把 skill 放到目录”并不通用。需要同时满足：

1. Agent 能读取本地文件。
2. Agent 有 skill 目录规范，或你能加一条持久指令让它先读 `SKILL.md`。
3. 目录在 Agent 允许访问的工作区内。
4. 上下文足够容纳读取的内容。

### 有 skill 目录规范

例如 WorkBuddy、Codex、Claude Code：

```text
把 test-case-design/ 放到对应 skills 目录，Agent 会自动发现。
```

### 能读文件，但没有 skill 目录

例如 Cursor、Cline、Windsurf，或项目内的普通编码 Agent：

```text
在规则文件或 AGENTS.md 中写：
开始任务前，先读取 test-case-design/SKILL.md；
按页面组件读取对应的 references/ 文件；
不要凭记忆生成用例。
```

如果 Agent 只能读当前项目，把 skill 放进项目目录，不要放在用户主目录。

### 云端 Agent，不能读本地路径

ChatGPT、Claude Projects、Dify、Coze 等：

```text
上传完整目录，或上传 agent-prompt.md。
```

### 只能写系统提示词或规则文件

使用：

```text
agent-prompt-lite.md
```

如果平台限制更严格，只保留“角色与范围、工作流、硬规则、输出格式”四节。

## 使用限制

- `agent-prompt.md` 约 51 KB，小上下文模型可能截断。
- `agent-prompt-lite.md` 约 6.6 KB，覆盖核心流程，但不会加载完整组件包。
- 单文件版不能自动运行 `scripts/validate_cases.py`，需要本地校验。
- 单文件版没有按需路由，复杂页面建议使用完整 skill。
- skill 不处理纯接口、性能或专业安全测试。
