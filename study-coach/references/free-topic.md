# Free topic

How the free-topic path differs from the 42 path. A free topic has no subject PDF: the input is a goal, a deadline or a number of sessions, and what "done" looks like.
Everything not listed here works as on the 42 path: the same templates, the same date script, the same routine.

## Inputs

Ask in one short exchange:

- the goal, in the student's own words;
- the done criteria: what the student can do or show at the end, in checkable terms;
- level per area, hours per session, working weekdays, start date, days off;
- a deadline or a number of sessions;
- timezone and push time;
- whether there is a practice code repo (usually not).

## topic.md replaces subject.pdf

The study repo holds `topic.md` instead of `subject.pdf`. The other file names stay the same: `checklist.md`, `design.md`, `plan.md`, `evaluation.md`.

```markdown
# {{TOPIC_TITLE}}

- **Goal:** {{GOAL_IN_THE_STUDENTS_WORDS}}
- **Done criteria:** {{WHAT_THE_STUDENT_CAN_DO_OR_SHOW_AT_THE_END}}
- **Deadline:** {{DEADLINE_OR_SESSION_COUNT}}
- **Sources the student wants to use:** {{BOOKS_COURSES_DOCS}}
- **Out of scope:** {{WHAT_IS_NOT_PART_OF_THIS_TOPIC}}
```

## What to drop

- Everything about the bonus: no `## Bonus` section, no bonus days, no bonus rows in the cut list.
- Everything about vogsphere: no hand-off, no `git archive` step, no graded repo.
- The AI chapter: no AI-usage checklist items, and no README AI-usage line in the session table of `plan.md`.
- In `design.md`, the anti-goal about study files in the graded repository.
- 42 peer-evaluation rules and `42-notes.md` as a whole.
- In `checklist.md`, the "README and AI usage" and "Submission and defense" groups.
- In `plan.md`, the evaluation-day block (a free topic has no evaluation day), and any wording about a fresh clone, an evaluator or vogsphere.

## What to rename

- **Defense questions become self-check questions.** In `plan.md`, the day field is `**Self-check questions:**` instead of `**Defense questions:**`. The routine accepts both labels.
- **Verify lines** in `checklist.md` say how the student proves the item to themselves: an exercise solved without help, a short explanation, a program that runs.
- **The evaluation becomes the done criteria.** `evaluation.md` keeps its file name, but it is a done-criteria check: one step per done criterion, then a final self-check. It has no fresh clone, no vogsphere and no evaluator steps, unless the topic itself needs them.
- **The checklist** is built from `topic.md`: each done criterion splits into the skills it needs, and each skill becomes an item. `## Mandatory` holds them all.
- **The rehearsal day becomes the final self-check day:** the student meets each done criterion without help, and the agent checks. No fresh clone, no evaluator.
- **The author-mode cut row** ends with "for the final self-check" instead of "for the defense": "The agent writes the rest alone; each remaining day studies those files for the final self-check."
- **The never-cut list** holds every checklist item, because each one comes from a done criterion. Cuts are therefore cuts in depth: fewer exercises, a shorter review, a merged day, the buffer day.
- **Practice code,** when there is no code repo, goes in a `practice/` folder of the study repo. Put its build output (for example Rust's `target/`) in a `.gitignore` on Day 1.

## No code repo

- There is usually no code repo: `{{CODE_REPO_NAME}}` is `none` in the routine prompt.
- The routine then has one source (the study repo), and judges progress from the `checklist.md` ticks only.
- So the study sessions must tick `checklist.md`. Write the session rules into the study repo itself:
  - `CLAUDE.local.md` from `claude-local-template.md`, study repo placement, at the root of the study repo;
  - the line `CLAUDE.local.md` in the study repo's `.git/info/exclude`, before the first `git add`. The file is never committed, so the routine's clone never loads it.
- Study sessions then run in the study repo. Each one ends with the day's self-check questions, ticks the items the student confirms, and commits and pushes on the student's word.
- If the student does keep a practice repo, treat it as the code repo: the pointer file goes there, it becomes the second routine source, and the routine checks its commits, as on the 42 path.

## Finish mode

- Tick the confirmed items and list the open ones.
- Write or refresh `evaluation.md` as the done-criteria check.
- After the student's yes, disable the routine. There is no hand-off to print.
