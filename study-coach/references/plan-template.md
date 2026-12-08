# plan.md template

study-coach set up (Mode 1) uses this file to write `plan.md` in the study repo. Re-plan (Mode 2) uses it to rewrite the remaining days.
The routine reads `plan.md` every working morning, so some lines have a fixed form. They are marked **Contract** below.

## How to use this template

- Copy everything below the `TEMPLATE START` line into `plan.md`.
- Replace every `{{UPPER_SNAKE}}` placeholder. Delete every `<!-- guide: ... -->` comment.

### Contract: what the routine relies on

- **Session headings** have exactly the form `### Day N — Dow YYYY-MM-DD`: an em dash (U+2014), an English three-letter weekday and an ISO date.
  - In the skeleton, each session heading is `### {{SESSION_HEADING}}`. Replace it with one line printed by `plan_dates.py dates`, unchanged. Never type a heading by hand.
  - No other heading may start with `Day` and a number.
- **Checkpoint headings** start with `## Checkpoint`. There may be one or more. The routine reads them when the student is behind.
- **The cut list** is under the heading `## Cut list`. The routine suggests cuts from it, in order, and skips a cut whose Cut cell ends with `(applied YYYY-MM-DD)`.
- **The status line** `- **Status:** done | partly | skipped` marks a past day, with one of the three words, for example `- **Status:** partly`.
  - Only re-plan writes it, as the first line of the day block, right under the heading.
  - Never put a status in the heading. Set up never writes a status line.
- **The Assumptions table** stores the evaluation date, the weekday spec (the exact `--weekdays` value) and the days off (the exact `--skip` dates) literally. Re-plan reads them from there.
- **Day block labels** are exactly the ones in the skeleton. The routine reads Goal, Build, Done when, Checklist items covered, Defense questions and Time split by their labels.
- After writing, run `plan_dates.py check plan.md`. It must print `OK`.

### Writing the day blocks

- Field order: Status (past days only), Goal, Learn, Build, Done when, Checklist items covered, Defense questions, Time split.
  - Optional lines go after Build (`- **Lab:**`, a short hands-on exercise) or after Time split (`- **Tip:**`, a one-line note).
