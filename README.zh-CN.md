<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="TongFlow"></p>

# TongFlow

[English](README.md) · [安装与更新](docs/installation.md) · [个人偏好](docs/preferences.md) · [MIT 许可证](LICENSE)

学习的主体是人。TongFlow 的五项技能帮助你理解知识、检验自己的判断、回顾经历，自己决定下一步。每项技能都可以单独使用，也可以装在同一个插件里按需组合。

| Skill | 可以这样说 | 使用效果 |
| --- | --- | --- |
| [Trajectory](skills/trajectory/SKILL.md) | “给这两本书留份简短备注，方便我回头找两位作者各自引出同一个问题的地方。” | 按原书顺序记下关键概念、方法、必要的上下文和准确页码。 |
| [Teach](skills/teach/SKILL.md) | “二分查找为什么会死循环？拿一个只有两个数的数组推演，留份 Markdown 讲义。” | 在对话中直接讲解，把提问和反馈记到本地知识树，单独保存复习材料。 |
| [Eval](skills/eval/SKILL.md) | “对照我的目标和课程大纲，看看还有哪些内容没学。” | 核对学习记录，找出学习和参考资料各自的缺口，给出有依据的建议。 |
| [Testme](skills/testme/SKILL.md) | “出题测测我对二分查找的理解，再帮我批改证明。” | 可选 LaTeX 打印卷、交互式 HTML 或 Markdown，依据实际作答评分和讲解。 |
| [Organize](skills/organize/SKILL.md) | “我们为什么改了这个设计？结合会议记录和草稿还原决策过程。” | 串联分散的证据，保留分歧和来源，形成可以更新的分析或阅读指南。 |

Trajectory 仔细读完选定的资料，把日后难找、容易误读的地方写成[简短的阅读备注](skills/trajectory/references/analysis.md)。实质性整理默认先请独立 Agent 核对范围和验收条件，完成后再请新读者试查并回原件核实。无法委派或你要求单独完成时，由主 Agent 自行复查。另写证明、独立解题等研究只在你明确要求时开展。

Teach 用学习者本人的表述延续教学。旧讲义留给人复习，主讲 Agent 不回读旧讲义。宿主支持独立委派时，可以边讲解边让另一位 Agent 深入查证、制作资料。Organize 从当前对话、文件与链接出发，移动原件前会确认权限。

Teach 会[单独记录实际讲授的内容和深度](skills/teach/references/memory.md#teaching-records)。例如，同样在“二分查找”下，可以记下这次逐步推演了代码，但没有证明算法一定终止。Eval 会根据你当前的目标判断这一区别是否重要，分清 Agent 讲过什么、你自己学过什么，以及作答体现了什么。

初始化 Teach 时，可以在学习目录中启用 `reference/`、指定自己的文件夹，或不启用[外部参考资料库](docs/preferences.md#external-references)。制作复习资料的子 Agent 默认会查阅与本课相关的原始资料。主讲 Agent 只有在你明确要求时才会查阅。

Organize 可以为你明确选定范围内的[扫描书添加可跳转的 PDF 书签](skills/organize/references/scanned-books.md)。它直接看页面图像，默认不做 OCR，生成带书签的副本。目录可以按各书原有层级保留，也可以统一设置深度、分组或逐本指定例外。

## 学过什么，掌握了多少

可以一起调用 `$eval $testme`。Eval 对照参考资料和目标要求，检查你学过什么。Testme 每次出新卷都会让你选择形式，也能直接批改你带来的作答。即使某道证明题得了零分，你曾经学习这段证明的经历仍然成立。

同一份学习经历可以用于多个目标。Eval 用可编辑的 Markdown 管理目标，[Test 库](docs/preferences.md#test-library)保留当时的目标版本、评估、试卷、历次作答和复核结果。想了解长期变化时，再请 Organize 结合历史证据分析。没有必须遵循的学习顺序。

## 安装

**同一个环境只选一种安装方式**，避免插件和单项 Skill 重复出现。Trajectory 直接读写文本文件。其他四项技能的偏好和记录工具使用 Python 3.10+ 标准库。扫描书功能需要宿主能查看图片，配套的可选 PDF 脚本使用 PyMuPDF。只有第一种方式需要带 npx 的 Node.js。

### 1. 用 npx 按需安装

```sh
npx skills add Cusnd/TongFlow
```

在安装器里选择技能、宿主和安装范围。只给 Codex 全局安装 Teach 可以用 `npx skills add Cusnd/TongFlow --skill teach -a codex -g`。这里使用 [Vercel 的 skills CLI](https://github.com/vercel-labs/skills)。npm 上的 `tongflow` 包属于另一个项目。

### 2. 用 Codex Marketplace 安装整套插件

```sh
codex plugin marketplace add Cusnd/TongFlow
codex plugin add tongflow@tong-plugins
```

这样会注册本仓库提供的 **Tong Plugins** 市场。在新对话中选择对应技能，例如 `tongflow:eval`。单项安装时名称为 `trajectory`、`teach`、`eval`、`testme` 和 `organize`。

### 3. 用 Antigravity CLI 从 GitHub 安装

```sh
agy plugin install https://github.com/Cusnd/TongFlow
agy plugin list --json
```

在列表中查找 `tongflow`，确认五项技能均已启用。以上安装入口直接使用本仓库，无需等待官方商店收录。

## 让它记住你的偏好

可以直接说“以后讲算法时先给我一个小例子，再总结一般规则”，也可以用编辑器维护 UTF-8 编码的 `NOTE.md`。下次调用时会读取最新的全局偏好和对应技能偏好。

```text
~/.config/tongflow/
├── NOTE.md
├── trajectory/NOTE.md
├── teach/NOTE.md
├── eval/NOTE.md
├── testme/NOTE.md
└── organize/NOTE.md
```

所有偏好文件都可以留空或不创建。旧用户可继续使用[已有路径](docs/preferences.md)。偏好、学习库、测评库和项目记录保存在安装目录外。跨设备使用时需自行同步或备份。

## 语言

五项技能都会跟随你当前使用的语言回答、提问和制作资料。你可以单独指定某份成品的语言。例如，用中文讨论算法时，可以要求生成一份英文讲义，对话仍然用中文。学习记录和个人偏好保留你的原话。

## 使用边界

提问面板、子 Agent、联网及对 Notion 和 Google Drive 的访问由宿主提供。安装本插件不会自动连接你的账户。Agent 读取的本地内容可能进入模型上下文，请按需授权。

[我为什么做 TongFlow](docs/tongflow.zh-CN.md) · [使用示例](docs/examples.md) · [贡献和测试](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)
