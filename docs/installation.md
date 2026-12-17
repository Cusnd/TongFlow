# Installation and updates · 安装与更新

[English overview](../README.md) · [中文首页](../README.zh-CN.md)

Pick one channel per environment. Keep directory names intact when copying skills. Use Python 3.10+ for notes and persistent storage. The Python helpers have no third-party runtime dependencies.

## npx

Use [skills](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) to inspect the repository, select skills or install them directly. Each line below is a separate example.

```sh
npx skills add Cusnd/TongFlow --list
npx skills add Cusnd/TongFlow --skill teach -a codex -g
npx skills add Cusnd/TongFlow --skill organize -a antigravity-cli -g
npx skills add Cusnd/TongFlow --skill teach organize -a codex -a antigravity-cli
```

The last line installs into the current project. Add `-g` to install across projects. Codex and Antigravity CLI can share the same skills directory. For a specific published Git tag, append `@vX.Y.Z` to the repository name.

Check `npx skills list` or `npx skills list -g`. Update the selected skills with `npx skills update teach organize`, omitting any you do not use. If another project provides a skill with the same name, check its source before replacing it. Use `npx skills remove` to select what to uninstall.

## Codex

The [marketplace catalog](../.agents/plugins/marketplace.json) points at the root [plugin manifest](../plugin.json). Install the two together.

```sh
codex plugin marketplace add Cusnd/TongFlow
codex plugin add tongflow@tong-plugins
codex plugin list --marketplace tong-plugins --json
```

Check that `tongflow@tong-plugins` is installed and enabled. Open a fresh thread or restart the desktop app if the picker is stale. Run `codex plugin marketplace upgrade tong-plugins` to refresh the Git marketplace, then check the installed version again. For an offline checkout, register the local repository path instead of `Cusnd/TongFlow`.

To uninstall, remove the plugin first. The second line removes this catalog from your configured sources.

```sh
codex plugin remove tongflow@tong-plugins
codex plugin marketplace remove tong-plugins
```

See [Codex plugin packaging and marketplaces](https://developers.openai.com/plugins/build/plugins).

## Antigravity CLI

Use the [GitHub installation route](https://antigravity.google/docs/plugins/) with a current version of `agy`.

```sh
agy plugin install https://github.com/Cusnd/TongFlow
agy plugin list --json
```

For a local checkout, run `agy plugin validate --strict .` and `agy plugin install .` from its root. To change versions, back up any local edits to the installed scripts, uninstall with `agy plugin uninstall tongflow`, then install the desired checkout. Check the reported version and the names of both skills.

## Troubleshooting · 常见问题

- **Duplicate names / 重复出现** — Keep either the plugin or the direct installation. 同时出现 `teach` 和 `tongflow:teach` 时，先核对来源，再移除不需要的安装。其他插件也可能提供同名功能。
- **Python** — Set `MY_SKILLS_PYTHON` to an absolute interpreter path if automatic discovery fails. PowerShell 无法运行启动脚本时，可直接使用 `python -B -X utf8 skills/teach/scripts/notes.py paths`。请从源码根目录运行，或换成实际安装路径。
- **Missing data / 找不到数据** — Confirm the account, environment and [personal paths](preferences.md) before initializing another library. 切换宿主时先看它能访问哪些目录，不要重建或覆盖旧库。
- **No marketplace command / 没有市场命令** — Check `codex plugin --help` or `agy plugin --help`. If your host lacks plugin support, install the individual skills using npx.
