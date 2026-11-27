# 覆盖矩阵示例（通用）

> 不绑定具体业务。矩阵行展示字段契约和追溯方式，不是可直接复制的业务规则。

## 编号说明

- 矩阵行使用 `C` 开头的稳定 `id`
- 每条用例通过 `覆盖项` 引用一个或多个矩阵 `id`
- `required: true` 的行必须至少被一条用例覆盖
- `required: false` 的行是风险相关的建议补充项

## 输入模型

```json
{
  "fields": [
    {
      "name": "字段 A",
      "required": true,
      "min_length": 6,
      "max_length": 20,
      "charset": "digits",
      "paste": true
    },
    {
      "name": "字段 B",
      "required": true,
      "length": 4,
      "charset": "text",
      "paste": true
    }
  ],
  "actions": [
    {
      "name": "动作 C",
      "cooldown_seconds": 30
    }
  ]
}
```

## 需求来源

| id | 来源 |
|---|---|
| R01 | 字段 A 为 6–20 位数字，字段 B 为 4 位文本，二者必填 |
| R02 | 字段组合校验规则 |
| R03 | 动作 C 有 30 秒冷却 |
| R04 | 页面主流程和失败停留规则 |

## 1. 等价类

| id | method | target | description | required | required_reason | source_refs | component_id | class_type |
|---|---|---|---|---|---|---|---|---|
| C01 | 等价类 | 字段 A | 6–20 位数字，取有效代表值 10 位 | true | 明确需求 | R01 | field-a | valid |
| C02 | 等价类 | 字段 A | 为空 | true | 明确需求 | R01 | field-a | invalid |
| C03 | 等价类 | 字段 A | 含字母 | true | 明确需求 | R01 | field-a | invalid |
| C04 | 等价类 | 字段 A | 含特殊字符 | true | 明确需求 | R01 | field-a | invalid |
| C05 | 等价类 | 字段 B | 4 位合法文本 | true | 明确需求 | R01 | field-b | valid |
| C06 | 等价类 | 字段 B | 为空 | true | 明确需求 | R01 | field-b | invalid |
| C07 | 等价类 | 字段 B | 字符类型不符合 | true | 明确需求 | R01 | field-b | invalid |

## 2. 边界值

| id | method | target | description | required | required_reason | source_refs | component_id | boundary_type |
|---|---|---|---|---|---|---|---|---|
| C08 | 边界值 | 字段 A | 5 位 | true | 明确需求 | R01 | field-a | 离点 |
| C09 | 边界值 | 字段 A | 6 位 | true | 明确需求 | R01 | field-a | 上点 |
| C10 | 边界值 | 字段 A | 10 位 | true | 明确需求 | R01 | field-a | 内点 |
| C11 | 边界值 | 字段 A | 20 位 | true | 明确需求 | R01 | field-a | 上点 |
| C12 | 边界值 | 字段 A | 21 位 | true | 明确需求 | R01 | field-a | 离点 |
| C13 | 边界值 | 字段 B | 3 位 | true | 明确需求 | R01 | field-b | 离点 |
| C14 | 边界值 | 字段 B | 4 位 | true | 明确需求 | R01 | field-b | 上点 |
| C15 | 边界值 | 字段 B | 5 位 | true | 明确需求 | R01 | field-b | 离点 |

## 3. 判定表

| id | method | target | description | required | required_reason | source_refs | component_id | rule_id | condition_combo | expected |
|---|---|---|---|---|---|---|---|---|---|---|
| C16 | 判定表 | 字段组合 | 两个必填字段都为空 | true | 明确需求 | R02 | field-group | D01 | A=空；B=空 | 阻止提交并指出必填项；具体提示文案待确认 |
| C17 | 判定表 | 字段组合 | A 为空且 B 已填 | true | 明确需求 | R02 | field-group | D02 | A=空；B=已填 | 阻止提交并指出 A 必填；具体提示文案待确认 |
| C18 | 判定表 | 字段组合 | A 格式错误且 B 正确 | true | 明确需求 | R02 | field-group | D03 | A=格式错；B=正确 | 阻止提交并指出 A 格式问题；具体提示文案待确认 |
| C19 | 判定表 | 规则冲突 | 两条业务规则同时命中 | false | 补充项 | R02 | field-group | D04 | 两条规则均命中 | 按已定义优先级处理；未定义则待确认 |

## 4. 状态迁移

