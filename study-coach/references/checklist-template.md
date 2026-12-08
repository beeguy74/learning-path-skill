# checklist.md template

study-coach set up (Mode 1) uses this file to write `checklist.md` in the study repo.
Re-plan and finish tick its boxes. The routine reads the ticks every morning.

## How to use this template

- Read the whole subject before writing. Use the Read tool with `pages`, or `pdftotext -layout subject.pdf -` when it is installed.
- Copy everything below the `TEMPLATE START` line into `checklist.md`.
- Replace every `{{UPPER_SNAKE}}` placeholder. Delete every `<!-- guide: ... -->` comment.
- Write one item per requirement. Quote the subject, or paraphrase it closely. Never merge two requirements into one item.
- Give every item exactly one `Verify:` line: the command, screen or observation that proves the item at the defense. The plan's defense questions are written from these lines.
- Give every item a fixed ID: `M1`, `M2`, ... in the mandatory part and `B1`, `B2`, ... in the bonus part. Number them in order through the whole file.
  - The plan's "Checklist items covered" lines, re-plan and the routine refer to these IDs.
  - Never renumber once `plan.md` exists. Add a new item at the end of its part, with the next free number.
- Group items with `###` headings that follow the subject's chapters or themes. Use as many groups as the subject needs.
- Rules that are not features still count as items: Makefile rules, norm, forbidden functions, file names, README requirements, the AI chapter, submission rules and special rules for the evaluator. `42-notes.md` lists the usual ones.
- **No bonus part** in the subject: delete the whole `## Bonus` section, including its rule line. Write no bonus text anywhere else.
- **Free topic:** items come from `topic.md` and its done criteria. See `free-topic.md`.

Example item:

```markdown
- [ ] **M7** The installation code is idempotent: running it several times gives the same working result.
  - Verify: a second playbook run ends with `changed=0`, and the site still works.
```

<!-- TEMPLATE START -->
# {{PROJECT}} subject checklist

Derived from `subject.pdf` ({{SUBJECT_TITLE}}, version {{SUBJECT_VERSION}}).
Each item quotes or closely paraphrases the subject. Each **Verify** line says how to prove the item at the defense.
An item is ticked (`- [x]`) only after the student confirms that it works.

## Mandatory

### {{GROUP_NAME}}
<!-- guide: one group per subject chapter or theme, for example "Program behaviour", "Error handling", "Makefile and norm". Repeat the group as often as needed. -->

- [ ] **M1** {{REQUIREMENT}}
  - Verify: {{HOW_TO_PROVE_AT_DEFENSE}}
- [ ] **M2** {{REQUIREMENT}}
  - Verify: {{HOW_TO_PROVE_AT_DEFENSE}}

### README and AI usage
<!-- guide: keep when the subject has README requirements or an AI chapter (see 42-notes.md). Quote the exact README rules of the subject. -->

- [ ] **M{{N}}** The README says which parts of the project were AI-generated, and for which tasks AI was used.
  - Verify: open the README's AI-usage part and point to the files or functions it names.
- [ ] **M{{N}}** Every line of the project can be explained without AI help.
  - Verify: explain a file the evaluator picks at random, and make a small change to it live.

### Submission and defense

- [ ] **M{{N}}** {{SUBMISSION_RULE}}
  - Verify: {{HOW_TO_PROVE_AT_DEFENSE}}
  <!-- guide: file and folder names, what goes into the vogsphere repo, Makefile rules, norm, forbidden functions. -->
- [ ] **M{{N}}** {{EVALUATOR_RULE}}
  - Verify: {{HOW_TO_PROVE_AT_DEFENSE}}
  <!-- guide: special rules for the peer evaluation, for example Cloud-1's owner login to the cloud account. Delete when the subject has none. -->

## Bonus

Bonus items are graded only if the mandatory part is perfect: complete, and impossible to make fail. Start them only after the mandatory checkpoint in `plan.md`.

- [ ] **B1** {{BONUS_REQUIREMENT}}
  - Verify: {{HOW_TO_PROVE_AT_DEFENSE}}
