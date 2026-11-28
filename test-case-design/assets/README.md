# 素材模板

这里放给人和 Agent 共用的输入/输出模板。

## 文件

```text
requirement-table-template.csv  需求表格输入模板
case-table-template.csv         用例表格输入/输出模板
case-template.md                单条用例块模板
```

CSV 使用 UTF-8 编码，可以直接用 Excel 打开，也可以另存为 `.xlsx`。

## 使用方式

- 输入表格文档：复制 `requirement-table-template.csv`，按列填写需求，再交给 skill。
- 输出表格：按 `case-table-template.csv` 的列整理或导入用例。
- 单条用例：按 `case-template.md` 的字段顺序输出。

不要改动模板的列名；新增业务信息放在“备注”列或需求正文中。
