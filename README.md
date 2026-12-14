# study-coach

A Claude Code skill that turns a 42 school subject (a PDF), or any learning topic, into a day-by-day study plan. It then sets up a daily morning brief on your phone.

It works in three modes:

- **Set up:** reads the subject and asks about your time and level. Then it writes a private study repo:
  - a checklist of every requirement, with how to prove each one at the defense;
  - a learning design;
  - a dated day plan;
  - an evaluation runbook.

  It also creates a claude.ai scheduled routine that pushes a short brief to your phone every working morning. The brief covers today's goal, yesterday's progress (from your commits) and yesterday's defense questions.
- **Re-plan:** when you fall behind, it keeps past days as history. It fits the remaining work into the remaining days and applies cuts in a fixed order, bonus first.
- **Finish:** ticks the checklist and prepares the evaluation. It prints the hand-off to the graded repo and turns the routine off.

The workflow comes from a real 42 project (Cloud-1), where it worked well. A free learning topic, with no PDF, also works: it uses the same plan and routine without the 42-specific parts.

## Requirements

On your machine:

- [Claude Code](https://code.claude.com)
- Python 3.10 or newer. The date script uses only the standard library.
- `git`
- The GitHub CLI `gh`, logged in (`gh auth login`). The skill uses it only for read-only checks. It prints `gh repo create` for you to run, and never runs it itself.
- Optional: `pdftotext` (package `poppler-utils`) to read long subject PDFs faster. Without it, Claude reads the PDF directly.

For the daily brief (you can skip this part and use only the plan):

- A claude.ai account with access to scheduled routines in Claude Code on the web (https://claude.ai/code/routines).
- GitHub connected to Claude Code on the web: run `/web-setup` once in Claude Code.
- The Claude GitHub App with access to your private study repo, and to your code repo if it is private: https://github.com/apps/claude/installations/new
- The Claude mobile app with notifications turned on, to receive the push.

## Install

### Option 1: clone and link (recommended, easy to update)

```bash
git clone https://github.com/beeguy74/learning-path-skill.git ~/projects/learning-path-skill
mkdir -p ~/.claude/skills
ln -s ~/projects/learning-path-skill/study-coach ~/.claude/skills/study-coach
```

To update later:

```bash
git -C ~/projects/learning-path-skill pull
```

### Option 2: copy

```bash
git clone https://github.com/beeguy74/learning-path-skill.git /tmp/learning-path-skill
mkdir -p ~/.claude/skills
cp -r /tmp/learning-path-skill/study-coach ~/.claude/skills/study-coach
```

To update later, delete `~/.claude/skills/study-coach` and copy it again.

### Check the install

1. Start a new Claude Code session, from any folder.
2. Type `/` and look for `study-coach` in the list.
3. Optional: run the tests.

   ```bash
   cd ~/.claude/skills/study-coach/scripts && python3 -m unittest -v
   ```

   Expected: `OK` with 23 tests.

Skills in `~/.claude/skills/` load in all your projects on this machine. They do not load in cloud sessions, and the routine does not need them: everything it needs is written into its prompt at setup.

## Use

Start Claude Code anywhere and say what you want. For example:

- "New 42 project, break down this subject: ~/projects/cub3d/en.subject.pdf"
- "Make me a study plan for learning Rust ownership, 5 sessions, Mon/Wed/Fri"
- "I'm behind on my study plan"
- "42 defense tomorrow"

You can also type `/study-coach` and then your request.

Set up asks a few questions in one go:

- the subject PDF or the topic;
- your code repo on GitHub, if there is one;
- your level per area;
- hours per session, working weekdays, start date, days off and evaluation date;
- your timezone and push time (default 08:40, Mon–Sat).

It shows each file and command before it acts.

## What it does and does not do on its own

- It never creates GitHub repos. It prints `gh repo create <project>-study --private ...` for you to run.
- It checks that the study repo is private before the first push, because the repo holds the subject PDF.
- It commits and pushes only when you say so.
- It creates, test-runs, updates or turns off the routine only after you say yes to the name, schedule and prompt it shows you.
- It cannot delete a routine. Delete one yourself at https://claude.ai/code/routines.
- The routine's prompt forbids it to edit files, commit or push. On GitHub's paid plans, you can also add a repository ruleset that blocks its `claude/` branches. The skill prints the command for you to run.
- It writes a `CLAUDE.local.md` file into your code repo, kept out of git through `.git/info/exclude`. The file tells coding sessions where the plan is, and to end each session with the day's defense questions. Study files never reach the graded repo.

## What is in this repo

```
study-coach/
  SKILL.md              the three modes and their rules
  references/           templates for each study-repo file and the routine prompt
  scripts/plan_dates.py session dates, plan heading checks, routine schedules
  scripts/test_*.py     tests
docs/
  design.md             why and how it was designed
  plan.md               the build plan
```

The date script also works on its own:

```bash
python3 ~/.claude/skills/study-coach/scripts/plan_dates.py dates --start 2026-12-08 --weekdays mon-sat --sessions 11
python3 ~/.claude/skills/study-coach/scripts/plan_dates.py check path/to/plan.md
python3 ~/.claude/skills/study-coach/scripts/plan_dates.py cron --tz Europe/Paris --time 08:40 --weekdays mon-sat --from 2026-12-08 --to 2026-12-19
```

## Uninstall

```bash
rm ~/.claude/skills/study-coach
```

This removes the link (option 1). For option 2, use `rm -r ~/.claude/skills/study-coach`, which deletes the copy. Also delete any routines it created, at https://claude.ai/code/routines.

## Known limits

- The first real setup is the end-to-end test of the routine part. The planning part is tested by the unit tests and by dry runs.
- The routine schedule uses the `CRON_TZ=<zone>` form, so the push stays at the same local time across daylight-saving changes. If the server rejects that form, the skill falls back to a UTC schedule and warns you about the change dates.
