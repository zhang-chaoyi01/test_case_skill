# UI 用例设计 Skill 上下文摘要

更新日期：2026-11-27  
时区：Asia/Shanghai  
当前版本：`1.3.1`

## 一、项目目标

把用户提供的页面需求转换成可执行、可追溯的 UI 测试用例。

接口用例生成已经确定为后续独立方向，不合并进当前 UI skill。

当前完整支持：

- Web
- 响应式 Web
- 移动 Web

当前不处理：

- 纯接口测试
- 性能测试
- 专业安全测试
- 原生桌面和原生移动应用

## 二、演进过程

### 1. 初始审查

最初收到 `ui-case-design-skill-v1.2.0.zip`，它是 UI 用例生成 skill，不是接口用例生成 skill。

审查发现的主要问题：

- 要求用例标注覆盖项，但输出字段没有 `coverage_ids`
- 矩阵要求 `required`，示例矩阵却未统一提供
- 示例编造需求中没有的精确提示文案
- 慢响应和超时被固定成 3 秒、10 秒
- 可执行与待确认没有机器可读字段
- 安全、容错被描述成普遍必测，范围过宽
- 固定设计人 `zcy`，类型还允许“接口”
- frontmatter 使用了不支持的 `version` 顶层字段
- WorkBuddy 实际验证只覆盖登录页

### 2. v1.2.1 结构修复

已完成：

- 增加 `required`、`required_reason`、`source_refs`、`coverage_ids`
- 增加 `执行状态`、`依据类型`
- 删除无依据的精确文案和固定时间阈值
- 安全与容错改为按风险触发
- 类型固定为 UI
- 设计人默认改为“未指定”
- 修正 frontmatter
- 增加 `agents/openai.yaml`
- 增加 WorkBuddy 单文件版生成脚本
- 安装 `PyYAML 6.0.4`，官方 `quick_validate.py` 通过

### 3. v1.3.0 通用 Web UI 扩展

主要改动：

- 把支持范围明确为 Web、响应式 Web、移动 Web
- 新增统一契约 `references/schema.md`
- 引入需求来源 `R01`、`R02` 等编号
- 增加平台、组件、状态、后置条件和清理方式
- 按页面实际组件加载覆盖包
- 新增数据展示、文件传输、导航与浮层、可访问性、平台/国际化模块
- 新增自动校验器 `scripts/validate_cases.py`
- 新增多类验收样例
- 使用用户注册 PRD 完成真实验收输出

### 4. v1.3.1 文档可读性

对三份人工阅读文档增加英文字段中文解释：

- `SKILL.md`
- `references/schema.md`
- `VALIDATION.md`

英文机器字段保持原样，只在旁边补充中文含义。

## 三、当前架构

### 项目族架构决策

采用“一个测试用例产品族、多个独立 skill”：

```text
ui-case-design      当前已完成并持续验证
api-case-design     下一阶段独立创建
feature-test-case-design
                    未来可选的前后端联合编排层
```

明确结论：

- UI 与接口用例生成拆成两个 skill
- 不把 API 规则直接加入 `ui-case-design`
- 两个 skill 可以共用需求来源、覆盖编号、状态和清理等设计原则
- 运行时不要求一个 skill 依赖另一个 skill
- 如后续存在“为同一功能同时生成前后端用例”的需求，再单独做轻量编排 skill

拆分原因：

- 输入不同：UI 读页面需求，API 读 OpenAPI、Swagger、Postman、curl 或接口文档
- 测试模型不同：UI 关注组件、交互、焦点和视口；API 关注参数、契约、状态码、鉴权和数据生命周期
- 触发范围不同，合在一起会增加误触发和无关上下文
- 当前 WorkBuddy 单文件版已约 51 KB，继续合并会明显加重上下文负担
- 两个领域需要独立版本、独立验证和独立问题定位

### UI skill 架构

```text
SKILL.md
  ├─ references/schema.md       统一字段与输出契约
  ├─ METHODS.md                 通用测试设计方法
  ├─ references/...             按组件加载
  └─ SECURITY / RELIABILITY     按风险加载
```

核心组件模块：

| 文件 | 能力 |
|---|---|
| `references/data-display.md` | 表格、列表、搜索、筛选、排序、分页、选择、批量操作 |
| `references/file-transfer.md` | 上传、下载、导入、导出、进度、取消、重试、清理 |
| `references/navigation-overlay.md` | 弹窗、抽屉、菜单、标签页、导航、焦点和未保存退出 |
| `references/accessibility.md` | 键盘、焦点、读屏、对比度、放大 |
| `references/platform-i18n.md` | 多端、断点、浏览器、语言、时区、RTL |
| `SECURITY.md` | UI 可见安全风险 |
| `RELIABILITY.md` | 慢响应、断网、超时、重试、防重 |

