# study-coach skill: design

Date: 2026-12-07. Status: approved; revision 2 applies the devil's advocate's plan review (see `plan.md`, "Revision 2").

## Intent and why

During the 42 project Cloud-1, one workflow worked well for the student:

1. Break the subject PDF down into a checklist of requirements.
2. Turn it into a learning design and a day-by-day plan fitted to the real time available.
3. Get a short brief pushed to the phone every working morning by a scheduled claude.ai routine. The brief reads the plan, checks yesterday's commits, asks yesterday's defense questions and lists today's goal.

The student wants that workflow as a reusable personal Claude Code skill, so every new project starts the same way without rebuilding it from memory. 42 subjects are the main use, because that is what was proven. A free learning topic (no PDF, just a goal) is a secondary option, mentioned in the skill and handled with a lighter flow.

Reference artifacts from Cloud-1, to copy structure from (not content):

- `~/projects/cloud-k3s/docs/subject-checklist.md`: checklist with "Verify" lines.
- `~/projects/cloud-k3s/docs/learning-pipeline-design.md`: learner profile, goals, decisions, module outline.
- `~/projects/cloud-k3s/docs/12-day-plan.md`: assumptions, session format, fixed decisions, blockers, day blocks, checkpoint, cut list, never-cut list, top risks.
- `~/projects/cloud-k3s/EVALUATION.md`: evaluation-day runbook.
- The Cloud-1 routine prompt, quoted in "Routine" below.

## Goals

- One skill, usable from any directory, that sets up a study repo for a new project in one session.
- 42 path: input is a subject PDF, covering the mandatory part and, when present, the bonus part.
- Free-topic path: input is a goal, a deadline and what "done" looks like.
- The plan fits the student's actual hours per session, working weekdays, days off, start date and evaluation date.
- Every working day the student gets a phone push and a brief, without opening anything.
- When the student falls behind, the skill re-plans the remaining days on request, and the routine keeps working with the new plan.
- At the end, the skill turns the routine off and prepares the evaluation.

## Non-goals

- Calendar integration. The student explicitly rejected calendars: "claude instruments are enough".
- Enforcing a tutor-only rule. The student writes code together with the agent (see "Working mode").
- Deep support for free topics. They get the same plan and routine, without 42-specific parts.
- Creating cloud or other external resources for the project itself.

## Anti-goals (failure even if it technically works)

- The subject PDF, secrets or account identifiers end up in a public repository.
- The routine keeps sending pushes after the plan ends, or runs with write access.
- A heading date is wrong, so the routine says "no session today" on a working day.
- A push arrives without the brief behind it, or with raw markup in its text.
- The student reaches the defense with code they cannot explain.

## Constraints

- **The student's global rules** (`~/.claude/CLAUDE.md`) bind the skill:
  - Claude never creates GitHub repos (`gh repo create` is forbidden): the skill prints the command for the student to run.
  - No commit or push unless the student asks.
  - Questions get answers, not changes.
  - Code comments are at most two lines.
  - Since 2026-12-07, `CLAUDE.md` allows claude.ai scheduled routines: Claude may create one, trigger a test run, read its runs, and update it (including enable and disable) after the student says yes to the name, schedule and prompt shown. Delete only when asked.
- **The routine** runs in claude.ai's cloud:
  - It can only read repositories on GitHub that the student connected with `/web-setup`. A private repo also needs the Claude GitHub App installed with access to it.
  - Each source repo is cloned to `/home/user/<repo>`; the working directory is the first source (seen in the Cloud-1 run log).
  - A plain 5-field cron is in UTC. A `CRON_TZ=<zone>` prefix makes it local time; the RemoteTrigger API reference documents it, so it is the primary form. The setup still checks the server-parsed next run time.
  - `Bash` lets a run push to `claude/` branches. The tool list alone does not make it read-only: the prompt forbids writes, and the student may add a GitHub ruleset.
- **Code repo:** the project code lives on GitHub while the student works. It goes to the 42 vogsphere repository only at the end; vogsphere is the graded repo, and only its content is evaluated.
- **Study repo:** one per project, separate from the code repo, **private** on GitHub (it holds the subject PDF).

## Approaches

