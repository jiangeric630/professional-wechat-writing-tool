# Professional WeChat Writing Tool

一套可安装、可配置、带来源核验和人工审批关卡的专业公众号文章工作流。它帮助 Codex 从规格确认开始，经过研究、提纲、写作、独立审校和隐私预检，生成“已审核、未发布”的文章。

本仓库只包含通用流程和完全虚构的示例，不包含任何组织的内部知识、真实案件、客户信息或本地知识库。

## 它解决什么问题

- 把散落在提示词和个人习惯中的写作步骤变成稳定流程；
- 让受众、篇幅、文章类型、来源要求和语气通过配置调整；
- 对法律、财务、医疗、机构能力、个人信息等高风险内容提高审查等级；
- 在规格、提纲和成稿三个位置保留人工决定；
- 将“文章完成”与“授权发布”严格分开。

它不会自动登录公众号、同步草稿箱、生成配图或发布文章。这些都是需要单独授权的外部操作。

## 目录怎么读

```text
skill/       可安装的 Codex Skill
examples/    两套完全虚构的参数配置和安全样稿
tests/       结构、配置、隐私和安全默认值测试
.github/     GitHub 干净环境自动测试
```

Skill 内部采用渐进加载：`SKILL.md` 只保留核心执行步骤，详细流程、参数说明和安全边界位于 `references/`，产物模板位于 `assets/templates/`。

## 安装

Windows PowerShell：

```powershell
.\install.ps1
```

macOS 或 Linux：

```bash
sh ./install.sh
```

安装器默认放入当前用户的 Codex Skills 目录。它不会覆盖同名 Skill；如果目标已存在，会停止并提示先检查。

指定测试目录：

```powershell
.\install.ps1 -Destination 'C:\temp\codex-skills'
```

卸载时必须显式指定：

```powershell
.\install.ps1 -Uninstall
```

```bash
sh ./install.sh --uninstall
```

## 创建自己的配置

1. 复制最接近的示例 `profile.json`；
2. 放到项目的 `.professional-wechat/profile.json`；
3. 修改受众、用途、文章类型、篇幅、来源目录、风险触发词和隐私禁止词；
4. 不要把含真实机构名、客户名或私有路径的配置提交到公开仓库；
5. 运行配置验证。

```powershell
python .\skill\produce-professional-wechat-articles\scripts\validate_profile.py `
  .\.professional-wechat\profile.json
```

关键配置分为六组：

| 组 | 控制内容 |
|---|---|
| `length` | 短文和标准文章篇幅 |
| `source_policy` | 来源可追溯、允许读取的位置 |
| `risk_policy` | 何时升级为高风险路线、禁止出现什么 |
| `review_policy` | 人工关卡和最大修订轮次 |
| `style` | 语气及移动端阅读提醒阈值 |
| `privacy` | 禁止词、私有路径和常见个人信息扫描 |

## 使用

安装并重启 Codex 后，可以这样开始：

```text
使用 $produce-professional-wechat-articles，按照我的 profile 和指定来源，
为这个选题建立规格卡。先停在 H0，不要直接写全文。
```

工作流固定保留三个关卡：

- `H0`：确认受众、目的、篇幅、核心判断和边界；
- `H1`：确认读者路径、提纲和来源安排；
- `H2`：确认经过复核的文章，状态仍是 `reviewed_unpublished`。

## 四项改造是怎么完成的

### 1. 去专有化

先把原流程内容分为三类：

- 可公开的机制：任务图、来源追溯、独立审校和人工关卡；
- 应参数化的默认值：受众、篇幅、行业、来源位置和风险词；
- 必须排除的内容：机构事实、真实案例、内部规则、私人路径和历史文章。

去专有化不是替换名称，而是让任何执行步骤都不需要原组织语境才能成立。

### 2. 参数化

把原本写在流程正文中的行业默认值移入 `profile.json`。两个示例使用不同受众、篇幅和风险词，测试会确认两者确实产生不同配置，而不是只改显示名称。

### 3. 脱敏化

脱敏包含两层：

- 语义审查：判断匿名文本是否仍能间接识别真实组织、客户或案件；
- 确定性扫描：查找配置禁止词、私有路径、邮箱、手机号、身份证号和常见密钥格式。

运行文章预检：

```powershell
python .\skill\produce-professional-wechat-articles\scripts\preflight.py `
  --profile .\examples\legal-professional\profile.json `
  --target .\examples\legal-professional\safe-draft.md
```

程序扫描只能发现可表达成规则的风险，不能替代人工语义审查。

### 4. 安装化

Skill 使用标准目录、触发说明和界面元数据；安装脚本只复制这一目录，不需要修改用户项目。目标已存在时停止，卸载也必须显式执行，并且只能删除经过路径核验的同名目标。

## 验证

本地测试：

```powershell
python .\tests\run_tests.py
```

Skill 结构验证：

```powershell
python <skill-creator目录>\scripts\quick_validate.py `
  .\skill\produce-professional-wechat-articles
```

仓库上传后，GitHub Actions 会在 Linux 和 Windows 的干净运行环境中重复配置、预检和安装测试。Actions 配置存在不等于已经运行；必须以 GitHub 上真实的绿色运行记录为准。

## 发布前检查

- 私人配置没有被提交；
- 示例全部虚构；
- 仓库中没有真实组织、客户、案件、联系方式、密钥或绝对私人路径；
- 两套配置验证通过；
- 安装与卸载测试通过；
- GitHub Actions 首次真实运行通过；
- H2 仍不等于公众号发布授权。

## License

MIT。允许使用、修改和再分发，但保留许可证和版权声明。
