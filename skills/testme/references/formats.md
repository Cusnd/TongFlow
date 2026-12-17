# Preparing a paper

Match the subject, learner and testing conditions. The files below are optional working examples. Replace the sample content, adapt the design or build something entirely different. Localize every user-facing element, including controls, errors and instructions. Use a fresh directory and stable exam and question IDs. Keep solutions, rubrics and grading notes out of the distributed paper and its assets. Never send work externally as part of submission.

## Print

Deliver editable LaTeX and a verified PDF, A4 unless the learner chooses another size. The [A4 example](../assets/paper.tex) uses XeLaTeX. Choose appropriate language and font support, for example ctexart with XeLaTeX for Chinese. Compile your own source in its output directory with `xelatex -no-shell-escape -halt-on-error -interaction=nonstopmode paper.tex`. Repeat as needed for references. Inspect the actual pages for missing glyphs, clipped formulas, numbering, page breaks and room to work. Avoid running untrusted TeX. If compilation is unavailable, deliver the source and explain the missing printable check. Do not send anything to a printer automatically.

## Interactive HTML

Deliver a working page with a reliable way to return independent answers. The [offline example](../assets/quiz.html) exports a local JSON draft or submission and can reload drafts without a server. Give each new exam version a fresh `data-exam` ID matching its archive ID. Named inputs support text, single or multiple choices. Adapt capture for richer tasks. Test input, save, reload and export with disposable answers. Check readability on a small screen and completeness of offline assets. Explain how to attach the exported submission to the conversation for grading. Never imply that downloading has transmitted answers or that a client-side answer key is private.

## Markdown or another format

Use stable question labels and allow room for the response, reasoning and any attachments. Check rendering, math and references in the intended reader. The learner can return an edited copy, a photo or text keyed to the questions. Preserve the original paper and distinguish drafts from submitted work.