| Approach | Trade-off | Chosen |
|---|---|---|
| **One skill, three modes** (set up, re-plan, finish), templates as reference files, plus a small date script | One place to maintain. The script makes heading dates exact | **Yes** |
| Two skills: planner + routine | The routine part could serve any plan, but two skills must stay in sync, and they are always used together | No |
| One skill without the date script | Less to maintain, but every heading date depends on the model's weekday arithmetic, and one wrong date breaks the routine for that day | No |

## Decided by the student

- 42 subjects first, mandatory and bonus; free topic mentioned as an option.
- One study repo per project, separate from the code; code on GitHub during the project.
- Falling behind is handled by **re-plan on demand**. The last item of every cut list is: "the agent writes the rest alone; each remaining day studies those files for the defense".
- Approach: one skill with three modes and a date script.
- **Working mode:** the student writes code together with the agent. No tutor-only rule.
- **Routines:** Claude creates, test-runs, updates and disables them itself, after the student's yes. The exception was added to `CLAUDE.md`.

## Design

### Location and name (Claude's call)

- Skill name `study-coach`.
- **Source:** the git repo `~/projects/learning-path-skill` (GitHub `beeguy74/learning-path-skill`). The skill itself is `study-coach/`, and this design and the build plan are in `docs/`.
- **Install:** `~/.claude/skills/study-coach` is a symlink to `~/projects/learning-path-skill/study-coach`, as `icm-agent` is linked.

Proposed layout:

```
study-coach/
  SKILL.md                    modes, workflow, rules
  references/
    checklist-template.md
    design-template.md        learner profile + learning design
    plan-template.md          day plan, including the heading contract
    routine-prompt.md         routine instructions with placeholders
    evaluation-template.md    evaluation-day runbook
    claude-local-template.md  pointer file written into the code repo
    42-notes.md               42-specific rules (bonus, AI chapter, vogsphere, defense)
    free-topic.md             differences for the free-topic path
  scripts/
    plan_dates.py             session dates and headings
```

### Study repo (produced per project)

```
<project>-study/
  subject.pdf      42 path (topic.md on the free-topic path)
  checklist.md
  design.md        learner profile + learning design
  plan.md          day plan; the routine reads this exact path
  evaluation.md    evaluation runbook, written in the last days
```

File names are fixed, so the routine template never changes between projects.

### Mode 1: set up

Triggered by phrases like "break down this subject", "new 42 project", "make me a study plan".

1. **Collect inputs** in one short exchange:
   - the subject PDF path, or the topic goal;
   - the code repo URL on GitHub (it may not exist yet);
   - the student's level per area the subject needs (a table like Cloud-1's);
   - hours per session, working weekdays, start date, days off, evaluation date or deadline;
   - timezone and push time (default 08:40 local, Mon–Sat).
2. **Checklist** (`checklist.md`): every requirement of the subject, quoted or closely paraphrased, with a **Verify** line saying how to prove it at the defense.
   - Mandatory and bonus in separate sections.
   - Bonus items say: graded only if the mandatory part is perfect.
3. **Design** (`design.md`): learner profile, goals, non-goals, anti-goals, fixed decisions, module outline. Modules map to checklist items.
4. **Plan** (`plan.md`):
   - Get the session dates from `plan_dates.py`, then write the plan from `plan-template.md`.
   - Mandatory work comes first. Bonus days come only after the mandatory checkpoint.
   - The cut list starts with bonus items and ends with the author-mode switch.
   - The never-cut list is the mandatory part.
5. **Code repo pointer:** write `CLAUDE.local.md` into the code repo from `claude-local-template.md`, and add it to the code repo's `.git/info/exclude`, so it is never committed or pushed to vogsphere. It tells any agent session in the code repo:
   - where the study repo and `plan.md` are;
   - to start a session by reading today's block;
   - to end a session by asking today's defense questions about the code written that day, ticking the finished items in the study repo's `checklist.md` after the student confirms them, and committing and pushing the study repo on the student's word.
   With a code repo that does not exist locally yet, print this step for later. With no code repo at all (usual for a free topic), write the same rules into the study repo as `CLAUDE.local.md`, listed in the study repo's `.git/info/exclude`, so study sessions there still tick `checklist.md`. It is never committed, so the routine does not load it.
