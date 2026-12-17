# Designing useful alternatives

Do the design work for the reader. Make clear what each choice would let them read, what they would give up and which originals it would affect. Adapt, combine or skip the examples below. Present the choices in the user's language.

## Ask only questions that change the work

- For “please organize this,” look for relevant groups of materials in the conversation. If one topic stands out, propose three plausible boundaries. If several independent topics emerge, offer three candidate subjects. With no useful clues, ask for one location, project or intended use. Do not invent candidates.
- If the user specified the structure but left depth open, focus on depth. If the scope is clear and they asked for a chronological Markdown index with links only and no file moves, proceed directly.
- When scope, structure and rewriting depend on each other, show three small previews or three options the user can mix. If the scope would change the structure entirely, settle the boundary before designing that structure. Use judgment when asked to decide. Keep originals in place without permission to change them.
- Offer three feasible plans with concrete differences. Explain which one best serves this reader now. If only two are viable, say so and show those two. Once the user has decided, continue without repeating questions.
- Prefer `functions.request_user_input_async` where available. Other hosts may offer `request_user_input` or `message_user__request_user_input`. Adapt to the actual interface. Keep questions self-contained and options brief. Show any needed previews and tradeoffs in the conversation first. Put the recommendation first and allow free text. A preselected option, a timeout or an answer to a different question grants no permission.

## Example across platforms

A user is discussing a new product trial. Local files hold screenshots and logs, Notion has interviews and decisions, and Drive has metrics and an older prototype. Design choices from actual findings. The following examples illustrate possibilities.

### Scope and moves

A single report, a related group of user problems and the whole project have different boundaries. Say what each includes and excludes. Ask about moving originals alongside scope when helpful.

```json
{
  "questions": [
    {
      "title": "Most of these materials concern the trial experience. Which ones should go into this guide?",
      "options": [
        "The full trial, including interviews, screenshots and decisions",
        "Only first sign-in failures, including logs and reproduction steps",
        "The entire product iteration, including old prototypes and post-launch metrics"
      ]
    },
    {
      "title": "Which originals may I move? Shared Notion and Drive items will stay in place.",
      "options": [
        "Leave everything in place and link from the guide",
        "Move only local trial screenshots to the project's evidence folder",
        "Move local screenshots and standalone logs to evidence and repair links"
      ]
    }
  ]
}
```

### Reading structure

The same evidence can support several ways through the guide.

| Approach | Reader's path | Tradeoff |
| --- | --- | --- |
| Follow the user | First sign-in → setup → first success → failure cases | Useful for improving the experience. Technical causes are spread across steps. |
| Follow the decisions | Why sign-in changed → evidence → discarded options → verification | Helps a new teammate take over. Individual faults take longer to find. |
| Look up symptoms | Missing code, blank screen or lost data → reproduction and logs | Fast for troubleshooting. The project history needs a separate view. |

### Depth and fidelity

Use the same excerpt to demonstrate the difference if it helps the reader choose.

- **Annotated index.** Keep interviews and screenshots intact. Link to specific paragraphs and log timestamps. Readers open originals as needed.
- **Issue guide.** Group each problem's reports, images, evidence and status together. Consolidate repetition while preserving distinct quotations and source locations.
- **Evidence-based review.** Reconstruct the timeline and causes. Check versions and counterexamples. Distinguish findings from hypotheses. Preserve key quotations and evidence links in an appendix. Allow more preparation time for a handoff.

A short guide can still go into depth. Estimate length or effort only once enough material has been inspected. Avoid implying an inventory is complete with invented counts or percentages.
