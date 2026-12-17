# Try TongFlow · 从一次真实任务开始

Select a skill in your host’s picker. The slash names below are shorthand. A host may expose a different invocation syntax, such as `$tongflow:teach` in Codex.

## Teach

> /teach 我知道强化学习的基本概念了，但不理解 PPO 为什么要限制概率比。拿一次具体动作的概率变化来解释，复习资料写成 Markdown。

Then try a follow-up.

> 先别换例子。我以为这个比值表示奖励变大了，我哪里理解错了？

Teach records the learner’s question and reasoning in the local topic structure. It can connect this conversation to later questions and produce separate study materials. Try asking what you originally thought about the probability ratio.

> /teach 以后讲算法时先演示一个具体输入。只在这次回答里省略公式。

The first request changes your Teach note. The second applies once. You can ask the agent to show the file path or edit it yourself.

## Organize

> /organize 用当前对话里的设计草稿、会议记录和实验图，做一个给下周接手同事看的主页。保留分歧和原始链接，不移动文件。

Organize can start with the supplied materials. If there are meaningful choices left, it can show three ways to scope or present the work. When you specify the outcome and permissions, it can proceed directly.

> /organize 上次整理的实验记录增加了两组结果。更新受影响的章节，保留我手改的摘要。

Organize can compare source records with the earlier collection. The agent should report missing access and preserve manually edited text.

## Together

> /organize 把我指定的四篇复习资料和这份实验记录串成一条阅读路线，原件留在原处。

Organize may read the materials you select. Teach continues to use the learner’s questions and feedback as evidence. Neither skill requires the other to be installed.
