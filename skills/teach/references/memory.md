# Local learning library

Use Python 3.10+ with the standard library. Keep demonstration data out of real learning records. Replace `ROOT` with the absolute directory containing the active `SKILL.md`. The launcher locates the interpreter. You can also pass the same arguments directly to `scripts/teach.py`. See [Runtime and notes](preferences.md).

```sh
# macOS and Linux
sh 'ROOT/scripts/run.sh' teach status
```

```powershell
$run = Join-Path 'ROOT' 'scripts/run.ps1'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
& $run teach status
```

Commands return UTF-8 JSON. For writes, pass a JSON **array** on standard input or use `--input FILE`. Use a JSON serializer to preserve quotes, backslashes, meaningful line breaks and text in any language without shell expansion. Each operation has an `op`. On failure, the command exits with a nonzero status and rolls back the database batch. Inspect the error before retrying.

Use `apply --key BATCH_ID` to retry the same array safely. A stable message ID combined with the purpose of the operation makes a useful key. A later question needs a new key even if its wording is identical.

## Choose a location and initialize

`status` is read-only. It returns `initialized`, `home` and `library`, plus recent topics and available resources for an initialized library. The default location is `~/Documents/Codex/Teach`. On first initialization, `init --location ABSOLUTE_PATH` records a custom location in `.teach/location.json` under the default directory.

`TEACH_HOME` overrides the saved location. Put `--home DIRECTORY` before the subcommand for a single invocation. It overrides the environment variable without changing the default. For tests or isolated libraries, include the same `--home` on **every call**. Verify the path before considering any new library.

Register a format only with a clear basis. This example assumes the learner approved flexible formatting and chose the reference folder under their Teach home.

```powershell
@'
[
  {"op":"format","name":"Flexible","basis":"approved","guidance":"Choose a suitable format for each topic. Make it usable without the chat."}
]
'@ | & $run teach init --reference default
```

- Identify a `format` by `name`. Set `basis` to `provided`, `approved` or `used`. Keep the learner's description in `guidance`. Use `used` only for verifiable prior use. An optional `template` points to an independent template file or directory by absolute path. Never use previous handouts as templates. Respect one-time restrictions.
- Register an approved primary source with a path or HTTP(S) link, for example `{"op":"source","name":"Textbook","ref":"~/Textbooks/book.pdf"}`. Store local sources and templates outside the artifact directory and check availability before use.
- Use `apply` with the same name for partial updates to either resource type. For example, `{"op":"format","name":"Flexible","enabled":false}` disables a format. A temporary choice does not establish a global preference.

## External references

Ask at initialization whether the materials agent should use an external reference collection by default. Show the actual Teach home in the local option. Pass the learner's choice to `init --reference` or use `teach reference` later. The same flags for selecting a Teach home apply.

| Learner's choice | During initialization | Change an existing library |
| --- | --- | --- |
| Under the selected Teach home | `init --reference default` | `teach reference default` |
| A folder they specify | `init --reference "ABSOLUTE_PATH"` | `teach reference "ABSOLUTE_PATH"` |
| No reference collection | `init --reference none` | `teach reference none` |

The helper creates a selected directory if missing or uses an existing one in place. Keep it separate from `.teach/`, `library/` and the installation. The choice lives in `.teach/reference.json` for this learning library. The default follows the Teach home. Custom paths are absolute. Switching or disabling leaves the originals intact.

`teach reference` without an argument, `status` and `context` expose only the folder's `mode`, `path` and `available` flag. Pass an available path to the materials agent without inspecting files yourself. `unset` covers older libraries and setup without a choice. Offer the three options when setting up materials for such a library. `none` records an explicit opt-out. Do not repeat the question after a decision. An invalid setting or unavailable folder grants no access. Report it when relevant without substituting another directory or recreating one on a read.

## Optional context queries

Use the following commands independently or together. Skip queries when existing context is sufficient. The outline helps locate related material without requiring a top-down search.

```powershell
& $run teach find 'PPO' --topics-only
& $run teach tree rl
& $run teach context ppo --limit 12
```

- The `outline` in `status` uses indentation for depth. Each row begins with an ID. Brackets give the count of records attached to that topic. Large outlines collapse deeper levels. `(+N)` indicates N direct children and `hidden_topics` counts all collapsed topics. Get a tree or subtree with `tree [ID]`. Use `find TERM --topics-only` for names, aliases and IDs. None of these commands returns question text.
- `context ID [ID ...]` returns direct learner records and artifact metadata for selected topics, along with topic paths, children, direct relations, applicable global, ancestor and topic goals, available formats and sources. `context ppo` skips the history questions in the example below. `context ppo ai-history` reads both. A statement linked to both topics appears once.
- `find TERM` also searches original wording, context, teaching details and artifact titles. Check `replaced_by` for corrections. Both `find` and `context` accept `--limit` per group. Search by term for important early questions.
- Use `export` only for requested exports. It produces portable JSON records and indexes. For backup or migration, also preserve `.teach/`, `library/`, the selected reference folder, external templates and original sources. Artifacts use paths relative to `library`. Independent resources may need absolute path updates.

## Teaching records

The agent records actual conversational teaching independently of learner `event` rows and saved handouts. Use the same `init` or `apply` batch mechanism. One possible entry for an existing broad topic follows.

```json
[
  {"op":"teaching","topics":["limits"],"subject":"Choosing N in the ε–N definition","depth":"Derived a bound for 1/n and checked the strict inequality at the boundary. Mentioned uniqueness without proving it."}
]
```

