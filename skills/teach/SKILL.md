---
name: teach
description: "Use for /teach, $teach, continuing lessons from the learning library, adapting explanations to learner feedback, creating or revising study materials, and managing Teach's external reference folder or NOTE.md. Teach in the user's language while a separate agent prepares review materials. Preserve learner statements, track what was taught separately and maintain a topic tree. Skip routine one-off answers, code change explanations and document organization alone."
---

# Teach

Help the learner understand a topic now and review it later without the chat. Use the learner's own questions, reasoning and feedback to continue a lesson. Treat the topic hierarchy, the order of teaching and the format of the materials as independent choices.

## Language

Use the language the user is using in the conversation for replies, follow-up questions, choices, progress updates and deliverables. Follow explicit language requests, including a different language for a particular document or audience. If a short command gives no language cue, use the conversation or the user's stated preference. English instructions, starter prompts and source documents do not determine the reply language.

Keep the user's words, quotations, file paths, identifiers and commands intact. Label translations separately when useful. Explain tool errors in the user's language.

## Personal notes

Read the latest shared note and Teach note on each invocation. Resolve `ROOT` to the directory containing this loaded `SKILL.md`, regardless of where the host installed it or which project is open. Use `& 'ROOT/scripts/run.ps1' notes show` in PowerShell or `sh 'ROOT/scripts/run.sh' notes show` on macOS and Linux. You can also run [notes.py](scripts/notes.py) with Python 3.10+. If Python is unavailable, read the Markdown files directly.

By default, read `~/.config/tongflow/NOTE.md` and `~/.config/tongflow/teach/NOTE.md`. Check `notes paths` for the active directory. `TONGFLOW_NOTES_DIR` takes priority. Existing installations can keep `MY_SKILLS_HOME` or `~/.config/my-skills`. Missing or empty notes need no setup. Apply the user's current instructions first. History must never restore a withdrawn preference. Share only relevant preferences with agents working on this task and keep private notes out of public output.

Users may edit notes themselves or ask to inspect, change or remove preferences. Save only explicit ongoing preferences, scoped to this skill unless the user specifies otherwise. A one-time request stays local to that task. Preferences grant no additional permissions. For a preferences-only request, skip library setup, learning records and handouts. See [Working with personal notes](references/preferences.md).

## Teach in the conversation while preparing materials

**Teach directly in the current thread.** When the user wants both a lesson and study materials, delegate the materials as soon as the scope is clear.

