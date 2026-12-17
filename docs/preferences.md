# Personal notes and data

You can edit any note as UTF-8 Markdown or ask the agent to update it. Notes are optional. Only explicit, ongoing preferences should be saved. “For this answer only” stays in the current conversation.

| Relative to the notes directory | Applies to |
| --- | --- |
| `NOTE.md` | All skills |
| `trajectory/NOTE.md` | [Reading note preferences](../skills/trajectory/NOTE.example.md) |
| `teach/NOTE.md` | [Teach example](../skills/teach/NOTE.example.md) |
| `eval/NOTE.md` | [Eval example](../skills/eval/NOTE.example.md) |
| `testme/NOTE.md` | [Testme example](../skills/testme/NOTE.example.md) |
| `organize/NOTE.md` | [Organize example](../skills/organize/NOTE.example.md) |

## Finding the active directory

The first applicable location wins for all skills.

1. `TONGFLOW_NOTES_DIR`, an absolute path.
2. `MY_SKILLS_HOME`, the previous environment variable.
3. `~/.config/tongflow` if it already exists.
4. `~/.config/my-skills` if it contains a shared, teach or organize `NOTE.md`.
5. `~/.config/tongflow` for a new setup.

Only one root is active at a time. This prevents the other directory from silently restoring cleared preferences. If both exist, you can point `TONGFLOW_NOTES_DIR` at the one you want. No notes are moved or merged automatically.

Run the commands below from the repository root. `paths` reports locations without printing content, `init` creates only missing files and `show` reveals private text. The launchers are available in Teach, Eval, Testme and Organize. Trajectory reads both notes directly.

```powershell
& ./skills/teach/scripts/run.ps1 notes paths
& ./skills/teach/scripts/run.ps1 notes init --scope both
& ./skills/teach/scripts/run.ps1 teach status
```

```sh
sh ./skills/teach/scripts/run.sh notes paths
sh ./skills/teach/scripts/run.sh notes init --scope both
sh ./skills/teach/scripts/run.sh teach status
```

The helper checks the previous content fingerprint to avoid overwriting recent manual edits. It does not retain revision history. Keep private backups if you need earlier versions. See [Note editing commands](../skills/teach/references/preferences.md).

## Reading notes

Trajectory stores notes under `Trajectory/` in your chosen workspace or in a separate location you select. You can also request no retention. Original files stay in place. See [storage choices](../skills/trajectory/references/preferences.md).

Trajectory reads the works or sections you select. It preserves source order, key ideas, methods, easily missed conditions and precise locations. A short note can cover several similar cases. Ask for a narrower scope or finer detail if useful. For substantial work, independent agents normally check scope and acceptance criteria before reading and try the result as new readers after writing. If delegation is unavailable or declined, the lead does both checks.

[Reading notes](../skills/trajectory/references/analysis.md) can double as a searchable index. Try `rg -n -C 2 'reflection|pairing'` in the selected work’s directory, then follow the location back to the original. Check coverage and reported gaps before drawing conclusions about the whole work. Independent solutions and other new research require an explicit request and stay separate.

## Learning and project data

- **Teach** keeps a local SQLite database and study materials under `~/Documents/Codex/Teach` unless you selected a different location. `TEACH_HOME` overrides the saved location, and an explicit `--home` wins for one command. The agent's [teaching records](../skills/teach/references/memory.md#teaching-records) describe the scope and depth of actual explanations separately from your own statements. You can ask to skip recording. Existing libraries gain this capability on the first teaching write, without reconstructing earlier lessons.
- **Organize** can keep a private `*.organize.json` next to your own project records. See [collection format](../skills/organize/references/collection.md).
- You can direct any launcher to a Python 3.10+ executable with `MY_SKILLS_PYTHON`.

Updates replace program files only. Store notes, databases, templates, finished materials and collection records outside the plugin, its cache and public repositories. Before switching machines, back up the entire library, private configuration, collection records and original sources. Check absolute paths again. Hosts with access to the same files can share learning history. Cloud environments and other devices do not sync those files automatically.

## Test library

Eval and Testme share a private archive, separate from Teach. You can use either without installing the other. Pick the default `~/Documents/Codex/Test` or a private directory. Ask either skill to change the location later. Switching leaves existing archives in place. Prefer the same path for all skills on a machine.

| In the Test home | What it holds |
| --- | --- |
| `goals/ID/goal.md` | Your own editable goal. Ask Eval to add, pause, revise, resume, complete or delete one. |
| `evaluations/` | Coverage reports and evidence. |
| `examinations/` | Papers, keys, original responses, grades and supporting files. |
| `reports/` | Optional syntheses you ask Organize to maintain. |
| `.test/index.sqlite3` | The private index, goal snapshots, relationships, marks and any inline records. |

`archive status` reports the selected location and current goals without initializing anything. A one-command `archive --home DIRECTORY` overrides `TONGFLOW_TEST_HOME`, which takes precedence over the saved selection in `~/Documents/Codex/Test/.test/location.json`. Keep this setting separate from `TEACH_HOME` and note overrides. See the [archive commands](../skills/eval/references/archive.md) and [read-only evidence queries](../skills/organize/references/evidence.md).

The current goal file reflects manual edits. Archiving a result captures its attached goal revisions. Deleting a goal retires the ID and removes its live file. Past snapshots still include the original wording. Back up the whole directory for a portable copy, including the hidden index and your files. Ask for a one-off assessment without retention to skip archive writes.

## External references

Teach can use a folder of your own textbooks, papers, slides, images or other original files. During setup, choose `reference/` in your Teach home, specify a different folder or decline. You can change your choice later by asking Teach. For example, “Use my course folder for future handouts” or “Disable the reference folder.” Switching or disabling keeps all files in place.

When enabled, the materials agent looks for relevant sources there by default. You can ask it to skip the folder for one lesson. To have the main agent use a source in chat, ask explicitly, for example, “Explain this using chapter 3 of the textbook in my reference folder.” These are agent instructions. Both agents may have the same operating system permissions.

The setting lives in `.teach/reference.json` in the selected Teach home. Saved handouts remain in `library/`. Back up custom folders separately. The [reference commands](../skills/teach/references/memory.md#external-references) work with existing learning libraries.
