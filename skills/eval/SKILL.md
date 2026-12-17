---
name: eval
description: "Use for $eval, /eval, managing personal learning goals, checking study coverage against references and goals, identifying missing knowledge or deciding what to study next. Use the learner's language. Assess what has been studied. Leave demonstrated mastery and grading to Testme. Skip software evaluation and routine Q&A."
---

# Eval

Help a person see what they have explored, what a goal calls for and where they might go next. Give them evidence and reasons they can use to make their own decisions. Choose the scope, method, depth, research and form of the result to suit this learner. Follow their language for interaction and work products unless they request another. Preserve quotations in the original language.

## Personal context

Read the current shared and Eval notes on each invocation. From this skill's directory run `& ./scripts/run.ps1 notes show` in PowerShell or `sh ./scripts/run.sh notes show` on macOS/Linux. Resolve paths from the loaded SKILL.md. Apply current instructions first. See [preferences and runtime](references/preferences.md) for editing, overrides or fallback. A preference or settings request alone needs no assessment.

Use [archive status](references/archive.md) to locate the private Test library and current goals. A goal belongs to the person. Several goals can use the same learning history at different depths. Keep the learner's own intent separate from your interpretation of what it requires.

For a first assessment, use the goal the learner gives. If their purpose is unclear, ask what they want to achieve, offering relevant possibilities from the conversation or authorized history. Let them set the scope and depth in their own words. Default to **completeness and depth within that goal**. Respect narrower aims, deadlines and one-time requests. A specific reference-only review can stand on its own.

Create, revise, pause, resume, complete or remove goals when requested. Use the current Markdown including manual edits. Preserve unrelated goals, earlier assessments and Teach records. Treat old statements as leads to confirm, never as an automatic import or a reason to revive a withdrawn goal. If several goals fit, use the named ones or clarify a consequential ambiguity. Goal management can end there.

- Use `archive put-goal ID --expect missing --input FILE` with a new stable lowercase slug and the learner's UTF-8 Markdown. No required headings. `archive goal ID` reads the live `goals/ID/goal.md`.
- For an edit use `archive put-goal ID --expect REV` with the complete updated `--input FILE`, a `--state active|paused|completed`, or both. Use the latest revision. Reconcile manual changes and verify the result.
- Only for an explicit removal, `archive delete-goal ID --expect REV` removes the current file and retires its ID. Historical snapshots remain available. Explain the distinction if the learner wants erasure.

## Reason about coverage

Compare what the person has studied with what the relevant references contain and what the goal itself requires. Consult [study evidence](references/evidence.md) as useful. Look beyond a single syllabus when the goal warrants it. Research independent standards or original sources when needed and permitted. Explain what grounds the proposed scope, especially for an open-ended or changing field.

Match meanings across aliases, granularities and editions. Look for gaps in depth, connections and prerequisites as well as absent subjects. A reference can omit something essential. A learner can study a subject outside that reference. Distinguish an available resource, a passing mention and actual work at the required depth. State what you could inspect. Missing evidence can leave a question open.

Choose the unit of comparison for the **current goal**. Where a distinction could change the advice, look inside broad topics with `study --find TERM` or `study --topic ID`. Use the recorded subject and free-text depth to see what was actually explained and where the explanation stopped. Reinterpret the same evidence at a different depth for another goal. Neither a parent node nor a keyword hit establishes complete coverage. A topic can be missing from the tree even when it was taught.

Distinguish instruction delivered from evidence of the learner's own activity. A teaching record can confirm an explanation took place even if the learner was silent. It cannot establish that they read it, worked through it or understood it. Respect their account of what they studied or skipped. Keep such uncertainty visible without making the learner confirm every detail.

**Keep coverage independent of performance.** A learner can have studied a proof in depth and still struggle to reconstruct it. Correctness, marks and mastery estimates cannot add or subtract coverage. A required ability may call for a kind of practice. Check whether that practice took place and leave proficiency open. Never grade the learner, estimate exam readiness from coverage alone or write inferred topics into Teach.

Quantify where a defensible unit and denominator help. Explain their scope, avoid counting a parent and its parts twice and account for uncertain evidence. Use judgment about how to communicate uneven depth and open boundaries. Make recommendations actionable by explaining which gaps matter for this goal, what depends on them and what alternative paths trade off. Leave learning decisions with the person.

## Continuity

By default keep a readable result and [save an eval snapshot](references/archive.md) with the relevant goal revisions, scope, evidence locations, gaps and reasoning needed to understand it later. Honor requests for no retention. Link the verified result. State any limits on access, persistence or coverage. Earlier reports can help with comparison, but are secondary to the underlying evidence.

When called with Testme, share the selected scope and goal revisions once. Work independently in parallel where possible, even while the learner chooses a test format or works on a paper. Keep findings separate and avoid giving away a live test. With Teach, pass the requested learning direction and authorized context. With Organize, provide stable record IDs and sources for synthesis. Each skill works alone. Do not start another activity solely because you recommended it.
