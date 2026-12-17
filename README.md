<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="TongFlow"></p>

# TongFlow

[Simplified Chinese](README.zh-CN.md) · [Installation and updates](docs/installation.md) · [Personal notes](docs/preferences.md) · [MIT](LICENSE)

Five independent skills for people who want to understand a subject, check their own progress and decide what to do next. Install any skill on its own or combine them in one plugin.

| Skill | Try asking | What you get |
| --- | --- | --- |
| [Trajectory](skills/trajectory/SKILL.md) | “Leave short notes on these two books so I can find where each author introduces the same idea.” | Each book’s sequence, key ideas and methods, with the context and page references needed to reopen the original. |
| [Teach](skills/teach/SKILL.md) | “Show me why binary search sometimes gets stuck. Save a Markdown worked example for later.” | An explanation now, study materials you can keep, and a local history of your questions and feedback. |
| [Eval](skills/eval/SKILL.md) | “Compare what I've studied with my goal and the syllabus. What have I missed?” | Evidence of study coverage, gaps in the references themselves and suggestions with reasons. |
| [Testme](skills/testme/SKILL.md) | “Test my understanding of binary search. Then grade my proof.” | A choice of printable LaTeX, interactive HTML or Markdown, and feedback grounded in your answers. |
| [Organize](skills/organize/SKILL.md) | “How did our design change? Trace the decisions back to these notes and drafts.” | A synthesis or navigable guide that connects sources, preserves disagreements and can be updated. |

Trajectory reads the selected material closely and keeps [short, searchable notes](skills/trajectory/references/analysis.md) on what would be hard to find again. For substantial work, independent agents normally check the scope and acceptance criteria up front, then try the finished notes as new readers. If delegation is unavailable or declined, the lead performs both checks. Ask explicitly for independent research such as new proofs or solutions.

Teach uses the learner’s own words to continue a lesson. Earlier handouts are for the reader. When the host supports delegation, a separate agent can prepare or revise them while the conversation continues. Organize starts from the conversation, files and links you supply. It asks before moving originals.

Teach keeps a separate [record of what it explained](skills/teach/references/memory.md#teaching-records) and how far it went. For example, a lesson on binary search might trace the code without proving termination. Eval can distinguish those details under the same topic and judge their relevance to your current goal. It keeps what was taught separate from what you said, studied or demonstrated.

At setup, Teach offers an optional [reference folder](docs/preferences.md#external-references). Choose `reference/` inside your learning directory, select a folder of your own or skip it. The materials agent consults relevant sources by default. The agent teaching in chat reads them only on your explicit request.

Organize can add [clickable bookmarks to scanned PDF books](skills/organize/references/scanned-books.md) in a selection you specify. It reads rendered pages visually, leaves OCR off unless requested and saves separate copies. Follow each book's printed contents or set a common depth with exceptions.

## Study coverage and demonstrated understanding

Try `$eval $testme` together. Eval compares your studies with the reference materials and the requirements of your goal. Testme asks how you want to take each new test. You can also send it your own work to grade. A poor result on a proof leaves the history of studying that proof intact.

One learning history can serve many goals. Eval manages them in editable Markdown. The [Test library](docs/preferences.md#test-library) preserves the goal version, assessments, attempts and regrades. To examine change over time, ask Organize to connect those observations. Each skill works independently, with no prescribed study sequence.

## Install

Choose **one route for each environment**. Direct skills and a plugin can otherwise show up together. Trajectory needs file access for its notes. The other four skills use Python 3.10+ for preferences and records. The optional PDF helper uses PyMuPDF and a host with vision. Only the first route needs Node.js with npx.

### 1. Individual skills with npx

```sh
npx skills add Cusnd/TongFlow
```

Choose skills and agents in the installer. To install only Teach for Codex across projects, run `npx skills add Cusnd/TongFlow --skill teach -a codex -g`. The installer is [Vercel’s skills CLI](https://github.com/vercel-labs/skills). The npm package named `tongflow` belongs to a different project.

### 2. Codex Marketplace

```sh
codex plugin marketplace add Cusnd/TongFlow
codex plugin add tongflow@tong-plugins
```

This registers the repository’s **Tong Plugins** marketplace. Open a new conversation and select a skill such as `tongflow:eval`. Direct installations use `trajectory`, `teach`, `eval`, `testme` and `organize`.

### 3. Antigravity CLI

```sh
agy plugin install https://github.com/Cusnd/TongFlow
agy plugin list --json
```

Look for `tongflow` with all five skills enabled. These installation links point to this repository. No public store listing is required.

## Keep your preferences

Ask Teach to “use a small numerical example before introducing notation from now on” or edit a UTF-8 `NOTE.md` directly. Each call checks the shared note and the relevant skill note.

```text
~/.config/tongflow/
├── NOTE.md
├── trajectory/NOTE.md
├── teach/NOTE.md
├── eval/NOTE.md
├── testme/NOTE.md
└── organize/NOTE.md
```

All notes are optional. Existing users can keep their [previous paths](docs/preferences.md). Personal notes, learning and assessment libraries and project records live outside the plugin. Keep them in private locations that your agent can access. Sharing data between machines requires your own sync or backup.

## Language

All five skills reply, ask questions and create materials in the language you use. You can choose another language for a specific output. For example, you can discuss a lesson in Spanish and ask for an English study guide. The skills keep your original words and notes in their original language.

## What the host provides

Tool access, delegation, network access and connectors depend on your host. Installing the plugin grants no access to Notion, Google Drive or other accounts. Review what you share with an agent, including any local notes it reads.

[Why I built TongFlow (in Chinese)](docs/tongflow.zh-CN.md) · [Examples](docs/examples.md) · [Contributing and tests](CONTRIBUTING.md) · [Changes](CHANGELOG.md)
