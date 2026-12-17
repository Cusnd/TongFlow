# Installation and updates

[English overview](../README.md) · [Simplified Chinese overview](../README.zh-CN.md)

Pick one channel per environment. Keep directory names intact when copying skills. Trajectory uses ordinary text files for reading notes. The other four skills use Python 3.10+ with the standard library for settings and persistent storage.

For [scanned book bookmarks](../skills/organize/references/scanned-books.md), use a host that can visually inspect rendered pages. Only the optional PDF helper needs PyMuPDF. Use an existing environment with `pymupdf` or run `python -m pip install PyMuPDF` in your chosen environment. Run the helper with that same interpreter. No OCR service or separate model API key is required.

For printable exams, use a LaTeX installation with the fonts and packages for your chosen language. The example uses XeLaTeX. The HTML example runs offline in a browser. See [test formats](../skills/testme/references/formats.md) and [private storage](preferences.md#test-library).

## npx

Use [skills](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) to inspect the repository, select skills or install them directly. Each line below is a separate example.

```sh
npx skills add Cusnd/TongFlow --list
npx skills add Cusnd/TongFlow --skill trajectory -a codex -g
npx skills add Cusnd/TongFlow --skill teach -a codex -g
npx skills add Cusnd/TongFlow --skill organize -a antigravity-cli -g
npx skills add Cusnd/TongFlow --skill eval testme -a codex -g
npx skills add Cusnd/TongFlow --skill trajectory teach organize eval testme -a codex -a antigravity-cli
```

The last line installs into the current project. Add `-g` to install across projects. Codex and Antigravity CLI can share the same skills directory. For a specific published Git tag, append `@vX.Y.Z` to the repository name.

Check `npx skills list` or `npx skills list -g`. Update the selected skills with `npx skills update trajectory teach organize eval testme`, omitting any you do not use. If another project provides a skill with the same name, check its source before replacing it. Use `npx skills remove` to select what to uninstall.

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

For a local checkout, run `agy plugin validate --strict .` and `agy plugin install .` from its root. To change versions, back up any local edits to the installed scripts, uninstall with `agy plugin uninstall tongflow`, then install the desired checkout. Check the reported version and all five skill names.

## Troubleshooting

- **Duplicate names.** Keep either the plugin or the direct installation. If you see both `teach` and `tongflow:teach`, check their sources before removing anything. Other plugins can also provide a skill with the same name.
- **Python.** Set `MY_SKILLS_PYTHON` to an absolute interpreter path if automatic discovery fails. If PowerShell cannot run the launcher, run `python -B -X utf8 skills/teach/scripts/notes.py paths` from the repository root or adjust the path for your installation.
- **Missing data.** Confirm the account, environment and [personal paths](preferences.md) before initializing another library. When you change hosts, first check which directories the new host can access. Keep the old library intact.
- **No marketplace command.** Check `codex plugin --help` or `agy plugin --help`. If your host lacks plugin support, install the individual skills using npx.
