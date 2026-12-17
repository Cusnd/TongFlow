# Contributing

Edit the canonical folders in [skills](skills). Keep each skill self-contained so it works when installed alone. Preserve the independence of teaching records, assessments, review materials, collection records and user notes. The package test checks shared helpers and references across standalone copies. Trajectory reads and writes plain text directly. Keep the other four skills’ `notes.py` copies identical except for their skill ID. The archive reader is shared, study queries live in Eval, Testme and Organize, and only Eval and Testme ship the archive writer and schema.

Use English for bundled instructions, descriptions, examples and tool messages. Keep the English and Simplified Chinese READMEs in sync. Write prompts that follow the user's language and preserve original quotations, including when another language is requested for the deliverable.

## Verify distribution and installation

CI checks the release packages and installs all five skills with npx, Codex and Antigravity on Ubuntu. The checks verify the installed files and plugin registration.

Pushes to `dev`, `main` and `v*` tags queue by commit SHA. After one successful push check, later pushes of the same commit link to the earlier run and skip installation. A fast-forward preserves that result. A new merge commit, a missing result or a failed lookup triggers a fresh check. Pull requests, manual runs and explicit reruns always run the checks.

Run the packaging step with Python 3.10+ in a Git checkout after staging any new files you intend to ship.

```sh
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

For Trajectory, check [reading and retrieval behavior](tests/scenarios.md) with isolated synthetic sources.

## Optional local diagnostics

Run these only when investigating a specific issue. They are outside CI and the release process.

- `python tests/portable.py` exercises notes, library locations, references and upgrades with synthetic data.
- `python tests/assessments.py` exercises goals, coverage records, scoring and regrading in a temporary profile.

For the optional Organize PDF helper, run `python tests/scan_bookmarks.py` with PyMuPDF installed. The test creates an image-only book, checks navigation and compares rendered pixels without OCR.

For the optional Testme examples, run `python tests/papers.py` with Playwright, Chromium, XeLaTeX and PyMuPDF installed. Use `--chromium PATH` to select a local browser executable. The checks run offline with temporary files.

## Release

Update the version in `plugin.json` and the changelog together. Tag the stable commit as `vX.Y.Z`. After installation checks pass or are reused, the release job always checks the tag against the plugin version and builds the full plugin, individual skill archives and SHA-256 checksums from the tagged files. npm publishing and official store submissions are separate from this repository.
