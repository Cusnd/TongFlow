# Personal notes and data

You can edit any note as UTF-8 Markdown or ask the agent to update it. Notes are optional. Only explicit, ongoing preferences should be saved. “For this answer only” stays in the current conversation.

| Relative to the notes directory | Applies to |
| --- | --- |
| `NOTE.md` | Both skills |
| `teach/NOTE.md` | [Teach example](../skills/teach/NOTE.example.md) |
| `organize/NOTE.md` | [Organize example](../skills/organize/NOTE.example.md) |

## Finding the active directory

The first applicable location wins for both skills.

1. `TONGFLOW_NOTES_DIR`, an absolute path.
2. `MY_SKILLS_HOME`, the previous environment variable.
3. `~/.config/tongflow` if it already exists.
4. `~/.config/my-skills` if it contains a shared, teach or organize `NOTE.md`.
5. `~/.config/tongflow` for a new setup.

Only one root is active at a time. This prevents the other directory from silently restoring cleared preferences. If both exist, you can point `TONGFLOW_NOTES_DIR` at the one you want. No notes are moved or merged automatically.

Run the commands below from the repository root. `paths` reports locations without printing content, `init` creates only missing files and `show` reveals private text. Replace `teach` with `organize` in the launcher path to manage the other skill's note.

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

## Learning and project data

- **Teach** keeps a local SQLite database and study materials under `~/Documents/Codex/Teach` unless you selected a different location. `TEACH_HOME` overrides the saved location, and an explicit `--home` wins for one command. Keep old data in place when upgrading. See [learning library operations](../skills/teach/references/memory.md).
- **Organize** can keep a private `*.organize.json` next to your own project records. See [collection format](../skills/organize/references/collection.md).
- You can direct both launchers to a Python 3.10+ executable with `MY_SKILLS_PYTHON`.

Updates replace program files only. Store notes, databases, templates, finished materials and collection records outside the plugin, its cache and public repositories. Before switching machines, back up the entire library, private configuration, collection records and original sources. Check absolute paths again. Hosts with access to the same files can share learning history. Cloud environments and other devices do not sync those files automatically.
