# Personal notes and data · 偏好与数据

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

从仓库根目录运行下面的命令即可查看位置。`paths` 不显示正文，`init` 只补齐缺失的空文件，`show` 会显示私人内容。用 `organize` 替换示例路径中的 `teach` 就能管理另一份偏好。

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

脚本写入时核对上一版内容的指纹，避免覆盖刚刚手动编辑的内容。没有内置的偏好版本历史。需要历史记录时，把偏好放到自己控制的私有备份中。详见 [Note 编辑命令](../skills/teach/references/preferences.md)。

## Learning and project data

- **Teach** keeps a local SQLite database and study materials under `~/Documents/Codex/Teach` unless you selected a different location. `TEACH_HOME` overrides the saved location, and an explicit `--home` wins for one command. Keep old data in place when upgrading. See [learning library operations](../skills/teach/references/memory.md).
- **Organize** can keep a private `*.organize.json` next to your own project records. See [collection format](../skills/organize/references/collection.md).
- You can direct both launchers to a Python 3.10+ executable with `MY_SKILLS_PYTHON`.

更新只应替换程序文件。请将笔记、数据库、模板、成品和整理记录放在插件目录、缓存和公开仓库之外。换电脑时备份完整学习库、私人配置、整理记录及原件，重新核对绝对路径。访问同一组本地文件的宿主可以延续学习记录，云端或另一台设备不会自动同步这些文件。
