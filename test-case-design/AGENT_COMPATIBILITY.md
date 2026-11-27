# Agent 接入说明

同一套 skill 提供三种形态：

| 形态 | 文件 | 适合 |
|---|---|---|
| 完整 skill | `test-case-design/` | 支持 skill 文件夹、能按需读取文件的 Agent |
| 单文件完整版 | `agent-prompt.md` | 只能上传一个提示词或一个知识文件的 Agent |
| 精简版 | `agent-prompt-lite.md` | 上下文较小、只支持规则文件或系统提示词的 Agent |

优先用完整 skill。单文件是兼容层，不会按页面组件按需加载。

## 接入方式

| Agent / 平台 | 推荐方式 | 备注 |
|---|---|---|
| WorkBuddy | 导入 `test-case-design/` 文件夹或 zip | 保留目录结构和全部 Markdown 文件 |
| Codex | 放入 `%USERPROFILE%\.codex\skills\test-case-design` | 使用 `SKILL.md` 和 `agents/openai.yaml` |
| Claude Code | 放入 `~/.claude/skills/test-case-design` 或项目 `.claude/skills/` | 保留完整目录 |
| 支持 Skills 的 Claude 应用 | 上传 skill 包 | 不支持时按项目知识文件处理 |
| ChatGPT Projects / 自定义 GPT | 上传完整目录，或上传 `agent-prompt.md` 作为知识文件 | 指令中要求先读取附件再执行 |
| Claude Projects | 上传完整目录或 `agent-prompt.md` 作为项目知识 | 优先上传完整目录 |
| Gemini Gems | 上传 `agent-prompt.md` 或完整目录 | 以平台当前附件能力为准 |
| Dify / Coze / FastGPT / n8n | 系统提示词 + 知识库 | 完整目录作知识库，指令指向 `SKILL.md` |
| Cursor | `.cursor/rules` 或对话中 `@` 引用文件 | 建议用 `agent-prompt-lite.md` |
| Cline / Roo Code | `.clinerules` 或自定义指令 | 建议用 `agent-prompt-lite.md` |
| Windsurf | Rules / Workflows | 建议用 `agent-prompt-lite.md` |
| GitHub Copilot Chat | `.github/copilot-instructions.md` | 有长度限制，优先用精简版 |
| 普通聊天 Agent | 粘贴或上传 `agent-prompt.md` | 上下文不足时改用精简版 |

## 不确定时怎么接

### Agent 能读取文件，但不认识 skill 包

上传整个 `test-case-design/` 目录，然后加一句：

```text
按 SKILL.md 执行。根据页面实际组件，读取对应的 references/ 文件。
```

### Agent 只能上传一个文件

上传或粘贴：

```text
agent-prompt.md
```

### Agent 只能写系统提示词或规则文件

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