- Order of the days: mandatory work first, then the mandatory checkpoint, then the bonus days (only with a bonus part), then the final days (rehearsal, buffer, evaluation).
- Goal is one plain sentence, with no backticks or other markdown: the routine copies it into the phone push.
- Day 1 starts by clearing the front-loaded blockers, and its Time split starts with them (for example `30 min blockers / ...`).
- The Time split adds up to the session length in minutes. It always ends with about 10 minutes for the defense questions and the notes.
- Learn links point to official documentation (language reference, man pages, the tool's own docs), at the exact section when possible. For a topic with no official docs (an algorithm, for example), use a well-known reference or tutorial. Learn always comes before Build.
- Build says what is written today, in files or functions.
- Done when items are checkable: a command and its expected output, a file that exists, an explanation the student can give.
- Checklist items covered lists item IDs with a short name, for example `M3 idempotent; M5 only 22/80/443`.
- Defense questions: exactly 3, numbered, about the code written that day. Write them from the `Verify:` lines of the items covered.

### Other sections

- With `--end <evaluation date>`, the last heading is the evaluation day itself. Write it as a short block from the "evaluation day" skeleton: no new learning or building, Done when is the evaluation passed, and its 3 questions are whole-project questions.
- The cut list starts with the bonus items (when there is a bonus part), then nice-to-haves, then turning the buffer day into a work day. Write the buffer row only when the plan has a buffer day.
- The last row of the cut list is always the author-mode switch, word for word as in the skeleton.
- The never-cut list is the mandatory part: every mandatory item ID with a short name, plus the README AI-usage part and any special evaluator rule.
- **No bonus part:** delete the bonus days section, the bonus rows of the cut list and every other bonus line. Write no bonus text anywhere.
- **Free topic:** rename `**Defense questions:**` to `**Self-check questions:**`, and drop the 42-only parts. See `free-topic.md`.

### Re-plan

- Keep every past day block as it is. Add only the status line as its first line. Never delete a past day.
- Write the new blocks under the headings printed by `plan_dates.py dates --first-day N`, where N follows the last past day.
- Apply cuts in cut-list order until the remaining items fit. Never cut a never-cut item.
- Mark each applied cut by adding ` (applied YYYY-MM-DD)` at the end of its Cut cell, with the re-plan date. The routine then stops suggesting it.
- Checkpoint sections are not day blocks: move each one after the new day it checks. Update its heading (day number and date) and its "If this is missing / Then" table, so it never points at a cut that is already applied.
- Update every other day number or date the new dates change: the Sessions row of the Assumptions table, the Top risks, notes such as "decided on Day N".
- If every bonus day is cut, keep the bonus days heading with one line: "All bonus days cut on YYYY-MM-DD (cuts 1 to N)."
- When the last cut is applied, each remaining day becomes: the agent writes these files alone; the student studies them, explains them back and answers defense questions on them.

### Example day block (Cloud-1, shortened)

```markdown
### Day 3 — Thu 2026-11-26

- **Goal:** Move to roles and close the host firewall to 22/80/443.
- **Learn:**
  - Role layout, defaults: [Roles](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_reuse_roles.html)
  - Handlers: [Handlers](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_handlers.html)
- **Build:** `roles/common`: the Day 2 tasks moved in, plus ufw (allow 22 before enabling, deny incoming, allow 80 and 443).
- **Done when:**
  - `sudo ufw status verbose` shows deny incoming and only 22, 80 and 443 allowed.
  - The second run ends with `changed=0`, and SSH still works.
- **Checklist items covered:** M12 roles; M16 only 22/80/443.
- **Defense questions:**
  1. Why must the SSH rule exist before ufw is enabled?
  2. What is the difference between `closed` and `filtered` in nmap?
  3. When does a handler run, and how often?
- **Time split:** 35 min learn / 75 min build / 10 min questions and notes.
```

<!-- TEMPLATE START -->
# {{PROJECT}}: {{SESSION_COUNT}}-session study and build plan

Written {{WRITTEN_DOW}} {{WRITTEN_DATE}}. Requirements come from [`checklist.md`](checklist.md) and `subject.pdf`. The learning design is [`design.md`](design.md).

## Assumptions (correct these first)

| Assumption | Value | If wrong |
|---|---|---|
| Evaluation date | {{EVAL_DATE_ISO}} | Earlier: re-plan and apply the cut list now |
| Working days | `{{WEEKDAY_SPEC}}` ({{WORKING_DAYS_IN_WORDS}}) | An extra working day gives one more buffer session |
| Days off | {{DAYS_OFF_ISO}} | A day off removed gives one more session |
| Session length | {{SESSION_HOURS}} h | Shorter: apply the first cut list items from Day 1 |
| Sessions | {{SESSION_COUNT}}: Day 1 on {{FIRST_SESSION_DATE}} to Day {{SESSION_COUNT}} on {{FINAL_SESSION_DATE}} | Re-plan with study-coach |
| Morning brief | {{PUSH_TIME}} ({{TZ}}) on working days | Run study-coach to move it |
| Code repo | {{CODE_REPO_URL}} (or none) | |
| Study repo | {{STUDY_REPO_URL}} (private) | |
| {{ASSUMPTION}} | {{VALUE}} | {{IF_WRONG}} |

<!-- guide: re-plan reads the first three rows literally. {{EVAL_DATE_ISO}} is YYYY-MM-DD, or "none (--sessions N)" when the plan was built from a session count. {{WEEKDAY_SPEC}} is the exact --weekdays value given to plan_dates.py, for example mon-sat. {{DAYS_OFF_ISO}} is the exact --skip dates, comma-separated YYYY-MM-DD, or "none". Add a row for anything else the plan relies on: accounts, hardware, a special evaluator rule. Mark a blocker in bold and add it to the blockers list. -->

## How a session runs

| Phase | You | Agent |
|---|---|---|
| Start (5 min) | Read today's block. Answer yesterday's 3 defense questions from the morning brief | Checks the answers honestly and fills the gaps |
| Learn | Read the linked doc sections | Explains, answers, draws the flow, gives a small exercise when useful |
| Build | Write the code together with the agent. You drive and decide | Co-writes and reviews. Explains every line it writes before you keep it |
| End (10 min) | Answer today's 3 defense questions. Add one line to the AI-usage notes in `README.md`. Commit | Asks the questions about the code written today. Ticks the items you confirm in `checklist.md` |

Rules that hold every day:

- Learn comes before Build.
- No line goes into the repository that you cannot explain.
- {{DAILY_RULE}}
<!-- guide: project rules, for example "run the playbook twice per session", "norm check before each commit", "no secret in git". -->

## Decisions fixed now to save time

| Topic | Decision | Why |
|---|---|---|
| {{TOPIC}} | {{DECISION}} | {{REASON}} |

## Front-loaded blockers (all on Day 1)

- [ ] {{BLOCKER}}
<!-- guide: accounts, installs, access rights, special evaluator rules from the subject (for example an owner login), anything that could stop the work or the defense. -->

---

### {{SESSION_HEADING}}

<!-- guide: {{SESSION_HEADING}} is one line printed by plan_dates.py dates, pasted unchanged. Repeat this block for each mandatory session. Re-plan only: the first line under the heading is the status line. -->

- **Goal:** {{ONE_SENTENCE_GOAL}}
- **Learn:**
  - {{CONCEPT}}: [{{DOC_TITLE}}]({{OFFICIAL_DOC_URL}})
- **Build:** {{WHAT_IS_WRITTEN_TODAY}}
- **Done when:**
  - {{CHECKABLE_RESULT}}
- **Checklist items covered:** {{ITEM_IDS_WITH_SHORT_NAMES}}
- **Defense questions:**
  1. {{QUESTION_ABOUT_TODAYS_CODE}}
  2. {{QUESTION_ABOUT_TODAYS_CODE}}
  3. {{QUESTION_ABOUT_TODAYS_CODE}}
- **Time split:** {{N}} min learn / {{N}} min build / 10 min questions and notes.

## Checkpoint 1: {{WHAT_MUST_WORK}} (end of Day {{N}}, {{DOW}} {{DATE}})

<!-- guide: optional mid-plan checkpoint, placed right after the day it checks. Add more if the plan is long. The mandatory checkpoint below is required. -->

Must be true:

- [ ] {{CHECKABLE_STATE}}

| If this is missing | Then |
|---|---|
| One box | Fix it in the first 30 minutes of the next session and apply cuts 1 to {{N}} |
| Two or more boxes | Re-plan with study-coach before the next session |

### {{SESSION_HEADING}}

<!-- guide: {{SESSION_HEADING}} is one line printed by plan_dates.py dates. The remaining mandatory days, same block as above. -->

## Checkpoint 2: mandatory part complete (end of Day {{N}}, {{DOW}} {{DATE}})

Must be true:

- [ ] Every mandatory item in `checklist.md` is ticked, and its Verify line passes.
- [ ] You can answer every defense question so far without notes.

| If this is missing | Then |
|---|---|
| Any mandatory item | The bonus days become mandatory work: apply the bonus cuts first |

<!-- guide: no bonus part: write "Re-plan with study-coach before the next session" in the Then column instead. -->

## Bonus days

<!-- guide: only when the subject has a bonus part; delete this whole section otherwise. Bonus is graded only if the mandatory part is perfect, so these days are the first to go when the student is behind. -->

### {{SESSION_HEADING}}

- **Goal:** Bonus: {{BONUS_GOAL}}
- **Learn:**
  - {{CONCEPT}}: [{{DOC_TITLE}}]({{OFFICIAL_DOC_URL}})
- **Build:** {{BONUS_WORK}}
- **Done when:**
  - {{CHECKABLE_RESULT}}
- **Checklist items covered:** {{BONUS_ITEM_IDS}}
- **Defense questions:**
  1. {{QUESTION_ABOUT_TODAYS_CODE}}
  2. {{QUESTION_ABOUT_TODAYS_CODE}}
  3. {{QUESTION_ABOUT_TODAYS_CODE}}
- **Time split:** {{N}} min learn / {{N}} min build / 10 min questions and notes.

## Rehearsal and evaluation days

### {{SESSION_HEADING}}

- **Goal:** Pass a timed defense rehearsal against every checklist item, from a fresh clone.
- **Learn:** nothing new. The agent plays the evaluator.
- **Build:** only the fixes the rehearsal finds. Write `evaluation.md` from the steps that worked.
- **Done when:**
  - Every Verify line in `checklist.md` passes in one run.
  - You answered every question without notes, and made one small live change the agent asked for.
- **Checklist items covered:** all items.
- **Defense questions:**
  1. {{WHOLE_PROJECT_QUESTION}}
  2. {{WHOLE_PROJECT_QUESTION}}
  3. {{WHOLE_PROJECT_QUESTION}}
- **Time split:** {{N}} min rehearsal / {{N}} min fixes / 10 min questions and notes.

<!-- guide: optional buffer day here (fixes only), when the dates leave room for one. -->

### {{SESSION_HEADING}}

<!-- guide: the evaluation day, when --end is the evaluation date. -->

- **Goal:** Pass the evaluation.
- **Learn:** re-read the README, its AI-usage part, and the defense questions of the earlier days.
- **Build:** nothing new. Follow `evaluation.md`.
- **Done when:** the evaluation is passed, and the cleanup in `evaluation.md` is done.
- **Checklist items covered:** all items.
- **Defense questions:**
  1. {{WHOLE_PROJECT_QUESTION}}
  2. {{WHOLE_PROJECT_QUESTION}}
  3. {{WHOLE_PROJECT_QUESTION}}
- **Time split:** {{N}} min final check / {{N}} min evaluation / 10 min cleanup.

---

## Cut list (apply in this order when behind)

| # | Cut | Cost of cutting |
|---|---|---|
| 1 | Bonus: {{BONUS_ITEM}} ({{BONUS_ITEM_ID}}) | No mandatory points lost. Bonus counts only if the mandatory part is perfect |
| 2 | {{NICE_TO_HAVE}} | {{COST}} |
| {{N}} | The buffer day becomes a work session (only when there is a buffer day) | No safety margin |
| {{N}} | The agent writes the rest alone; each remaining day studies those files for the defense. | You co-write less. Each remaining day, you study the agent's files, explain them back and answer defense questions on them |

<!-- guide: one row per bonus item first. No bonus part: start with the nice-to-haves. Re-plan marks an applied cut by adding " (applied YYYY-MM-DD)" at the end of its Cut cell. -->

## Never cut

- {{MANDATORY_ITEM_ID}} {{SHORT_NAME}}
- The README AI-usage part.
<!-- guide: every mandatory item, and any special evaluator rule. -->

## Top risks

| # | Risk | Mitigation |
|---|---|---|
| 1 | You cannot explain a line at the defense | Learn before Build; 3 defense questions every day, asked again the next morning; AI-usage notes every day; a random-file explanation in the rehearsal |
| 2 | {{RISK}} | {{MITIGATION}} |
<!-- guide: 3 to 5 risks, each with a mitigation that the plan actually schedules. -->