6. **Study repo:**
   - Copy the PDF in.
   - Print the commands for the student, in this order: the first commit; `gh repo create <project>-study --private --source .` without `--push`; then, after Claude's read-only check that `gh repo view <owner>/<project>-study --json visibility` shows `PRIVATE`, `git push -u origin <branch>`.
   - Commit and push only on the student's word.
7. **Routine:**
   - Preconditions: the study repo is on GitHub and private, and the Claude GitHub App can see it (and the code repo, if private).
   - Fill `routine-prompt.md` with the project values. Show the schedule: local time and the `CRON_TZ` form. The UTC form with daylight-saving dates is used only if the create is rejected. Push weekdays are the plan's working weekdays.
   - After the student's explicit yes, create it with the RemoteTrigger tool. Sources: the study repo, plus the code repo when there is one. Allowed tools: `Bash`, `Read`, `Glob`, `Grep`, `PushNotification`.
   - Trigger one test run, read its log, and check: both repos cloned, the brief written before the push, a plain push line under 200 characters, and the parsed run time matching the local push time.

### Mode 2: re-plan

Triggered by "I'm behind", "re-plan", or a morning brief that judged the student behind.

1. Read `plan.md`, the checked boxes in `checklist.md`, and the code repo's commits since Day 1. Ask the student where they really stand, and tick any finished items they confirm. When ticks and commits disagree, the student's answer decides.
2. Keep past days as history: mark each one with a first line `- **Status:** done | partly | skipped` inside its block, never in the heading. Never delete them.
3. Get new dates from today or tomorrow up to the evaluation date with `plan_dates.py`.
4. Fit the remaining checklist items into the remaining sessions. If they do not fit, apply cuts in cut-list order until they do. Never cut a never-cut item.
5. If the last cut is applied, each remaining day becomes:
   - the agent writes these files alone;
   - the student studies them, explains them back, and answers defense questions on them.
6. Show a short summary of what moved and what was cut. After the student's yes, write `plan.md`, run `plan_dates.py check`, then commit and push on their word, because the routine only sees what is on GitHub.
7. If the working weekdays changed, show the new schedule and, after a yes, update the routine's cron. The routine takes the end date from the last heading, so a new deadline needs no prompt change.

### Mode 3: finish

Triggered by "plan finished", "evaluation tomorrow", or the routine's end message.

1. Ask the student which open items are done, tick them, then list what is still unchecked.
2. Write or refresh `evaluation.md`: fresh-clone run, live verification steps, cleanup.
3. Print the vogsphere hand-off:
   - copy the code repo's tracked files (for example with `git archive`) into a clean folder, so `CLAUDE.local.md` and other untracked files stay out;
   - add the vogsphere remote;
   - push. The student runs these commands.
4. After the student's yes, disable the routine (RemoteTrigger update, `enabled: false`).

### Plan contract (what the routine relies on)

- Session headings are exactly `### Day N — Dow YYYY-MM-DD`: an em dash, an English three-letter weekday and an ISO date. `plan_dates.py` produces these lines.
- Each day block has:
  - **Goal**;
  - **Learn**, with official doc links;
  - **Build**;
  - **Done when**;
  - **Checklist items covered**;
  - **Defense questions**: 3, numbered;
  - **Time split**.
- A past day may start with `- **Status:** done | partly | skipped` (written by re-plan).
- Sections the routine reads when the student is behind: headings starting with `## Checkpoint` (one or more) and `## Cut list`.
- `plan_dates.py check` treats any markdown heading starting with `Day` and a number as a session heading, and reports one that breaks the contract.

### Date script

- Python standard library only, run as `python3 -I <skill base>/scripts/plan_dates.py ...`, so it works from any directory.
- Input: start date, working weekdays, days off, and either the number of sessions or an end date.
- Output: one heading line per session, in order. Also: `check` for a plan file, and `cron` for the schedule (the `CRON_TZ` form, the UTC form, daylight-saving dates).
- Used by set up and re-plan.

### Routine

Starting point is the Cloud-1 routine. It was created on 2026-11-24 with RemoteTrigger:

