# 本地学习库操作

脚本只需 Python 3.10+ 标准库。不要把示例数据写入真实学习库。

将 `ROOT` 替换为本技能入口所在的绝对目录。启动器寻找 Python 3.10+。也可以使用现有解释器直接执行对应的 `scripts/teach.py` 并传入相同参数。详见 [运行环境](preferences.md)。

```sh
# macOS / Linux 示例
sh 'ROOT/scripts/run.sh' teach status
```

```powershell
$run = Join-Path 'ROOT' 'scripts/run.ps1'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
& $run teach status
```

所有命令输出 UTF-8 JSON。写入命令接受标准输入的 JSON **数组**或 `--input 文件`。保留原话中的引号、反斜杠和换行时用 JSON 序列化，避免 shell 展开。每条操作要有 `op`。失败返回非零，整批数据库操作回滚。检查错误后再试。`apply --key 唯一批次号` 可安全重试同一数组，建议使用稳定消息标识加操作用途。用户后来再次提问需用新的批次号。

## 初始化与位置

`status` 只读，返回 `initialized`、`home` 和 `library`，已初始化时还返回近期主题和可用资源。默认使用 `~/Documents/Codex/Teach`。自选长期位置时，仅首次在 `init` 后加 `--location 绝对路径`，脚本把路径记录在默认位置的 `.teach/location.json`。环境变量 `TEACH_HOME` 可覆盖默认位置。`--home 目录` 放在子命令前，优先于环境变量，只操作指定库，不写默认位置。测试或独立学习库的**每次调用**都带上相同的 `--home`。切勿在未核对路径时重建旧库。

仅在授权已明确时登记教学形式。以下仅示意用户已同意的情况。自然语言形式无需模板文件，允许多种形式共存。

```powershell
@'
[
  {"op":"format","name":"自由形式","basis":"approved","guidance":"根据内容自行选择形式，保证脱离对话也能复习。"}
]
'@ | & $run teach init
```

- `format` 以 `name` 标识，`basis` 取 `provided`、`approved` 或 `used`，`guidance` 保留用户描述。仅有可核实的使用经历时才登记 `used`。可选 `template` 是独立模板文件或目录的绝对路径，不填则无需实体模板。不可用历史讲义充当模板。当前指定的载体可据原话登记，尊重一次性限定。
- `source` 例如 `{"op":"source","name":"指定教材","ref":"~/Textbooks/book.pdf"}`。登记用户认可、可供后续使用的原始资料路径或 HTTP(S) 链接。模板和本地原始资料都要在成品目录之外。使用时核对可用性。
- 两种资源均可用 `apply` 按同名局部更新。停用示例为 `{"op":"format","name":"自由形式","enabled":false}`。不要强行为本次临时要求建立全局偏好。

## 可选的上下文查询

以下查询可单独使用、自由组合，或在已有上下文充足时跳过。目录可供联想和定位，不要求沿树从上到下阅读。

```powershell
& $run teach find 'PPO' --topics-only
& $run teach tree rl
& $run teach context ppo --limit 12
```

- `status` 的 `outline` 用缩进表达知识目录，行首为 ID，方括号内为该节点关联的记录总数。大目录按层收起深处分支，`(+N)` 指还有 N 个直接子节点，`hidden_topics` 为总折叠数。用 `tree [ID]` 获取子树或全树，用 `find 词 --topics-only` 搜索名称、别名和 ID。以上均不返回问题正文。
- `context ID [ID ...]` 只读取所选主题的问答与相关成品元数据，同时给出知识路径、子节点、直接关联、适用的全局和祖先及本主题目标、可用形式和原始来源。选择 `context ppo` 不会自动读取发展史问答，选择 `context ppo ai-history` 则一起读。跨节点关联的同一条原话只返回一次。
- `find 词` 还会匹配原话、语境和成品标题。看 `replaced_by` 区分已修正的原话。`find` 和 `context` 均可调整 `--limit`，重要的早期问题可按词补查。
- `export` 导出可移植的 JSON 记录和索引，仅用于用户要求的导出。备份或迁移时还要保存 `.teach/learning.sqlite3`、`library/` 和外部模板、原始资料。成品路径相对 `library`，独立资源的绝对路径需按需更新。

## 原话与知识结构

下例表示两次独立交互。仅在用户确有对应输入时写入。新主题选唯一稳定的字符串 ID，不用层级路径。已有主题用原 ID。

