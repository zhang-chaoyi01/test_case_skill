# Test Case Skill

通用 UI 测试用例设计 skill：从页面需求提取 UI 模型，建立覆盖矩阵，生成可执行、可追溯的测试用例。

当前版本：`1.3.2`

## 目录

```text
test-case-design/                   通用 skill 源文件
  SKILL.md                          技能主说明
  METHODS.md                        测试设计方法操作卡
  SECURITY.md                       UI 层安全测试
  RELIABILITY.md                    异常 / 容错测试
  VALIDATION.md                     验证记录
  workbuddy-prompt.md               WorkBuddy 单文件提示词
  agents/                           Codex / OpenAI 技能元数据
  checklists/                       交付前检查清单
  examples/                         登录、注册、数据表格、文件上传、浮层等样例
  references/                       UI 模型 / 覆盖矩阵 / 用例契约

validation/                         历史验收记录
  registration-acceptance-v1.3.0.md 1.3.0 版注册页验收输出（历史）
```

发布 zip 不在源码仓库中，请从 Releases 下载。

本项目 PRD 和内部上下文不进入本仓库。

## 仓库

- Gitee：<https://gitee.com/zhang-chaoyi01/test-case-skill>
- GitHub：<https://github.com/zhang-chaoyi01/test_case_skill>

Gitee 为主源，GitHub 为镜像。

## 在 WorkBuddy 中使用

如果 WorkBuddy 支持文件夹/技能导入，使用 `test-case-design/`。

如果只支持单个提示词，使用：

```text
test-case-design/workbuddy-prompt.md
```

## 同步

```bash
git pull gitee master
# 修改后
git push gitee master --tags
git push github master --tags
```

## 版本

以 `test-case-design/CHANGELOG.md` 为准。
