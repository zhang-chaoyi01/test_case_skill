# 注册页用例模板 · 覆盖矩阵（外置）

> 与 `registration-form-example-external.md` 配套。校验时用 `--matrix-file` 指定本文件，用例文档本体不内嵌矩阵，预览时更干净。示例数据仅用于说明格式，不作为业务规则。

| id | method | target | description | required | required_reason | source_refs | component_id | 方法专属字段 |
|---|---|---|---|---|---|---|---|---|
| C01 | 边界值 | 用户名 | 输入 5 位用户名 | true | 方法推导 | R01 | username-input | boundary_type：离点 |
| C02 | 判定表 | 密码组合 | 密码正确，确认密码错误 | true | 明确需求 | R02 | password-group | rule_id：D01；condition_combo：密码合法，确认密码不一致；expected：阻止提交 |
| C03 | 判定表 | 同意协议 | 字段合法但协议未勾选 | true | 明确需求 | R03 | agreement-checkbox | rule_id：D02；condition_combo：字段合法，协议未勾选；expected：阻止提交 |
| C04 | 场景法 | 注册流程 | 所有字段合法且勾选协议后提交 | true | 明确需求 | R04 | registration-flow | flow_type：主流程 |