- name `cloud1-daily-brief`;
- cron `40 7 * * 1-6` (08:40 Paris in winter);
- model `claude-sonnet-5-5`;
- source: the GitHub repo;
- allowed tools: `Bash`, `Read`, `Glob`, `Grep`, `PushNotification`.

Its instructions:

1. Read-only rules.
2. Get today's date in the student's timezone.
3. Find today's and the previous session's headings in the plan; send an end or no-session push when there are none.
4. Unshallow the clone, list commits since the previous session, and judge each Build and Done-when item as done, partly, not done or can't verify; give an overall status, and suggest cuts when behind.
5. Write the brief, at most 250 words: Day N goal and time split, yesterday's status with commit evidence, the 3 warm-up questions without answers, today's Done-when, cuts if behind.
6. Send one push line under 200 characters.
7. If the student replies in the session: check answers honestly, explain, never write project code.

Changes for the template:

- **Placeholders:** project name, timezone, study repo name, code repo name (or `none`), daylight-saving dates (or `none`). The end date comes from the last heading in `plan.md`, so re-plans need no prompt change.
- **Commits come from the code repo,** checklist ticks from the study repo.
- **Fix the three bugs seen in Cloud-1 test runs:**
  - the push was sent before the brief was written;
  - the brief was sometimes missing;
  - the push text contained literal `<routine_summary>` tags.

  The Cloud-1 run log of 2026-12-07 shows the cause: the push text came wrapped in `<routine_summary>` tags, and after the push a short recap became the final message. The template fixes the order: write the brief, call `PushNotification` exactly once with plain text (no markdown, nothing in angle brackets), then output the brief again, verbatim, as the final message.
- **Write guard:** "Never edit files, commit, push or create branches; use Bash only for date, git fetch, git log, git show, ls, cat and grep."
- **Edge days:** before Day 1, push "plan starts on <date>"; on Day 1, no yesterday or warm-up; after the last day, push "run study-coach finish mode" only when today is 1 to 3 calendar days after the last heading, then stay silent.
- **No code repo:** judge progress from checklist ticks only.
- **Replies in the routine session** stay read-only: check the warm-up answers honestly, explain concepts with the plan's doc links, answer questions. No code changes there.
- **The end-of-plan message** tells the student to run the skill's finish mode, instead of pointing only at the routines page.
- **Daylight saving time:** with the `CRON_TZ` form there is nothing to do. With the UTC fallback, the skill shows each change date at setup, and the brief on the last session before that date says "run study-coach to move the push time".
- **Environment ID:** the routine needs one, and it is account-specific. The skill reads it from an existing trigger (RemoteTrigger list or get) or asks the student. It never hard-codes the Cloud-1 value.

### Working mode

- **The student writes code together with the agent** in the code repo. The skill does not enforce a tutor-only rule.
- **Understanding is guarded instead by the plan:**
  - each day's Learn section comes before Build;
  - every session ends with the day's defense questions about the code written that day;
  - the next morning's brief asks them again;
  - each day adds a line to the README's AI-usage notes.

  42's AI chapter fails a student who cannot explain AI-written code.
- **The heaviest cut,** applied only in re-plan, moves from co-writing to "the agent writes the rest alone, the student studies it".

### 42 notes (content of `42-notes.md`)

- **Bonus** is evaluated only if the mandatory part is perfect.
- **AI chapter** (recent subjects): the README must say which parts were AI-generated, and the student must explain every line.
- **Grading:** only the vogsphere repo's content is graded. Keep study files out of it.
- **Peer evaluation:** the subject may set special rules for the evaluator (Cloud-1: owner login to the cloud account). The skill surfaces such rules on Day 1 as blockers.
- **Defense questions** come from the checklist's Verify lines.

## Left to the builder

- Exact wording of SKILL.md and the templates, and SKILL.md's trigger description.
- The date script's command-line flags.
- How to read the PDF: the Read tool's `pages` option, or `pdftotext` when installed.
- The routine's model, the exact allowed-tools list, and the test-run check.
- Tests for the skill (for example, subagent runs of each mode on the Cloud-1 subject).
- `CLAUDE.local.md` is confirmed as still supported (Claude Code memory docs, checked by the devil's advocate on 2026-12-07).
