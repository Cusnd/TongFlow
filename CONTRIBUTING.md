# Contributing

Edit the canonical folders in [skills](skills). Keep each skill self-contained so it works when installed alone. Preserve the independence of teaching records, review materials, collection records and user notes. A change to a shared note convention should work identically in both copies of `scripts/notes.py`.

Use English for bundled instructions, descriptions, examples and tool messages. Keep the English and Simplified Chinese READMEs in sync. Write prompts that follow the user's language and preserve original quotations, including when another language is requested for the deliverable.

## Verify a change

Use Python 3.10+ for the runtime tests. The distribution check additionally uses PyYAML. Run it from a Git checkout after staging any new files you intend to ship.

```sh
python tests/portable.py
python -m pip install PyYAML
python tests/package.py
```

Each installer test creates a temporary home and project. Run with the matching CLI available. npx fetches a pinned version of the skills installer. To verify an already published default branch, append `--github` from a matching checkout.

```sh
python tests/install.py npx
python tests/install.py codex
python tests/install.py agy
```

Keep personal Notes, real learning databases, credentials and collection records out of commits and examples. Use only synthetic inputs in tests. Check that changed links work in both README files.

## Release

Update the version in `plugin.json` and the changelog together. Run the tests before tagging. A matching `vX.Y.Z` tag triggers the release workflow after validation. It builds the full plugin, individual skill archives and SHA-256 checksums from tracked files. npm publishing and official store submissions are separate from this repository.
