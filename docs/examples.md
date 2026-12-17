# Try TongFlow

Select a skill in your host’s picker. The slash names below are shorthand. A host may expose a different invocation syntax, such as `$tongflow:teach` in Codex.

Use the language you normally speak. Each skill follows your conversation unless you ask otherwise. You can keep the discussion in one language and request a document in another.

## Trajectory

> /trajectory Leave short reading notes for the two textbooks in this folder. I want to find where each author introduces pairing and which diagram the later exercises rely on.

Choose where to save if needed. The notes follow each book in order and point back to the relevant pages, including shared figures or definitions. You can narrow the scope to a chapter or ask for a finer index.

> /trajectory Which examples rely on pairing even though the authors never use that word? Show just the clue, the obstacle it removes and the original pages.

> /trajectory Update the chapter 5 references for the new edition. Preserve my annotations.

> /trajectory For exercise 12 only, work out an independent solution and check it. Keep it separate and link it from the reading notes.

## Teach

> /teach I understand the basics of reinforcement learning. Why does PPO clip the probability ratio? Show how the probability of one action changes and save a Markdown study guide.

Then try a follow-up.

> Keep the same example. I thought the ratio meant the reward increased. Where did I go wrong?

Teach records the learner’s question and reasoning in the local topic structure. It can connect this conversation to later questions and produce separate study materials. Try asking what you originally thought about the probability ratio.

> /eval For my current goal of implementing PPO, what have we actually worked through about clipping? How would the gaps change if my goal were to analyze the objective mathematically?

Eval can compare both goals with the same teaching records and learner statements. A worked numerical example may be relevant to both goals without covering a derivation.

> /teach From now on, start algorithm lessons with one concrete input. Skip formulas for this answer only.

The first request changes your Teach note. The second applies once. You can ask the agent to show the file path or edit it yourself.

## Eval

> /eval I want to understand convergence well enough to prove results and construct counterexamples. Save that goal and compare my studies with the course outline. What does the outline leave out?

> /eval Pause my course goal. Keep the reviews and add a separate goal for reading research papers.

The same study history can inform both goals. Edit the Markdown yourself or ask for changes. A goal sets the depth of study you want. An assessment of past study can leave ability open.

## Testme

> /testme Check whether I can use the definition of convergence on unfamiliar sequences.

Choose a format for this sitting. With a printed paper, you can return a photo or type your work. With the offline HTML example, attach the downloaded answers file. You can also supply your own exercise directly.

> /testme Here is my proof and the original question. Grade the proof, show how to repair my argument and explain any other approach that sheds light on the idea.

> /testme Recheck the deduction in my earlier submission. I used an equivalent definition.

Each review links to the original response. A regrade leaves the earlier judgment available.

## Organize

> /organize Use the drafts, meeting notes and experiment plots in this conversation to make a home page for the teammate taking over next week. Keep disagreements and source links visible. Leave the originals in place.

Organize can start with the supplied materials. If a choice matters, it can show what would change with a different scope or approach. When you specify the outcome and permissions, it can proceed directly.

> /organize We added two sets of results to the last experiment log. Update the affected sections and keep my edits to the summary.

Organize can compare source records with the earlier collection. The agent should report missing access and preserve manually edited text.

> /organize Add bookmarks to the scanned books in the folder I selected. Use each printed table of contents, except keep only chapter headings for the workbook.

When the depth is open, Organize asks how much of the book's structure to keep. For several books you can type a single rule with exceptions. The resulting PDF copies have clickable entries in the reader's bookmarks panel. The originals stay intact.

> /organize Reconstruct why our team changed its design from these discussions and commits. Preserve disagreement and link to the original decisions.

## Together

> /trajectory /organize Read this collection and build a study guide around the problems I want to solve. Link each approach to the author's original treatment.

> /eval /testme Check my study coverage for this goal and prepare a test on the material I've studied. I want the coverage report even if I finish the test next week.

> /organize How has my reasoning about sequences changed this term? Use my study questions, attempts and regrades. Show where the evidence is too thin to tell. Keep the originals intact and save a review I can update.

> /organize Give me a reading order for the four study guides I selected and this experiment log. Leave the originals in place.

Organize may read the materials you select. Teach continues to use the learner’s questions and feedback as evidence. Neither skill requires the other to be installed.
