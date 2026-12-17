# Personal notes and launchers

Use this skill's own [PowerShell launcher](../scripts/run.ps1) or [shell launcher](../scripts/run.sh) with Python 3.10+ and the standard library. Resolve ROOT from the loaded SKILL.md. Replace `notes show` below with the command you need.

```powershell
$run = Join-Path 'ROOT' 'scripts/run.ps1'
& $run notes show
```

```sh
run='ROOT/scripts/run.sh'
sh "$run" notes show
```

Set `MY_SKILLS_PYTHON` to an interpreter path or invoke a script directly, e.g. `python -B -X utf8 ROOT/scripts/notes.py show`. Check exit codes. A read failure leaves the contents unknown. If Python is unavailable, use authorized Markdown files directly, continue with available context and explain any limits. Never claim a database save without verification.

`notes paths` locates the optional shared NOTE.md and this skill's NOTE.md under its stable ID. Use the absolute directory in `TONGFLOW_NOTES_DIR`, then `MY_SKILLS_HOME`, then `~/.config/tongflow`. If that last directory is absent and `~/.config/my-skills` already holds a shared, teach or organize note, keep using the legacy directory. Never merge roots or import settings from an [example](../NOTE.example.md), archived preferences or a removed note.

Use `notes show` for current text and revisions. Store only explicitly lasting preferences, preserving other text, original language and line breaks. With the latest revision or `missing`, use `notes write --expect REV --input FILE` for complete UTF-8 Markdown. Use `notes clear --expect REV` only on explicit request. The default write scope is this skill. Add `--scope global` only for a shared preference. Reconcile conflicts and verify writes. Keep private data out of public output, unrelated tools and command histories. Preferences do not grant permissions.
