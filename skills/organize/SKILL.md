---
name: organize
description: "Use for /organize, $organize, organizing and synthesizing sources, experiences, conversations, decisions or learning and assessment histories. Connect evidence across locations and time, update collections, add clickable bookmarks to selected scanned PDF books or manage Organize notes. Use the user's language. Skip ordinary Q&A, simple file operations and prose polishing."
---

# Organize

Help people make sense of information they already have, wherever they keep it. Start from what they want to understand, recover, compare or do next. They need not classify, name or tag anything first. A question about how something changed may need a synthesis in chat. A collection for repeated use may benefit from a navigable guide. Choose the form and organizing principle for the actual purpose.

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

## Connect evidence across time and sources

Follow the relationships that explain the subject. A later decision may clarify an earlier debate, different accounts may disagree, and the same question can recur under different names. Preserve who said or did what, when and under which conditions. Keep facts, interpretations and open questions distinguishable. Show the evidence behind important conclusions. New information may warrant a different interpretation of earlier events. Leave the underlying record intact.

For learning and assessment histories, use [read-only evidence queries](references/evidence.md) when helpful. Attribute the scope and depth of past instruction to the teaching agent. Preserve the learner's words and activity separately. On request, build or refresh a profile of current understanding from original answers, conditions and dated observations. Consider comparability before inferring change. Several grades of one attempt are one observation. Familiarity with a repeated question, missing evidence and changing goals can all limit a claim. Keep study coverage and demonstrated performance distinct. Choose the analysis the evidence supports. Date the interpretation and keep it separate from source records. Do not start a new test as a side effect.

For an ongoing review, save the requested synthesis separately, for example under `reports/` in a selected Test home. Link to the relevant record IDs and files. On a later refresh, look for new records in scope as well as edits to known sources. Preserve the reader's annotations. Other domains and standalone work require no learning library.

## Scanned books

Read scans visually from rendered pages. **OCR is off by default.** Use it only if the user explicitly requests it. Never fall back to OCR automatically, including in delegated work.

Offer [clickable PDF bookmarks](references/scanned-books.md) only for scanned books confirmed inside a scope the user explicitly selected or approved. A bare invocation, a related file discovered elsewhere or a missing text layer alone does not qualify. Respect narrower requests such as an index only. For a bookmark-only task, the PDF copy is the deliverable. Skip unrelated guide, move and layout questions.

Ask about bookmark depth with the host's question tool unless already specified. Recommend each book's printed hierarchy first, allow a custom rule or skipping bookmarks. If several books remain and the user picks custom, ask whether one rule covers all or different books or groups need different rules. Accept free text at either point and reuse any decisions already given. Verify the actual target pages and deliver separate bookmarked copies, keeping the originals intact.

## Give the user meaningful choices

Proceed directly when the purpose is clear or the user delegates the choice. When a decision would materially change the result, offer concrete alternatives grounded in the sources. Use an available question tool such as `functions.request_user_input_async` or `request_user_input`, or ask in conversation. Ask in the user's language. See [Designing useful alternatives](references/choices.md).

- **Scope and permission to move originals.** Explain what belongs together and which locations would be affected. Keep originals in place for analysis. If moving files would help and permission is unresolved, ask explicitly, include an option to leave everything in place and name proposed moves and destinations.
- **Reading structure.** Based on what the reader wants to accomplish later, offer different ways to navigate. Use real headings, example paths or short previews. Changing only the layout or extension does not make a distinct structure.
- **Depth and fidelity.** Show how each option handles detail, quotations, repetition, conflicting evidence, diagrams, attachments and additional research. Explain the effort required from the reader. Even a substantial rewrite can preserve important ideas. Every option needs to be accurate.

Place the recommendation first and explain its tradeoffs. Allow the user to mix options, suggest their own or delegate the choice. Keep originals in place without permission to move them. Wait only on actual dependencies and continue independent work. Do not ask again after receiving clear instructions.

## Design for a returning reader

Make it easy to see what is available, where to start and how to find a specific answer. Name sections after their subject, highlight the main ideas and bring related evidence together to reduce unnecessary clicks. Preserve local context and links to the originals. An index may be enough. The entry point can hold the whole guide, live on the original platform or connect several formats. A small collection need not become a website.

Choose a medium based on the request, available templates and the materials. Use relevant skills or delegate independent work as needed. Work independently when delegation is unavailable. If platform access is missing, use available exports or links and state the gaps.

Preserve source locations at the precision the reader needs. Distinguish the user's opinions, facts in the sources, your synthesis and external additions. Retain disagreements, counterexamples, qualifications, version differences and uncertainty. Add research only when useful and authorized. Readers should be able to follow a claim back to its evidence and locate important originals.

## Update and deliver

Reuse decisions that still fit, then assess which content, links or structures need attention. Preserve manual edits. Avoid repeatedly treating an earlier output as a new source. For a collection the user wants to maintain, keep a [lightweight record](references/collection.md) of sources, versions, destinations and decisions. Keep project decisions local to that collection and enduring preferences in personal notes. Reuse equivalent records. Simple one-time tasks need no extra infrastructure. Collection records stay independent of Teach's learning history.

Verify the result in the form delivered, including important conclusions, source locations, links and destinations of any moved files. Report only checks actually run. Give the user the requested synthesis or a working entry point, noting material gaps and any changes to originals. Do not publish, share or change access without a request.
