<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="TongFlow"></p>

# TongFlow

[English](README.md) · [安装与更新](docs/installation.md) · [个人偏好](docs/preferences.md) · [MIT 许可证](LICENSE)

TongFlow 包含两项可以单独使用的 Agent Skill。Teach 让你下次学习时能接着自己的问题往下走。Organize 帮你把分散的文件、笔记和链接整理成日后能看懂的资料。

| Skill | 可以这样说 | 使用效果 |
| --- | --- | --- |
| [Teach](skills/teach/SKILL.md) | “二分查找为什么会死循环？拿一个只有两个数的数组推演，留份 Markdown 讲义。” | 在对话中直接讲解，把提问和反馈记到本地知识树，单独保存复习材料。 |
| [Organize](skills/organize/SKILL.md) | “把这些会议纪要和设计稿整理成新人入门主页，原件留在原处。” | 给出阅读顺序，链接到原始依据。下次可以查出哪些材料有变化。 |

Teach 用学习者本人的表述延续教学。旧讲义留给人复习，主讲 Agent 不回读旧讲义。宿主支持独立委派时，可以边讲解边让另一位 Agent 深入查证、制作资料。Organize 从当前对话、文件与链接出发，移动原件前会确认权限。

## 安装

**同一个环境只选一种安装方式**，避免插件和单项 Skill 重复出现。辅助脚本使用 Python 3.10+ 标准库。只有第一种方式需要带 npx 的 Node.js。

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

这样会注册本仓库提供的 **Tong Plugins** 市场。在新对话中选择 `tongflow:teach` 或 `tongflow:organize`。单项安装时名称为 `teach` 和 `organize`。

### 3. 用 Antigravity CLI 从 GitHub 安装

```sh
agy plugin install https://github.com/Cusnd/TongFlow
agy plugin list --json
```

在列表中查找 `tongflow`，确认其中同时有 `teach` 和 `organize`。以上安装入口直接使用本仓库，无需等待官方商店收录。

## 让它记住你的偏好

可以直接说“以后讲算法时先给我一个小例子，再总结一般规则”，也可以用编辑器维护 UTF-8 编码的 `NOTE.md`。下次调用时会读取最新的全局偏好和对应技能偏好。

```text
~/.config/tongflow/
├── NOTE.md
├── teach/NOTE.md
└── organize/NOTE.md
```

三个文件都可以留空或不创建。旧用户可继续使用[已有路径](docs/preferences.md)。偏好、学习库和项目记录保存在安装目录外。跨设备使用时需自行同步或备份。

## 语言

Teach 和 Organize 会跟随你当前使用的语言回答、提问和制作资料。你可以单独指定某份成品的语言。例如，用中文讨论算法时，可以要求生成一份英文讲义，对话仍然用中文。学习记录和个人偏好保留你的原话。

## 使用边界

提问面板、子 Agent、联网及对 Notion 和 Google Drive 的访问由宿主提供。安装本插件不会自动连接你的账户。Agent 读取的本地内容可能进入模型上下文，请按需授权。

[使用示例](docs/examples.md) · [贡献和测试](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)