| id | method | target | description | required | required_reason | source_refs | component_id | from_state | event | to_state | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C20 | 状态迁移 | 动作 C | 首次触发后进入冷却 | true | 明确需求 | R03 | action-c | 可用 | 触发动作 C | 冷却中 | 允许 |
| C21 | 状态迁移 | 动作 C | 冷却中再次触发 | true | 明确需求 | R03 | action-c | 冷却中 | 再次触发动作 C | 冷却中 | 禁止 |
| C22 | 状态迁移 | 动作 C | 冷却结束后恢复 | true | 明确需求 | R03 | action-c | 冷却中 | 冷却结束 | 可用 | 允许 |
| C23 | 状态迁移 | 关联字段 | 修改关联字段后的校验 | false | 补充项 | R02 | field-group | 已填写 A | 修改 B | 按最新内容校验 | 允许 |

## 5. 场景法

| id | method | target | description | required | required_reason | source_refs | component_id | flow_type |
|---|---|---|---|---|---|---|---|---|
| C24 | 场景法 | 页面核心元素 | 页面核心元素可见 | true | 明确需求 | R04 | page | 主流程 |
| C25 | 场景法 | 主流程 | 填写正确数据并完成动作 | true | 明确需求 | R04 | page | 主流程 |
| C26 | 场景法 | 异常流程 | 提交失败后停留当前页且不白屏 | false | 补充项 | R04 | page | 异常 |

## 6. 错误推测

| id | method | target | description | required | required_reason | source_refs | component_id | experience_type |
|---|---|---|---|---|---|---|---|---|
| C27 | 错误推测 | 输入框 | 前后空格和中间空格的处理 | false | 补充项 | R01 | field-group | 空格 |
| C28 | 错误推测 | 输入框 | 粘贴合法值 | false | 补充项 | R01 | field-group | 粘贴 |
| C29 | 错误推测 | 输入框 | 粘贴脏值 | false | 补充项 | R01 | field-group | 粘贴 |
| C30 | 错误推测 | 提交按钮 | 快速重复点击 | false | 补充项 | R04 | submit-button | 重复操作 |
| C31 | 错误推测 | 页面 | 刷新、后退、重新进入 | false | 补充项 | R04 | page | 页面生命周期 |

## 7. 正交 / 组合

使用 L4(2³) 覆盖任意两个因素的两两组合，不做 8 条全排列。

| id | method | target | description | required | required_reason | source_refs | component_id | factors | levels | orthogonal_row |
|---|---|---|---|---|---|---|---|---|---|---|
| C32 | 正交/组合 | 因素组合 | 三个因素的组合覆盖 | false | 补充项 | R01 | page | A/B/C | 各 2 个水平 | O1 |
| C33 | 正交/组合 | 因素组合 | 三个因素的组合覆盖 | false | 补充项 | R01 | page | A/B/C | 各 2 个水平 | O2 |
| C34 | 正交/组合 | 因素组合 | 三个因素的组合覆盖 | false | 补充项 | R01 | page | A/B/C | 各 2 个水平 | O3 |
| C35 | 正交/组合 | 因素组合 | 三个因素的组合覆盖 | false | 补充项 | R01 | page | A/B/C | 各 2 个水平 | O4 |

## 8. 安全测试（按需）

| id | method | target | description | required | required_reason | source_refs | component_id | attack_type |
|---|---|---|---|---|---|---|---|---|
| C36 | 安全测试 | 文本输入 | SQL payload 不改变业务判断，不暴露 SQL 错误 | false | 补充项 | R01 | field-group | SQL 注入 |
| C37 | 安全测试 | 回显输入 | XSS payload 不执行，不作为活动 HTML 渲染 | false | 补充项 | R01 | field-group | XSS |
| C38 | 安全测试 | 错误提示 | 错误提示不暴露 SQL、堆栈或内部服务名 | false | 补充项 | R01 | error-area | 错误泄露 |

## 9. 异常 / 容错（按需）

| id | method | target | description | required | required_reason | source_refs | component_id | failure_type |
|---|---|---|---|---|---|---|---|---|
| C39 | 异常/容错 | 提交/加载 | 达到项目定义的慢响应阈值时出现可观察反馈 | false | 补充项 | R04 | request-flow | 慢响应 |
| C40 | 异常/容错 | 请求 | 达到项目定义的超时阈值时结束等待并可恢复 | false | 补充项 | R04 | request-flow | 超时 |
| C41 | 异常/容错 | 提交/加载 | 断网时显示可读提示，不白屏 | false | 补充项 | R04 | request-flow | 断网 |
| C42 | 异常/容错 | 提交按钮 | 快速重复提交符合项目防重规则 | false | 补充项 | R04 | submit-button | 重复提交 |

## 说明

- 本文件只展示覆盖矩阵。完整交付还必须提供用例，并通过 `覆盖项` 引用矩阵编号。
- 安全、容错和正交组合是否保留，取决于页面风险、用户要求和已提供的项目约定。
- 未指定精确文案、阈值或优先级时写“待确认”，不要用本示例中的其他值补齐。
