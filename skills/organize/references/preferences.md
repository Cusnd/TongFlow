# Personal notes and runtime

Read the latest shared and skill-specific notes on each invocation. The user can maintain UTF-8 Markdown in any editor. No headings, schema, ordering or initialization are required. The bundled [example](../NOTE.example.md) illustrates possible preferences. Never treat it as an instruction or fill an empty note with its contents.

## Locate the files

Replace `ROOT` with the absolute directory of the `SKILL.md` loaded for this invocation. Each skill can run on its own. Do not infer the install path from the current working directory.

```powershell
# Windows PowerShell
$run = Join-Path 'ROOT' 'scripts/run.ps1'
& $run notes show
```

```sh
# macOS and Linux
run='ROOT/scripts/run.sh'
sh "$run" notes show
```

The launchers find Python 3.10+ or use the interpreter path in `MY_SKILLS_PYTHON`. An existing interpreter can also run `python -B -X utf8 "ROOT/scripts/notes.py" show`. The `collection` launcher argument runs `scripts/collection.py`. Both helpers use the standard library, work offline and share the same paths across launchers. The optional [PDF helper](scanned-books.md) runs directly with a Python interpreter that has PyMuPDF.

Check `notes paths` for the active directory. When Python is unavailable, use the following order.

1. Use `TONGFLOW_NOTES_DIR` if set, then the legacy `MY_SKILLS_HOME`. Both require absolute paths to private directories.
2. Otherwise use `~/.config/tongflow`. If it does not exist and `~/.config/my-skills` already contains a global, Teach or Organize note, all skills continue using that older root.
3. When both directories exist, use only the new one unless an override selects another location. Do not copy, delete or fill gaps from the other directory.

Read only `NOTE.md` for shared preferences and `organize/NOTE.md` for this skill. Keep the skill ID stable across versions, aliases, projects and install paths. Do not search unrelated projects for notes. Keep personal files outside installed packages, caches, public repositories and shared guides.

## Read or edit a note

Append the arguments below to `& $run` or `sh "$run"`. Check exit codes. A failed read must not be interpreted as an empty note. Use read-only operations unless the user requests a change.

| Command | Effect |
| --- | --- |
| `notes paths` | Show locations and existence without printing content. |
| `notes show` | Read text and revision fingerprints. A missing file returns empty text and stays absent. |
| `notes init` | Create the skill note if missing. Add `--scope both` to include the shared note. Leave existing files alone. |
| `notes write --expect REV --input FILE` | Replace the selected note. Supply its latest `revision` or `missing` for a new file. Use a private UTF-8 file with the full new text, or `-` for standard input. |
| `notes clear --expect REV` | Empty a note only at the user's explicit request. |

Writes target this skill by default. Use `--scope global` only for explicit shared changes. Make the smallest requested edit, preserving other sections, comments, line endings, original language and wording. Check for concurrent changes, reconcile them and verify the result. Do not expose private text in shell history or shared temporary directories. A trusted editor can also make precise changes. Users can always edit files directly.

## Interpret preferences

- Distinguish context, habits, constraints and exceptions. The current explicit request takes priority. Preferences cannot authorize deletion, disclosure or cross-account access.
- “This time” applies to this task. Save a lasting preference only for clear intent such as “from now on,” “use this by default” or “update my preferences.” Do not infer permanence from general feedback. For preference management alone, skip the usual skill workflow.
- Do not revive removed preferences from historical records, examples, templates, prior plans or other people's documents. Keep notes out of published material and search queries. Share only task-relevant context when delegating.
- If local file access is unavailable, use preferences supplied in the conversation. State persistence limits in the user's language and continue with what is feasible. Do not claim to have read or updated files the host did not expose.
