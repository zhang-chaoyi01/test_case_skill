# Test Case Skill

通用 UI 测试用例设计 skill，以及对应的验收样例和上下文摘要。

当前版本：`1.3.1`

## 目录

```text
ui-case-design/                     技能源文件
  SKILL.md                          技能主说明
  METHODS.md                        测试设计方法操作卡
  SECURITY.md                       UI 层安全测试
  RELIABILITY.md                    异常 / 容错测试
  VALIDATION.md                     WorkBuddy 验证记录
  workbuddy-prompt.md               WorkBuddy 单文件提示词
  examples/                         登录、注册、数据表格、文件上传、浮层等样例
  references/                       模型 / 矩阵 / 用例契约

registration-acceptance-v1.3.0.md   注册页验收集
context-summary/                    项目上下文摘要
*.zip                               历史发布包
```

## 仓库

- Gitee：<https://gitee.com/zhang-chaoyi01/test-case-skill>
- GitHub：<https://github.com/zhang-chaoyi01/test_case_skill>

Gitee 为主源，GitHub 为镜像。

## 在 WorkBuddy 中使用

如果 WorkBuddy 支持文件夹/技能导入，使用 `ui-case-design/`。

如果只支持单个提示词，使用：

```text
ui-case-design/workbuddy-prompt.md
```

## 同步

```bash
git pull gitee master
# 修改后
git push gitee master --tags
git push github master --tags
```

## 版本

以 `ui-case-design/CHANGELOG.md` 为准。