```powershell
@'
[
  {"op":"topic","id":"rl","name":"强化学习","aliases":["RL"]},
  {"op":"topic","id":"ppo","name":"近端策略优化","aliases":["PPO"],"parent":"rl"},
  {"op":"event","kind":"question","text":"给我讲讲RL和PPO","topics":["rl","ppo"]}
]
'@ | & $run teach apply --key demo-first

@'
[
  {"op":"topic","id":"ai","name":"人工智能","aliases":["AI"]},
  {"op":"edit","id":"rl","parent":"ai"},
  {"op":"topic","id":"ai-history","name":"人工智能发展史","parent":"ai"},
  {"op":"event","kind":"question","text":"人工智能是怎么发展起来的？","topics":["ai-history"]}
]
'@ | & $run teach apply --key demo-second
```

`event` 的 `kind` 可选 `question`、`reasoning`、`answer`、`feedback`、`correction`、`self_report`、`goal`。其中 `answer` 只指用户作答。默认记录当前 UTC 时间。补录时可用带时区的 `at`。`text` 是原话，`context` 仅补足指代。按需截取完整的原话片段，避免复制用户引用的大段旧讲义。新记录中只有明确的全局目标可用空的 `topics`。确定取代旧表述时，新记录可用 `supersedes` 指向原记录的整数 ID，旧记录仍可查。不要把时间不同的普通追问互相覆盖。

```json
[
  {"op":"event","kind":"feedback","text":"这里我还是没懂。","context":"PPO 负优势情形下的裁剪方向","topics":["ppo"]},
  {"op":"event","kind":"reasoning","text":"是不是因为当前这批数据来自旧策略？","topics":["rl"]}
]
```

按需调整关系，优先核对受影响的分支。

| 操作 | 字段与语义 |
|---|---|
| `edit` | `id` 加任意待改的 `name`、`parent`、`aliases`。父节点为 `null` 表示根。改名默认保留旧名作别名，显式给出别名数组会整体替换。 |
| `link` / `unlink` | `src`、`kind`、`dst`。可选 `prerequisite` 表示 src 需要 dst，`applied_in` 表示 src 应用于 dst，`related` 表示一般关联。 |
| `merge` | `id` 合并进 `into`，保留目标 ID，迁移子节点、别名、原话、资料和关联。同名歧义先核实。 |
| `retag` | `entity` 取 `event` 或 `artifact`，`id` 为相应记录 ID，`topics` 为完整新归属。拆分时先建新节点再逐条重新归属。 |
| `remove` | `id` 指向无原话、资料及跨节点关系的冗余分类。子节点上移，受引用节点拒绝移除。删除分类不会删除文件。 |

## 登记成品

`apply` 的 `changes` 按输入顺序返回实际 ID。资料子 Agent 检查完成后，用真实记录 ID 和文件路径登记。例如下面的文件必须已存在，格式名必须已启用。

```json
[
  {"op":"artifact","id":"lesson-01","title":"理解 PPO 的策略更新","format":"自由形式","path":"2026/lesson-01/index.html","topics":["ppo","rl"],"events":[1]}
]
```

`revise` 传旧成品 `id` 与变更字段，新增 `events` 会追加关联，若给 `topics` 则整体替换。新旧版本都要能检索时另建 `artifact`。只登记定位信息，不存正文、摘要或知识结论。

## 升级、位置与旧偏好

本版沿用原有默认数据位置、`TEACH_HOME`、`--home`、自选位置登记及 SQLite 版本 1。`MY_SKILLS_HOME` 只影响个人 Note。新建或迁移学习库请使用安装包之外的私有目录。查不到预期库时先核对环境变量、账户和路径，不要静默新建替代库。遇到未知数据库版本应保留原件，不能重置。

`status` 的 `legacy_preference_count` 表示旧库仍可回顾的偏好数。`context` 默认给出 `goals`，不把旧 `preference` 记录作为当前偏好。`legacy-preferences` 仅在用户希望查看或迁入时读取旧记录。兼容旧查询可用 `context ID --legacy-preferences` 得到旧字段 `goals_and_preferences`，仅作历史回顾。`find` 与 `export` 仍保留历史原话。不要自动导入、覆盖现有 Note 或在空白后重新填充。要迁入时按用户选择合并，去重、保留主题范围，核实写回。用户可能只要求修改偏好，不同时创建学习记录。