`subject` and `depth` are free text in the language of the lesson. Capture distinctions the subject warrants. No syllabus, level labels or prescribed split is required. Use `topics` for relevant existing IDs. Leave it empty or omit it when there is no suitable node. Optional `ref` can identify the source turn when known. Use `at` with a time zone for a verified earlier lesson. Never infer past teaching from a chapter name, a request or a saved file. Never put an agent explanation in the learner's `text` or `context`.

Use a stable batch key when retrying. An actual later lesson gets its own record. For a correction, supply the corrected subject and depth and set `supersedes` to the previous **teaching** ID. It keeps the original lesson time, reference and topic links unless replaced. Learner and teaching IDs are independent.

`context` shows current `teaching` separately from `direct` and `find` can locate older versions. `status` lists recent teaching subjects separately. Outline counts still refer only to learner records. `export` includes `teachings` and `teaching_topics` when present.

Existing v1 libraries support this optional addition. The first teaching write creates the tables in the same transaction. Reads leave old libraries unchanged. No history is backfilled automatically.

## Learner statements and topic structure

These examples represent separate conversations. Write only statements the learner actually made. Give each new topic a unique, stable string ID independent of its path. Reuse IDs for existing topics.

```powershell
@'
[
  {"op":"topic","id":"rl","name":"Reinforcement learning","aliases":["RL"]},
  {"op":"topic","id":"ppo","name":"Proximal policy optimization","aliases":["PPO"],"parent":"rl"},
  {"op":"event","kind":"question","text":"Can you explain RL and PPO?","topics":["rl","ppo"]}
]
'@ | & $run teach apply --key demo-first

@'
[
  {"op":"topic","id":"ai","name":"Artificial intelligence","aliases":["AI"]},
  {"op":"edit","id":"rl","parent":"ai"},
  {"op":"topic","id":"ai-history","name":"History of AI","parent":"ai"},
  {"op":"event","kind":"question","text":"How did artificial intelligence develop?","topics":["ai-history"]}
]
'@ | & $run teach apply --key demo-second
```

Choose the `kind` of an `event` from `question`, `reasoning`, `answer`, `feedback`, `correction`, `self_report` or `goal`. An `answer` is the learner's own response. Timestamps default to current UTC. When entering historical evidence, supply `at` with a time zone.

Preserve exact wording and original language in `text`. Use `context` only to clarify references. Select complete relevant passages and avoid copying large excerpts of old handouts quoted by the learner. For new events, leave `topics` empty only for explicit global goals. If a statement genuinely replaces another, set `supersedes` to the older event's integer ID. The old record remains searchable. Keep ordinary follow-ups separate.

```json
[
  {"op":"event","kind":"feedback","text":"I still don't understand this step.","context":"PPO clipping direction for negative advantage","topics":["ppo"]},
  {"op":"event","kind":"reasoning","text":"Is it because the old policy generated this batch?","topics":["rl"]}
]
```

Review the affected branches when changing topic relationships.

| Operation | Fields and behavior |
| --- | --- |
| `edit` | Include `id` and changes to `name`, `parent` or `aliases`. A `null` parent makes a root. A rename normally preserves the old name as an alias. An explicit alias array replaces all aliases. |
| `link` / `unlink` | Supply `src`, `kind` and `dst`. With `prerequisite`, src requires dst. With `applied_in`, src applies to dst. Use `related` for a general connection. |
| `merge` | Move `id` into `into`. Retain the target ID and transfer children, aliases, statements, teaching links, artifact links and relationships. Resolve ambiguous names first. |
| `retag` | Pass `entity` as `event`, `teaching` or `artifact`, the corresponding `id` and a full replacement set of `topics`. For a split, create new topics first and reassign the records individually. |
| `remove` | Remove a redundant category by `id`. Its children move up. The command refuses to remove nodes referenced by statements, teaching, artifacts or relations. It never deletes files. |

## Register study materials

`apply` returns actual IDs in input order in `changes`. Once the materials agent finishes verification, register the real record IDs and file path. The entry file must already exist and the format must be enabled.

```json
[
  {"op":"artifact","id":"lesson-01","title":"Understanding PPO policy updates","format":"Flexible","path":"2026/lesson-01/index.html","topics":["ppo","rl"],"events":[1]}
]
```

For `revise`, pass the existing artifact `id` and the fields to change. New `events` append links. Supplying `topics` replaces the whole topic set. Create another `artifact` if both versions need to be searchable. Record only metadata and locations. Keep contents, summaries and subject conclusions out of the database.

## Upgrades and historical preferences

Keep the original default data path, `TEACH_HOME`, `--home`, saved custom locations and SQLite version 1. `TONGFLOW_NOTES_DIR` and `MY_SKILLS_HOME` affect only personal notes. Keep libraries in a private location outside the installation. If a library is missing, check the account, environment and path. Never silently create a replacement or reset an unknown database version.

`status` reports available historical preferences in `legacy_preference_count`. By default, `context` returns `goals` and excludes old preferences. Read `legacy-preferences` only when the user wants to inspect or migrate them. For historical compatibility, `context ID --legacy-preferences` exposes the old `goals_and_preferences` field. Original wording remains in `find` and `export`.

Never import old preferences automatically, overwrite a current note or refill an empty note. For an explicit migration, merge only selected entries, deduplicate them, preserve their topic scope and verify the result. A preference edit alone does not warrant a learning event.