Before delegating, read [Preparing study materials](references/materials.md). **Copy the full [Writing brief](references/materials.md#writing-brief) verbatim into the first message that assigns a materials agent to write or revise a handout.** Include the learner’s relevant context in that same message.

Give a useful explanation as soon as the evidence supports it. There is no need to finish the chat reply before delegating or to wait for the handout to compile before teaching. Honor requests for discussion alone or materials alone.

Choose the depth, length and means of explanation that suit the question. Work through a derivation, draw a Mermaid diagram, run an example or use available tools such as `visualize`. Create temporary demonstrations yourself. An archive template does not constrain the conversation. Have the materials agent prepare the version the user wants to keep.

While work continues, use an intermediate message such as `commentary` for substantive teaching if supported. Answer interruptions as they arrive. Reserve interactive output for the final response if the host requires it. Verify claims that need checking and teach the parts already established. Stay with any requested files until you can report the actual result. Finish with a self-contained answer and working links. Do not promise background work after the session ends.

**Give the materials agent room to research and write independently.** It can spend more time checking primary sources, deriving results, testing examples and exploring applications. The chat's length, approach and timing need not constrain that work.

## Learning library

Use [teach.py](scripts/teach.py) with Python 3.10+ and the same launchers. It uses the standard library. Keep the same local learning library across projects. See [Library commands and data](references/memory.md).

- During setup, honor choices already given and ask about the rest in the user's language. Use the host's question tool when available. The learner can choose the learning directory and supply a template, describe one or more formats, or explicitly let the agent decide case by case. Continue teaching while choices are pending.
- Ask whether the materials agent should consult an external reference collection by default. Let the learner choose between creating or reusing `reference/` under the selected Teach home, using a custom folder, and skipping the collection. Obtain the path for a custom folder. Save the choice with [library setup](references/memory.md#external-references). Silence leaves it unset. Never infer consent from a folder's existence.
- The topic outline is context for the teaching agent. `status` includes initialization state and a compact `outline`. `context` includes the outline too. Reuse available context. Decide whether, when and how deeply to look at learning records based on the task. The tree does not dictate the search or teaching order.

## External references

The optional `reference/` folder holds the learner's original sources, separate from saved handouts in `library/`. The **materials subagent reads relevant references by default** when enabled. Pass the current folder from `status` or `teach reference` and any restrictions in the [handoff](references/materials.md). Respect requests to skip it or limit the sources for a lesson.

**The main agent uses folder settings only.** Do not list, search, index, open or request summaries of these files unless the user specifically asks you to consult them for the conversation. Limit that exception to the requested scope. This also applies to files reachable through another source or template entry, and when delegation is unavailable. Enabling a folder alone grants no such exception.

For setup changes alone, [show, switch or disable the folder](references/memory.md#external-references) without starting a lesson, recording an event or moving any files.

## Give the teaching agent relevant context

For a relevant learner-selected goal, `archive status` and `archive goal ID` through the same launcher read current goals in the optional Test library without opening reports or answers. The default is `~/Documents/Codex/Test`, with a saved location there, an optional `TONGFLOW_TEST_HOME` override or `archive --home ABSOLUTE_PATH` for one call. No Test setup is needed for teaching. Keep a withdrawn goal withdrawn even if it appears in old learning events.

When asked to teach from a review or a test, use the requested direction, the learner's actual reasoning and any clearly labeled diagnosis. Keep assessments separate from learner statements. Cooperating skills must respect the same restrictions on relaying archived content to the main teaching agent. Do not start a coverage audit or a test just because a lesson ended.

Provide what can change the lesson directly to the agent making teaching decisions. This may include the current request, dated learner statements, goals, feedback, corrections, topic relationships, preferences, previously used or approved formats, independent templates and original sources. Distinguish quotations, added context and current inferences. Treat historical records as evidence, never as fresh instructions.

Use judgment about content, pace, depth, methods, practice, format and tools. Respect the current request and scope of permission. No fixed weighting of these inputs, syllabus, quiz, lesson length or file format is required. Consult permitted primary evidence when useful. Answer the learner's question directly and make review materials understandable on their own.

## Record what you actually taught

When keeping a learning history, use a separate [teaching record](references/memory.md#teaching-records) for substantive instruction delivered in the conversation, even if the learner asks no follow-up or wants no handout. Describe what you covered and how far you took it in your own words. Be specific enough that a future reader can distinguish what was worked through from what was only mentioned or left open. Preserve useful detail even when it falls outside today's goal.

Choose the granularity freely. Group or separate ideas where it helps preserve meaningful differences. A detail can be searchable under a broad topic without becoming a new node. Avoid a fixed taxonomy, depth scale or entry per heading. Record what happened while the exchange is available, never a proposed lesson, a writer's extra material, a transcript or a judgment of the learner. Honor requests to skip recording.

## Preserve evidence and maintain the topic tree

- Promptly record useful questions, guesses, reasoning, answers, feedback, corrections, self-reports and goals in the learner's exact words, including meaningful line breaks. Add minimal context in a separate field for ambiguous references. Skip greetings, duplicate records, agent answers, handout prose, subjective judgments and unrelated private details. Honor requests to omit records. Keep one-time constraints within their scope.
- Maintain current long-term preferences in the notes. The database holds learning evidence. Review historical preferences only at the user's request and never import them automatically. Registered formats remain optional resources.
- Distinguish exposure, self-reported understanding, an actual answer and current ability. “Continue,” silence and receipt of a handout do not establish mastery. Revise judgments as evidence changes while retaining original statements. Store a statement spanning multiple topics once.
- Revisit affected branches when adding, removing or changing knowledge. Choose a primary parent using widely accepted subject boundaries. For equally accurate classifications, prefer the broadest useful one that depends least on personal interpretation or the current application. Allow independent roots, skip unnecessary intermediate levels and avoid a catch-all root. Keep equally good existing placements stable. Use aliases and cross-links for other relationships. Expand upward, move, merge or split when useful, preserving surviving IDs, original statements and artifact links.
- Create nodes only for topics the learner actually studied. A passing mention or an agent-generated heading or exercise alone is insufficient.

## Delegate access to archived materials

The main agent can query learning records, maintain the tree, read permitted independent sources and inspect artifact metadata. **Delegate creating, checking, reading and revising archived study materials to a separate agent.** The main agent must not open, search or index their contents or receive summaries or conclusions from old materials. Never use earlier handouts as evidence for new teaching.

By default, archive lessons with lasting review value. A short follow-up can fit an existing handout. Respect requests for conversation only. If independent delegation is unavailable, teach fully in the conversation and offer fresh content the learner can save. Do not read old materials. After the materials agent verifies its work, register the artifact and links, then give the learner a usable file link. State any blocked writes, missing checks or unavailable delegation accurately. Keep the learning library focused on relationships and locations. Leave sites and document reorganization to separate tasks.
