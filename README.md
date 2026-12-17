<p align="center"><img src="assets/logo.svg" width="96" height="96" alt="TongFlow"></p>

# TongFlow

[Simplified Chinese](README.zh-CN.md) · [Installation and updates](docs/installation.md) · [Personal notes](docs/preferences.md) · [MIT](LICENSE)

Two independent agent skills for learning a subject over time and making scattered documents useful again. Install either skill on its own or get both in one plugin.

| Skill | Try asking | What you get |
| --- | --- | --- |
| [Teach](skills/teach/SKILL.md) | “Show me why binary search sometimes gets stuck. Save a Markdown worked example for later.” | An explanation now, study materials you can keep, and a local history of your questions and feedback. |
| [Organize](skills/organize/SKILL.md) | “Turn these meeting notes and design drafts into an onboarding guide. Leave the originals in place.” | A reading guide with links to the sources. Later updates can identify which sections need another look. |

Teach uses the learner’s own words to continue a lesson. Earlier handouts are for the reader. When the host supports delegation, a separate agent can prepare or revise them while the conversation continues. Organize starts from the conversation, files and links you supply. It asks before moving originals.

## Install

Choose **one route for each environment**. Direct skills and a plugin can otherwise show up together. The helpers use Python 3.10+ and its standard library. Only the first route needs Node.js with npx.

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

This registers the repository’s **Tong Plugins** marketplace. Open a new conversation and select `tongflow:teach` or `tongflow:organize`. Direct installations use the shorter names `teach` and `organize`.

### 3. Antigravity CLI

```sh
agy plugin install https://github.com/Cusnd/TongFlow
agy plugin list --json
```

Look for `tongflow` with both skills enabled. These installation links point to this repository. No public store listing is required.

## Keep your preferences

Ask Teach to “use a small numerical example before introducing notation from now on” or edit a UTF-8 `NOTE.md` directly. Each call checks the shared note and the relevant skill note.

```text
~/.config/tongflow/
├── NOTE.md
├── teach/NOTE.md
└── organize/NOTE.md
```

All three notes are optional. Existing users can keep their [previous paths](docs/preferences.md). Personal notes, the learning database and project records live outside the plugin. Keep them in private locations that your agent can access. Sharing data between machines requires your own sync or backup.

## Language

Teach and Organize reply, ask questions and create materials in the language you use. You can choose another language for a specific output. For example, you can discuss a lesson in Spanish and ask for an English study guide. The skills keep your original words and notes in their original language.

## What the host provides

Tool access, delegation, network access and connectors depend on your host. Installing the plugin grants no access to Notion, Google Drive or other accounts. Review what you share with an agent, including any local notes it reads.

[Examples](docs/examples.md) · [Contributing and tests](CONTRIBUTING.md) · [Changes](CHANGELOG.md)