## 四、输出契约

默认输出顺序：

1. 需求来源
2. UI 模型与识别组件
3. 覆盖矩阵
4. UI 测试用例
5. 校验摘要
6. 未决问题

关键字段：

| 英文原名 | 中文含义 |
|---|---|
| `required` | 是否必测 |
| `required_reason` | 必测原因 |
| `source_refs` | 需求来源编号 |
| `component_id` | 组件编号 |
| `coverage_ids` | 用例引用的覆盖项编号 |
| `postconditions` | 后置条件 |
| `cleanup` | 清理方式 |

## 五、当前交付物

### 技能源码

`D:\ai_coding\ui-case-design`

### 最新技能包

`D:\ai_coding\ui-case-design-skill-v1.3.1.zip`

SHA256：

```text
F7D1249429B281A9B7EF6D2E3D42CC495E5EDE337BBCDAAC5E3D0CD6A8539152
```

### 历史包

- `ui-case-design-skill-v1.2.0.zip`
- `ui-case-design-skill-v1.2.1.zip`
- `ui-case-design-skill-v1.3.0.zip`

### 真实需求验收输出

`D:\ai_coding\registration-acceptance-v1.3.0.md`

## 五点一、当前完成度

- 按当前声明支持的 Web / 响应式 Web / 移动 Web 范围：约 `80%`
- 规则和结构设计：约 `90%`
- 输出与追溯契约：约 `95%`
- 组件覆盖能力：约 `75%`
- 真实模型行为验收：约 `55%`
- 如果按所有类型 UI 计算，包括原生和复杂可视化：约 `65%`

当前更准确的定位是“通用 Web UI 用例生成器，核心能力和结构已完成，行为验收尚未充分完成”。

## 六、验证结果

已通过：

- 官方 `quick_validate.py`
- 内置样例：7 个文件、66 个矩阵行、23 条用例
- 注册 PRD：28 个矩阵行、25 条用例
- 英文字段中文解释：0 个遗漏
- UTF-8 编码和 Markdown 表格结构
- WorkBuddy 单文件版与全部源文件一致
- `v1.3.1` 压缩包内 26 个文件与源码哈希一致

负向校验已验证会拦截：

- 缺失方法字段
- `required: true` 却标记为“补充项”
- 必测项缺少来源
- 无效覆盖项
- 未定义需求来源编号
- 可执行用例仍含“待确认”
- 缺少后置条件或清理方式

## 七、使用方式

### WorkBuddy

- 支持目录导入时，导入 `D:\ai_coding\ui-case-design`
- 只支持单个提示词时，使用 `workbuddy-prompt.md`

### 输入模板

```text
需求正文：
平台或终端：
页面/原型：
项目约定与测试数据：
```

### 校验生成结果

```powershell
python -X utf8 scripts\validate_cases.py 你的用例文件.md
```

## 八、尚未完成与后续风险

1. 尚未在 WorkBuddy 中由独立模型对 `v1.3.1` 重新生成完整输出。
2. 行为验证仍应使用至少三个真实页面：
   - 带搜索、筛选和分页的数据表格
   - 带失败重试或取消的文件上传
   - 带未保存确认或历史返回的抽屉/弹窗
3. `workbuddy-prompt.md` 已约 51 KB，作为单文件系统提示词时可能占用较多上下文。
4. 图表、媒体、复杂可视化组件尚未形成独立覆盖包。
5. 原生应用和跨平台客户端仍不在当前范围。
6. `api-case-design` 尚未创建，当前没有接口用例生成能力。

## 九、继续工作时的优先顺序

1. 在 WorkBuddy 中用三个真实页面完成 UI skill 行为验收。
2. 根据真实输出修正组件路由、待确认比例和重复用例。
3. 独立创建 `api-case-design` 的 MVP，优先支持 OpenAPI、YAML 用例和可选 pytest 生成。
4. 为 `api-case-design` 单独设计契约、示例、校验器和验收流程。
5. 如单文件提示词过大，评估按任务拆分 WorkBuddy 配置。
6. UI 和 API 两个 skill 稳定后，再评估是否增加前后端联合编排 skill。
7. 视需要补充图表、媒体和原生应用能力。
