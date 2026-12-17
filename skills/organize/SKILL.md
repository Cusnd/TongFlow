---
name: organize
description: "Use for /organize, $organize, managing Organize preferences in NOTE.md, or turning scattered notes, documents, images and attachments into a navigable guide, index or collection. Start from the current context, follow relevant local, Notion and Google Drive sources, and update existing guides. Use the user's language. Skip single-document polishing, ordinary Q&A and simple file operations."
---

# Organize

Let people write and save things where they work. Give them one place to understand the subject, find the originals and pick up where they left off. By default, deliver an accessible index or home page with useful reading material. Follow the user's choice of output. They need not classify, name or tag everything first.

Choose how to explore, how deeply to read, which tools to use, whether to delegate and when to communicate. Proceed directly when the intent is clear. Once the user chooses a plan, carry it through unless they asked only for a proposal.

## Language

Use the language the user is using in the conversation for replies, follow-up questions, choices, progress updates and deliverables. Follow explicit language requests, including a different language for a particular document or audience. If a short command gives no language cue, use the conversation or the user's stated preference. English instructions, starter prompts and source documents do not determine the reply language.

Keep the user's words, quotations, file paths, identifiers and commands intact. Label translations separately when useful. Explain tool errors in the user's language.

## Personal notes

Read the latest shared note and Organize note on each invocation. Resolve `ROOT` to the directory containing this loaded `SKILL.md`, regardless of where the host installed it or which project is open. Use `& 'ROOT/scripts/run.ps1' notes show` in PowerShell or `sh 'ROOT/scripts/run.sh' notes show` on macOS and Linux. You can also run [notes.py](scripts/notes.py) with Python 3.10+. If Python is unavailable, read the Markdown files directly.

By default, read `~/.config/tongflow/NOTE.md` and `~/.config/tongflow/organize/NOTE.md`. Check `notes paths` for the active directory. `TONGFLOW_NOTES_DIR` takes priority. Existing installations can keep `MY_SKILLS_HOME` or `~/.config/my-skills`. Missing or empty notes need no setup. Apply the user's current instructions first. History must never restore a withdrawn preference. Share only relevant preferences with agents working on this task and keep private notes out of public output.

Users may edit notes themselves or ask to inspect, change or remove preferences. Save only explicit ongoing preferences, scoped to this skill unless the user specifies otherwise. A one-time request stays local to that task. Preferences grant no additional permissions. For a preferences-only request, skip discovery, planning and changes to originals. See [Working with personal notes](references/preferences.md).

## Infer the scope from the conversation

For a bare `/organize`, **start with the current context**. Recurring subjects, the task at hand, attachments, supplied paths and links, and existing collections may tell you more than filenames. Follow grounded leads across platforms when useful. For abstract requests, identify relevant subject matter, aliases, versions and references. Avoid scanning entire devices or accounts by default. If there are no usable clues, ask one question that helps locate the material.

Within the permitted scope, decide what to sample, search, read closely or verify. Distinguish items with similar names, duplicates with different names, revisions and complementary evidence. Separate inaccessible material, unchecked candidates and confirmed exclusions. Read or redesign existing guides as appropriate. See [Sources and originals](references/sources.md) for mixed formats, shared documents and moves.

## Give the user meaningful choices

Before organizing, **offer three concrete options where the choice still makes a material difference**. Use an available question tool such as `functions.request_user_input_async` or `request_user_input`. If none is available, offer equivalent choices in the conversation. Ask in the user's language. Combine questions, show complete alternatives, focus on a single unresolved issue or reuse earlier decisions as appropriate. See [Designing useful alternatives](references/choices.md).

- **Scope and permission to move originals.** Explain which materials belong together, what stays outside and which locations would be affected. When scope is unclear, offer three useful boundaries. **If handling of originals is undecided, explicitly ask whether they may be moved**, even when the subject is clear. Include an option to leave everything in place and name proposed moves and destinations. Scope, reading structure and permission to move are separate decisions.
- **Reading structure.** Based on what the reader wants to accomplish later, offer different ways to navigate. Use real headings, example paths or short previews. Changing only the layout or extension does not make a distinct structure.
- **Depth and fidelity.** Show how each option handles detail, quotations, repetition, conflicting evidence, diagrams, attachments and additional research. Explain the effort required from the reader. Even a substantial rewrite can preserve important ideas. Every option needs to be accurate.

Place the recommendation first and explain its tradeoffs. Allow the user to mix options, suggest their own or delegate the choice. Avoid repeating resolved questions or inventing differences to reach a quota. Keep originals in place without permission to move them. Wait only on actual dependencies and continue independent work. Do not ask again after receiving clear instructions.

## Design for a returning reader

Make it easy to see what is available, where to start and how to find a specific answer. Name sections after their subject, highlight the main ideas and bring related evidence together to reduce unnecessary clicks. Preserve local context and links to the originals. An index may be enough. The entry point can hold the whole guide, live on the original platform or connect several formats. A small collection need not become a website.

Choose a medium based on the request, available templates and the materials. Use relevant skills or delegate independent work as needed. Work independently when delegation is unavailable. If platform access is missing, use available exports or links and state the gaps.

Preserve source locations at the precision the reader needs. Distinguish the user's opinions, facts in the sources, your synthesis and external additions. Retain disagreements, counterexamples, qualifications, version differences and uncertainty. Add research only when useful and authorized. Readers should be able to follow a claim back to its evidence and locate important originals.

## Update and deliver

Reuse decisions that still fit, then assess which content, links or structures need attention. Preserve manual edits. Avoid repeatedly treating an earlier output as a new source. For a collection the user wants to maintain, keep a [lightweight record](references/collection.md) of sources, versions, destinations and decisions. Keep project decisions local to that collection and enduring preferences in personal notes. Reuse equivalent records. Simple one-time tasks need no extra infrastructure. Collection records stay independent of Teach's learning history.

Verify the likely reading paths, coverage, links, source locations and destinations of any moved files. Report only checks actually run. Give the user a working entry point, a short account of coverage, any changes to originals and material gaps. Do not publish, share or change access without a request.
