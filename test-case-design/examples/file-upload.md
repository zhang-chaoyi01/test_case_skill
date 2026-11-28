# 验收样例：附件上传

## 需求来源

| id | 来源 |
|---|---|
| R01 | 附件上传支持 JPG 和 PNG，单个文件不超过 5MB，单次最多选择 3 个文件。 |
| R02 | 上传成功后显示文件名、大小和“已上传”状态。 |
| R03 | 上传中可以点击“取消”停止当前上传。 |
| R04 | 文件类型或大小不符合要求时，不发起上传并显示“文件不符合要求”。 |

## 覆盖矩阵

| id | method | target | description | required | required_reason | source_refs | component_id | 方法专属字段 |
|---|---|---|---|---|---|---|---|---|
| upload-valid | 等价类 | 文件选择 | 选择 3 个不超过 5MB 的 JPG 或 PNG | true | 明确需求 | R01 | attachment-uploader | class_type：valid |
| upload-success | 状态迁移 | 上传流程 | 合法文件从待上传进入已上传 | true | 明确需求 | R02 | attachment-uploader | from_state：待上传；event：上传完成；to_state：已上传；allowed：允许 |
| upload-cancel | 状态迁移 | 上传流程 | 上传中取消当前上传 | true | 明确需求 | R03 | attachment-uploader | from_state：上传中；event：点击取消；to_state：已取消；allowed：允许 |
| upload-invalid-size | 边界值 | 文件大小 | 文件大小为 5MB + 1 字节 | true | 明确需求 | R04 | attachment-uploader | boundary_type：离点 |
| upload-invalid-type | 等价类 | 文件类型 | 选择 TXT 文件 | true | 明确需求 | R04 | attachment-uploader | class_type：invalid |

## 用例

```text
用例描述：[附件上传] 选择三个合法文件后全部上传成功。
用例性质：正例
优先级：P0
前置条件：1. 附件上传页可正常打开
2. 测试账号具有附件上传权限
测试数据：文件 1：photo-a.jpg，1MB
文件 2：photo-b.png，2MB
文件 3：photo-c.jpg，5MB
操作步骤：1. 点击附件上传入口
2. 同时选择三个测试文件
3. 点击“上传”
4. 等待上传完成
预期结果：1. 三个文件都出现在附件区域
2. 每个文件显示文件名和大小
3. 三个文件都显示“已上传”
后置与清理：附件区域存在三个测试文件；删除三个测试附件并清理测试文件
状态与依据：可执行-需求原文
覆盖项：upload-valid, upload-success
需求来源：R01, R02
对象：Web 桌面 / 文件上传
```

```text
用例描述：[附件上传] 上传中取消当前文件。
用例性质：正例
优先级：P1
前置条件：1. 测试工具可以把上传请求延迟到用户完成取消操作
2. 附件上传页可正常打开
测试数据：文件：photo-cancel.jpg，2MB
操作步骤：1. 选择 photo-cancel.jpg
2. 点击“上传”
3. 在请求完成前点击“取消”
4. 查看文件状态
预期结果：1. 当前上传停止
2. 文件不显示“已上传”
3. 页面仍可继续选择文件
后置与清理：测试文件未保存在业务记录中；恢复上传延迟设置并删除测试文件
状态与依据：可执行-需求原文
覆盖项：upload-cancel
需求来源：R03
对象：Web 桌面 / 文件上传
```

```text
用例描述：[附件上传] 文件超过 5MB 时不发起上传。
用例性质：反例
优先级：P1
前置条件：1. 附件上传页可正常打开
2. 已准备一个大小为 5MB + 1 字节的 JPG 测试文件
测试数据：文件：photo-too-large.jpg
文件大小：5MB + 1 字节
操作步骤：1. 选择 photo-too-large.jpg
2. 查看文件区域
3. 尝试点击“上传”
预期结果：1. 页面显示“文件不符合要求”
2. 该文件不进入已上传状态
3. 不发起上传请求
后置与清理：业务记录没有新增附件；删除边界测试文件
状态与依据：可执行-需求原文
覆盖项：upload-invalid-size
需求来源：R04
对象：Web 桌面 / 文件上传
```

```text
用例描述：[附件上传] TXT 文件不进入上传流程。
用例性质：反例
优先级：P1
前置条件：1. 附件上传页可正常打开
2. 已准备 TXT 测试文件
测试数据：文件：notes.txt
文件大小：1KB
操作步骤：1. 选择 notes.txt
2. 查看文件区域
3. 尝试点击“上传”
预期结果：1. 页面显示“文件不符合要求”
2. 该文件不进入已上传状态
3. 不发起上传请求
后置与清理：业务记录没有新增附件；删除 TXT 测试文件
状态与依据：可执行-需求原文
覆盖项：upload-invalid-type
需求来源：R04
对象：Web 桌面 / 文件上传
```
