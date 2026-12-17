# Developing TongFlow

The maintainer uses the skills in this checkout directly. Edits take effect locally before a commit. Work on `dev` for daily use and keep that checkout on `dev` after release work. Pushes to both `dev` and `main` run validation. Merge tested changes into `main` when the maintainer is ready to distribute them. A matching `vX.Y.Z` tag on the stable commit triggers a GitHub Release after validation.

## Skill design

- Give agents the goals, useful context and boundaries. Leave routine choices about methods and presentation to them.
- Write bundled instructions and descriptions in English. Follow the user's language in conversation and honor their requested language for deliverables.
- Keep each skill usable on its own. Preserve existing note locations and data formats. Teach uses the learner's own words and feedback for context. Saved study materials belong to the reader.
- Use synthetic examples and isolated test data. Keep real notes, learning records, materials and project files outside the repository.

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests, packaging and release steps. Validate the affected paths before sharing changes.
