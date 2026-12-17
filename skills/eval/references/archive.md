# Private Test library

Use [archive.py](../scripts/archive.py) via the [launcher](preferences.md). The examples below are independent illustrations of storage, not assessment templates. Use fresh IDs and real verified paths. Commands emit UTF-8 JSON. Check the exit status, re-read saved data and verify links before reporting success. Store private inputs outside the installation. Use `--input FILE` or `--input -` for standard input, with a serializer for JSON.

## Location and goals

`archive status` is read-only. Check the returned home and any prior setup before creating a library. On first use let the learner choose the default `~/Documents/Codex/Test` or their own private folder unless already specified. Coordinate one decision when both skills run. Keep it separate from Teach and source collections. No retention means no initialization or writes for that task.

- `archive init` initializes the chosen home. `archive init --location ABSOLUTE_PATH` selects or creates a library and remembers the path under the default home. Use `--location default` to switch back. These commands leave the previous library in place. Do not silently substitute an empty archive for a missing one.
- `TONGFLOW_TEST_HOME` overrides the saved location. Put `--home ABSOLUTE_PATH` before the command for a one-off override. Pin the same home for related calls, particularly parallel work. Neither override changes the pointer.
- See [reading evidence](evidence.md) for `history`, `show` and `goal`. `archive goal ID --history` lists saved versions. The live Markdown is read directly. A revision covers the text and state. Edits are captured when referenced by a new snapshot or changed through Eval. External edits between reads are not tracked.
- On explicit export, `archive export` emits private JSON including historical goals and record bodies. Back up the entire Test home for the files as well. Keep exports private.

## Save independent snapshots

Create reader-facing files in a fresh directory under `evaluations/` or `examinations/` in the chosen home. Keep the answer key and grading guidance separate from the paper. An inline `text` is enough for a short record. Honor a user's choice of output. Use `archive save --input FILE` for one JSON object. Eval writes `eval` records. Testme writes `exam`, `attempt` and `grade` records.

Every record has a unique `id`, `kind`, `title` and either `text` or `files` mapping descriptive roles to existing relative file paths. Optional `at` is an ISO timestamp with a time zone. Omit it for now. Map optional `goals` to revisions from status and `topics` to names using stable IDs. Additional JSON fields can carry subject-specific information, coverage evidence, references, conditions or explanations. Keep only what helps interpret this record. Preserve learner wording separately from generated judgments.

```json
{"kind":"eval","id":"review-a","title":"Limits in the course outline","topics":{"limits":"Limits"},"files":{"report":"evaluations/review-a/review.md"},"coverage":[{"topic":"limits","evidence":"Lesson 3 and event 18","gap":"One-sided limits in section 4"}]}
```

Use a stable ID to retry identical input. A changed record needs a new ID. Never reuse a path to replace past work. Save a separate original of each response before annotating it. The index stores relative paths and file fingerprints. It does not duplicate attached files. Conflicts or changed goals require a re-read and reconciliation. If a write fails, preserve finished files and explain what remains unregistered.

## Attempts and marks

```json
{"kind":"exam","id":"quiz-a","title":"Limits","points":{"a":3,"b":2},"files":{"paper":"examinations/quiz-a/paper.md","key":"examinations/quiz-a/solutions.md"}}
```

```json
{"kind":"attempt","id":"try-a","parent":"quiz-a","title":"First sitting","text":"a) The limit is 0.","conditions":"Independent, still working on b"}
```

```json
{"kind":"grade","id":"check-a","parent":"try-a","title":"Partial feedback","scores":{"a":2.5,"b":null},"text":"The limit is correct. Justify the bound in the last step."}
```

Attach each attempt to its actual exam by `parent`. Omit the parent for outside work and preserve the prompt or its locator. Every grade refers to an attempt. Regrading uses a fresh grade ID on the same attempt, with reasons and any link to the previous grade. A retake uses a fresh attempt. Children inherit the original goals, topics and mark scale even after a goal is retired.

Use `points` only where an additive scale applies. Give each item a nonnegative maximum. Match all keys in a grade's `scores`. Use zero for a scored zero, null for an unassessed item. The helper calculates earned, assessed and available totals separately. To correct the original scale on a grade include revised `points` and a `reason`. Omit both maps for other assessment methods. Save meaningful feedback in the report or record whichever method you use.
