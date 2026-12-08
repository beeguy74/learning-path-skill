# study-coach skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the personal Claude Code skill `study-coach`: it turns a 42 subject PDF (or a free topic) into a private study repo with a checklist, learning design and day plan, and sets up a daily claude.ai routine that pushes a morning brief. It also re-plans and finishes.

**Architecture:**
- `SKILL.md` holds three modes (set up, re-plan, finish) and the rules.
- Reference templates give each study-repo file and the routine prompt their fixed shape.
- One standard-library Python script does three jobs:
  - computes session dates and headings;
  - validates a plan's headings;
  - turns the local push time into routine schedules: a `CRON_TZ=` form, plus a UTC fallback with daylight-saving dates.

**Tech Stack:** Markdown skill files; Python 3 standard library (`argparse`, `datetime`, `zoneinfo`, `re`, `unittest`, `pathlib`).

**Spec:** `/home/tphung/projects/learning-path-skill/docs/design.md`

**Revision 2 (2026-12-07):** applies the devil's advocate's 21 plan findings (`SCRATCH/da/round1-plan.md`) the 6 follow-ups (`SCRATCH/da/round1b-plan.md`), and the lead-owned findings of rounds 2 and 3. It also uses facts read from the Cloud-1 routine (RemoteTrigger get and get_run_log):
- repos are cloned to `/home/user/<repo>`, and the working directory is the first source;
- the push text was wrapped in `<routine_summary>` tags even though the prompt said "no markdown";
- after the push, a short recap became the run's final message.

## Global Constraints

- **Location:** the skill root is `/home/tphung/projects/learning-path-skill/study-coach/`, inside the git repo `/home/tphung/projects/learning-path-skill`. `~/.claude/skills/study-coach` symlinks to it.
- **Git:** agents never run git, and the tasks have no commit steps. The student commits when they ask.
- **Script:** Python standard library only.
  - `SKILL.md` calls it as `python3 -I <base>/scripts/plan_dates.py ...`, where `<base>` is the "Base directory for this skill" Claude Code shows on load (normally `~/.claude/skills/study-coach`).
  - Tests run from the `scripts/` folder.
- **Plan heading contract:**
  - Exactly `^### Day (\d+) — (Mon|Tue|Wed|Thu|Fri|Sat|Sun) (\d{4}-\d{2}-\d{2})$`: an em dash (U+2014), and the weekday from that fixed list, never from the locale.
  - Any markdown heading whose text starts with `Day` and a number (`^[ \t]*#{1,6}\s*Day\s*\d`, after stripping a leading BOM) is a candidate. A candidate that does not match the contract, or is indented, is an error.
- **Past-day status:** re-plan marks a past day with the first line of its block, `- **Status:** done | partly | skipped`. Never in the heading.
- **Study repo file names:** `subject.pdf` (42 path) or `topic.md` (free topic), plus `checklist.md`, `design.md`, `plan.md` and `evaluation.md`.
- **Pointer file:** `CLAUDE.local.md` goes in the code repo and is listed in the code repo's `.git/info/exclude`. The Claude Code docs confirm it is still supported (DA round 1, Context7 memory page).
  - With no code repo at all (usual for a free topic), the same session rules go into the study repo as `CLAUDE.local.md`, listed in the study repo's `.git/info/exclude`. Study sessions then run in the study repo and still tick `checklist.md`. It is never committed, so the routine's clone does not load it.
  - With a code repo that does not exist locally yet, the pointer step is printed for later.
- **Claude never runs `gh repo create`:** the skill prints it for the student.
- **Commits and pushes** in either repo happen only on the student's word.
- **Routines:** create, test run, update and disable only after the student says yes to the shown name, schedule and prompt. Delete only when asked.
- **Routine preconditions:** before the routine is created, the student confirms two things:
  1. the study repo exists on GitHub, private, with its first push. The printed order is: the first commit; `gh repo create <project>-study --private --source .` without `--push`; Claude's read-only `gh repo view <owner>/<project>-study --json visibility`, which must show `PRIVATE`; then `git push -u origin <branch>` on the student's word;
  2. the Claude GitHub App can see the study repo, and the code repo if it is private (`https://github.com/apps/claude/installations/new`).
- **Routine schedule:**
  - The primary schedule is the `cron_tz` form (`CRON_TZ=<zone> M H * * W`, in local time). The RemoteTrigger API reference in the `/schedule` skill documents it: "5-field cron, in the time zone of its `CRON_TZ=<IANA time zone>` prefix, or in UTC without one", and "Do not convert a cron to UTC". Check the server-parsed next run time in the create response.
  - Only if the create is rejected, use the UTC `cron` form and give the routine prompt the `dst:` dates. `{{DST_DATES}}` is therefore normally `none`.
  - The push weekdays are always the plan's working weekdays.
- **Routine sources:** one or two `git_repository` entries: the study repo, plus the code repo when there is one.
- **Routine output, in this order:**
  1. write the brief as a message (at most 250 words);
  2. call `PushNotification exactly once`: one plain-text line under 200 characters, with no markdown and nothing in angle brackets (the only exception: the silent runs after the end window, which send nothing);
  3. after the tool result, output the brief again, verbatim, as the final message.
- **Routine write guard:** `Bash` can push to `claude/` branches, so the tools alone do not make the routine read-only. The guard is the prompt rule "Never edit files, commit, push or create branches; use Bash only for date, git fetch, git log, git show, ls, cat and grep". `SKILL.md` may also print an optional GitHub ruleset that blocks `claude/*` branches, for the student to apply. Allowed tools: `Bash`, `Read`, `Glob`, `Grep`, `PushNotification`.
- **Code comments** are at most 2 lines.
- **Persisted text** (skill files, templates, generated docs) is plain English, not terse caveman style.
- **Working mode:** the student writes code with the agent. Every session ends with that day's 3 defense questions about the code written that day.
- **Bonus:** graded only if the mandatory part is perfect. Bonus days come after the mandatory checkpoint, and bonus items are the first entries of the cut list.
- **Last cut list item:** "The agent writes the rest alone; each remaining day studies those files for the defense."
- **Acceptance:** the first real setup is the end-to-end test. Its test run must show:
  - both repos cloned (`plan.md` read, and the code repo's `git log` run);
  - the brief before the push;
  - a plain push line under 200 characters;
  - the schedule's parsed run time matching the chosen local time.

## Review Focus

1. **Push time near midnight:** a local time whose UTC conversion lands on another day must shift the cron weekdays both ways. For example, Asia/Tokyo 08:00 Mon–Fri becomes `0 23 * * 0-4`, and America/Los_Angeles 18:00 Mon–Sat becomes `0 2 * * 0,2-6`. The routine computes "today" with `TZ={{TZ}} date +%F`. Pinned in Tasks 1 and 3.
2. **Daylight-saving change inside the plan range:** the `CRON_TZ` form avoids it. For the UTC fallback, report the date and the alternative UTC cron. For example, Europe/Paris 08:40 across 2027-03-28 goes from `40 7 * * 1-6` to `40 6 * * 1-6`. Pinned in Task 1.
3. **Start date or day off on a non-working day:** the plan starts on the next working day, and day-off dates on non-working days change nothing. Pinned in Task 1, with 6 sessions that run past the Sunday day off.
4. **Hand-edited `plan.md` and re-plan numbering:** `check` reports a gap, a duplicate, an em-dash problem (hyphen or en dash), a weekday that does not match its date, a date that is not after the previous one, a heading at the wrong level, and an empty plan. `--first-day` continues the numbering. Pinned in Task 1.
5. **Bonus, no bonus, free topic:**
  - cub3d (has a bonus part) must produce bonus sections, bonus days after the checkpoint, and a cut list that starts with bonus items;
  - Cloud-1 ("It does not include a bonus part") must produce no bonus section;
  - a free topic must have no 42-only parts and no code repo.

  Pinned in Task 4, dry runs A, B and C.

---

### Task 1: Date script

**Files:**
- Create: `study-coach/scripts/plan_dates.py`
- Test: `study-coach/scripts/test_plan_dates.py`

**Interfaces:**
- Produces, used by Task 4's `SKILL.md`:
  - `plan_dates.py dates --start YYYY-MM-DD --weekdays SPEC [--skip YYYY-MM-DD ...] (--sessions N | --end YYYY-MM-DD) [--first-day N]` prints one heading per line. `SPEC` is a range (`mon-sat`), a list (`mon,wed,fri`) or a mix (`mon-wed,fri`).
  - `plan_dates.py check PLAN_MD` prints `OK: N sessions, first YYYY-MM-DD, last YYYY-MM-DD` and exits 0. Otherwise it prints one `ERROR line L: ...` per problem and exits 1.
  - `plan_dates.py cron --tz ZONE --time HH:MM --weekdays SPEC --from YYYY-MM-DD --to YYYY-MM-DD` prints:
    1. `cron_tz: CRON_TZ=ZONE M H * * W` (local time and local weekdays);
    2. `cron: M H * * W` (UTC, on the `--from` date);
    3. one `dst: YYYY-MM-DD -> M H * * W` line per UTC change in the range.
- Python functions (Monday = 0; cron weekday lists ascending, with consecutive numbers collapsed into ranges):
  - `parse_weekdays(spec: str) -> set[int]`, raising `ValueError` on an unknown day. A reversed range wraps through Sunday (`sat-mon` = Sat, Sun, Mon).
  - `session_dates(start: date, weekdays: set[int], skip: set[date], sessions: int | None, end: date | None) -> list[date]`
  - `heading(n: int, d: date) -> str`
  - `check_plan(text: str) -> list[str]`: error messages; an empty list means valid. A plan with no session headings is an error. Error messages contain the words `gap`, `duplicate`, `em dash`, `malformed`, `indent`, `placeholder`, `weekday`, `not after`, `level` and `no session`. A leading UTF-8 BOM is stripped first.
  - `cron_tz(tz: str, local_time: str, weekdays: set[int]) -> str`
  - `cron_utc(tz: str, local_time: str, weekdays: set[int], on: date) -> str`
  - `dst_changes(tz: str, local_time: str, weekdays: set[int], first: date, last: date) -> list[tuple[date, str]]`. Each date is the local date of the first push that uses the new UTC cron; for a push that runs on the UTC day before (Paris 00:30), the change must happen before that push, the evening before in UTC.
  - Zones: IANA names with a `/`, or `UTC`. `localtime`, `Factory` and other names without `/` are rejected.

- [ ] **Step 1: Write the failing tests** in `scripts/test_plan_dates.py` (unittest; insert the script's folder into `sys.path`; `HERE = Path(__file__).parent`):

```python
def test_cloud1_dates(self):
    ds = session_dates(date(2026,11,24), parse_weekdays("mon-sat"), set(), 12, None)
    self.assertEqual(heading(1, ds[0]), "### Day 1 — Tue 2026-11-24")
    self.assertEqual(heading(6, ds[5]), "### Day 6 — Mon 2026-11-30")
    self.assertEqual(heading(12, ds[11]), "### Day 12 — Mon 2026-12-07")

def test_skip_and_end(self):
    ds = session_dates(date(2026,11,24), parse_weekdays("mon-sat"), {date(2026,11,26)}, None, date(2026,11,28))
    self.assertEqual(ds, [date(2026,11,24), date(2026,11,25), date(2026,11,27), date(2026,11,28)])

def test_start_on_day_off_and_skip_on_sunday(self):
    ds = session_dates(date(2026,11,29), parse_weekdays("mon-fri"), {date(2026,12,6)}, 6, None)
    self.assertEqual(ds, [date(2026,11,30), date(2026,12,1), date(2026,12,2),
                          date(2026,12,3), date(2026,12,4), date(2026,12,7)])

def test_weekday_specs(self):
    self.assertEqual(parse_weekdays("mon-wed,fri"), {0,1,2,4})
    self.assertEqual(parse_weekdays("sat-mon"), {5,6,0})
    with self.assertRaises(ValueError): parse_weekdays("funday")

def test_check_plan_valid_and_first_day(self):
    lines = [heading(7+i, d) for i, d in enumerate(session_dates(date(2026,12,1), {0,1,2,3,4,5}, set(), 3, None))]
    self.assertEqual(check_plan("\n\n".join(lines)), [])
    self.assertTrue(lines[0].startswith("### Day 7 — Tue"))

def test_check_plan_errors(self):
    bad = "\n".join(["### Day 1 — Tue 2026-11-24", "### Day 3 — Wed 2026-11-25", "### Day 3 — Thu 2026-11-26",
                     "### Day 4 - Fri 2026-11-27", "### Day 5 — Thu 2026-11-26", "### Day 6 — Mon 2026-11-28"])
    errs = check_plan(bad)
    for word in ["gap", "duplicate", "em dash", "weekday", "not after"]:
        self.assertTrue(any(word in e for e in errs), word)

def test_check_plan_level_en_dash_empty(self):
    self.assertTrue(any("level" in e for e in check_plan("### Day 1 — Tue 2026-11-24\n## Day 2 — Wed 2026-11-25")))
    self.assertTrue(any("em dash" in e for e in check_plan("### Day 1 – Tue 2026-11-24")))
    self.assertTrue(any("no session" in e for e in check_plan("# Plan\n\nnothing here")))
    self.assertTrue(any("malformed" in e for e in check_plan("### Day 1 — Tue 2026-11-24 (skipped)")))
    self.assertEqual(check_plan("\ufeff### Day 1 — Tue 2026-11-24"), [])
    self.assertTrue(any("indent" in e for e in check_plan("  ### Day 1 — Tue 2026-11-24")))
    self.assertTrue(any("placeholder" in e for e in check_plan("### Day 1 — Tue 2026-11-24\n### Day N — Dow YYYY-MM-DD")))
    self.assertTrue(any("placeholder" in e for e in check_plan("### Day 1 — Tue 2026-11-24\n### {{SESSION_HEADING}}")))

def test_cron_tz_form(self):
    self.assertEqual(cron_tz("Europe/Paris", "08:40", parse_weekdays("mon-sat")), "CRON_TZ=Europe/Paris 40 8 * * 1-6")

def test_cron_paris_winter_and_dst(self):
    wd = parse_weekdays("mon-sat")
    self.assertEqual(cron_utc("Europe/Paris", "08:40", wd, date(2026,11,24)), "40 7 * * 1-6")
    self.assertEqual(dst_changes("Europe/Paris", "08:40", wd, date(2027,3,20), date(2027,4,5)),
                     [(date(2027,3,28), "40 6 * * 1-6")])

def test_cron_crosses_midnight_back(self):
    self.assertEqual(cron_utc("Asia/Tokyo", "08:00", parse_weekdays("mon-fri"), date(2026,12,7)), "0 23 * * 0-4")

def test_cron_crosses_midnight_forward(self):
    self.assertEqual(cron_utc("America/Los_Angeles", "18:00", parse_weekdays("mon-sat"), date(2026,12,7)), "0 2 * * 0,2-6")

def test_cron_weekday_list_format(self):
    self.assertEqual(cron_utc("UTC", "09:00", parse_weekdays("mon,wed,fri"), date(2026,12,7)), "0 9 * * 1,3,5")

def test_comment_runs_at_most_two_lines(self):
    for name in ["plan_dates.py", "test_plan_dates.py", "test_skill_files.py"]:
        path = HERE / name
        if not path.exists() and name == "test_skill_files.py":
            continue
        lines = path.read_text().splitlines()
        if lines and lines[0].startswith("#!"):
            lines = lines[1:]
        run = 0
        for line in lines:
            run = run + 1 if line.strip().startswith("#") else 0
            self.assertLessEqual(run, 2, name)
```

- [ ] **Step 2: Run the tests and see them fail**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_plan_dates -v`
Expected: `ModuleNotFoundError: No module named 'plan_dates'`

- [ ] **Step 3: Implement `scripts/plan_dates.py`** with the functions and subcommands from Interfaces.
  - **Cron weekdays:** shift Python weekdays by the UTC day offset `(wd + shift) % 7`, then convert to cron with `(wd + 1) % 7` (Sun = 0). Print the list in ascending order, collapsing consecutive numbers into ranges.
  - **`dst_changes`:** walk every calendar day from `first` to `last`, compute that day's UTC cron, and record each day where it differs from the previous day.
  - **`check_plan`:**
    - strip a leading BOM, then find the candidates with `^[ \t]*#{1,6}\s*Day\s*\d`;
    - report a candidate with leading whitespace as "indented heading: session headings start at column 1";
    - report a heading matching `^#{1,6}\s*(Day\s+N\b|\{\{)` as "template placeholder heading left in the plan";
    - report a candidate that is not `###` as "wrong heading level", one without U+2014 as "em dash expected", and any other candidate that does not match the contract regex as "malformed heading";
    - valid = matches the contract regex with a real date. A weekday that does not match the date is reported, and the line still takes part in the next checks;
    - for valid headings, compare the number with the previous valid number (gap or duplicate), and the date with the previous valid date ("not after").
  - **Errors:** a start after the end, or neither `--sessions` nor `--end`, exits with code 2 and an argparse error.

- [ ] **Step 4: Run the tests and see them pass**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_plan_dates -v`
Expected: `OK`, 13 tests.

- [ ] **Step 5: Check the CLI against real and known values**

Run: `python3 -I /home/tphung/projects/learning-path-skill/study-coach/scripts/plan_dates.py check /home/tphung/projects/cloud-k3s/docs/12-day-plan.md`
Expected: `OK: 12 sessions, first 2026-11-24, last 2026-12-07`

Run: `python3 -I /home/tphung/projects/learning-path-skill/study-coach/scripts/plan_dates.py cron --tz Europe/Paris --time 08:40 --weekdays mon-sat --from 2027-03-20 --to 2027-04-05`
Expected, three lines: `cron_tz: CRON_TZ=Europe/Paris 40 8 * * 1-6`, `cron: 40 7 * * 1-6`, `dst: 2027-03-28 -> 40 6 * * 1-6`.

---

### Task 2: Study-repo templates and reference notes

**Files:**
- Create:
  - `study-coach/references/checklist-template.md`
  - `study-coach/references/design-template.md`
  - `study-coach/references/plan-template.md`
  - `study-coach/references/evaluation-template.md`
  - `study-coach/references/claude-local-template.md`
  - `study-coach/references/42-notes.md`
  - `study-coach/references/free-topic.md`
- Test: `study-coach/scripts/test_skill_files.py`

**Interfaces:**
- Consumes: the heading contract and the past-day status line from the Global Constraints.
- Produces, used by Task 4: templates with `{{UPPER_SNAKE}}` placeholders. Placeholders used across files: `{{PROJECT}}`, `{{STUDY_REPO_URL}}`, `{{CODE_REPO_URL}}`, `{{STUDY_REPO_PATH}}`, `{{TZ}}`.

- [ ] **Step 1: Write the failing tests** in `scripts/test_skill_files.py`. The helper `read(rel)` reads a path relative to the skill root, `Path(__file__).parent.parent`.

```python
def test_plan_template_sections(self):
    t = read("references/plan-template.md")
    for s in ["## Assumptions", "## How a session runs", "## Decisions fixed now",
              "## Front-loaded blockers", "## Checkpoint", "## Bonus days", "## Cut list", "## Never cut",
              "## Top risks", "**Goal:**", "**Learn:**", "**Build:**", "**Done when:**",
              "**Checklist items covered:**", "**Defense questions:**", "**Time split:**",
              "- **Status:** done | partly | skipped", "### Day N — Dow YYYY-MM-DD",
              "The agent writes the rest alone"]:
        self.assertIn(s, t)
    self.assertLess(t.index("## Checkpoint"), t.index("## Bonus days"))

def test_checklist_template_has_verify_and_bonus_rule(self):
    t = read("references/checklist-template.md")
    for s in ["Verify:", "## Mandatory", "## Bonus", "only if the mandatory part is perfect"]:
        self.assertIn(s, t)

def test_design_template_sections(self):
    t = read("references/design-template.md")
    for s in ["## Learner profile", "## Goals", "## Non-goals", "## Anti-goals", "## Decisions", "## Module outline"]:
        self.assertIn(s, t)

def test_evaluation_template(self):
    t = read("references/evaluation-template.md").lower()
    for s in ["fresh clone", "verify", "cleanup"]:
        self.assertIn(s, t)

def test_claude_local_template_session_rules(self):
    t = read("references/claude-local-template.md")
    for s in ["{{STUDY_REPO_PATH}}", "plan.md", "checklist.md", "defense questions", "student's word"]:
        self.assertIn(s, t)

def test_42_notes_topics(self):
    t = read("references/42-notes.md")
    for s in ["Bonus", "AI chapter", "AI-generated", "vogsphere", "peer", "git archive"]:
        self.assertIn(s, t)

def test_free_topic_differences(self):
    t = read("references/free-topic.md").lower()
    for s in ["self-check", "done criteria", "topic.md", "no code repo"]:
        self.assertIn(s, t)
```

- [ ] **Step 2: Run the tests and see them fail**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_skill_files -v`
Expected: `FAILED (errors=7)`, each one a `FileNotFoundError` for a missing reference file.

- [ ] **Step 3: Write the seven reference files.** Take the structure from the Cloud-1 artifacts named in the spec's "Intent and why", the content rules from the spec's Design sections, and the content of `42-notes.md` from the spec section "42 notes".
  - **`plan-template.md`:**
    - a session-flow table matching the working mode: Learn before Build; the session ends with the 3 defense questions and an AI-usage line;
    - `## Checkpoint` sections, written that way: the routine looks for headings starting with `## Checkpoint`;
    - `## Bonus days` after the mandatory checkpoint, with a note to delete it when the subject has no bonus;
    - the definition of the past-day status line.
  - **`free-topic.md`:**
    - what to drop: the bonus, vogsphere and AI-chapter parts;
    - what to rename: defense questions become self-check questions, and the evaluation becomes "done criteria";
    - that there is usually no code repo.

- [ ] **Step 4: Run the tests and see them pass**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_skill_files -v`
Expected: `OK`, 7 tests.

---

### Task 3: Routine prompt template

**Files:**
- Create: `study-coach/references/routine-prompt.md`
- Modify: `study-coach/scripts/test_skill_files.py` (add 2 tests)

**Interfaces:**
- Consumes: the heading contract, the status line, the file names, and the routine rules from the Global Constraints.
- Produces, used by Task 4: `routine-prompt.md` with two parts:
  1. `## Prompt`: the instructions. Placeholders:
     - `{{PROJECT}}`, `{{TZ}}`;
     - `{{STUDY_REPO_NAME}}`, and `{{CODE_REPO_NAME}}` (`none` when there is no code repo);
     - `{{DST_DATES}}` (`none` when the `CRON_TZ` form is used or the plan crosses no change).
  2. `## Trigger body`: a JSON skeleton for RemoteTrigger `create`, with the fields:
     - `name`, `cron_expression`, `enabled`;
     - `job_config.ccr.environment_id`, `session_context.model`, `session_context.allowed_tools`;
     - `session_context.sources`: one or two `git_repository` entries;
     - `events[0].data.message.content`.

     It contains no real environment ID (the test rejects any `env_01...` value). It notes that the environment ID comes from an existing trigger (RemoteTrigger `list` or `get`), or from the student.

- [ ] **Step 1: Write the failing tests** (append to `scripts/test_skill_files.py`):

```python
def test_routine_prompt_rules(self):
    t = read("references/routine-prompt.md")
    p = t.split("## Trigger body")[0]
    for s in ["{{PROJECT}}", "{{TZ}}", "{{STUDY_REPO_NAME}}", "{{CODE_REPO_NAME}}", "{{DST_DATES}}",
              "TZ={{TZ}} date +%F", "/home/user/", "### Day N — Dow YYYY-MM-DD", "## Checkpoint", "checklist.md",
              "- **Status:**", "Never edit files, commit, push or create branches", "plain text", "angle brackets",
              "plan starts on", "1 to 3 calendar days after the last heading", "finish mode", "no code repo", "read-only"]:
        self.assertIn(s, p)
    self.assertLess(p.index("Write the brief as a message"), p.index("PushNotification exactly once"))
    self.assertLess(p.index("PushNotification exactly once"), p.index("output the brief again, verbatim"))
    self.assertNotIn("<routine_summary>", t)
    self.assertNotIn("{{LAST_DATE}}", t)

def test_routine_trigger_body_fields(self):
    t = read("references/routine-prompt.md").split("## Trigger body")[1]
    for s in ["cron_expression", "environment_id", "git_repository", "allowed_tools", "PushNotification", "one or two"]:
        self.assertIn(s, t)
    self.assertNotRegex(t, r"env_01[A-Za-z0-9]{20,}")
```

- [ ] **Step 2: Run the tests and see them fail**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_skill_files -v`
Expected: `FAILED (errors=2)`, `FileNotFoundError` on `references/routine-prompt.md`. The 7 Task 2 tests still pass.

- [ ] **Step 3: Write `references/routine-prompt.md`.** Start from the Cloud-1 prompt summarized in the spec's "Routine" section, and apply every change listed there and in the Global Constraints:
  - **Repos:** the study repo is `/home/user/{{STUDY_REPO_NAME}}` and the code repo is `/home/user/{{CODE_REPO_NAME}}`. If a path is missing, find the folder under `/home/user/` whose `git remote get-url origin` ends with that name. With `{{CODE_REPO_NAME}}` = `none`, use the "no code repo" branch: judge from checklist ticks only.
  - **Today:** `TZ={{TZ}} date +%F`. The session list comes from the `### Day` headings of `plan.md`, and the end date is the last heading.
  - **Edge days:**
    - before the first heading, push "plan starts on <date>";
    - on Day 1, skip yesterday's status and the warm-up;
    - on a non-session day, push "no session today";
    - after the last heading, push "run study-coach finish mode" only when today is 1 to 3 calendar days after the last heading; later runs end without a push (Mon–Sat ending Sat gives Mon and Tue; Mon/Wed/Fri ending Fri gives Mon only);
    - a previous day with `- **Status:** skipped` has no commits to judge.
  - **Daylight saving:** if `{{DST_DATES}}` is not `none`, and today is the last session before one of those dates, the brief adds the line "run study-coach to move the push time".
  - **Output order and write guard:** exactly as in the Global Constraints, with the phrases the test checks.
  - **Replies in the session:** read-only. Check the warm-up answers honestly, explain with the plan's doc links, no code changes.

- [ ] **Step 4: Run the tests and see them pass**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_skill_files -v`
Expected: `OK`, 9 tests.

---

### Task 4: SKILL.md and dry runs

**Files:**
- Create: `study-coach/SKILL.md`
- Modify: `study-coach/scripts/test_skill_files.py` (add 1 test)

**Interfaces:**
- Consumes: everything from Tasks 1–3.
- Produces: the installed skill.
  - Frontmatter `name: study-coach`.
  - A `description` that triggers on phrases such as "break down this subject", "new 42 project", "study plan", "learning plan for <topic>", "I'm behind", "re-plan", "plan finished", "evaluation tomorrow".

- [ ] **Step 1: Write the failing test** (append):

```python
def test_skill_md_modes_and_rules(self):
    t = read("SKILL.md")
    self.assertTrue(t.startswith("---\nname: study-coach\ndescription: "))
    for s in ["## Mode 1: Set up", "## Mode 2: Re-plan", "## Mode 3: Finish",
              "python3 -I", "scripts/plan_dates.py dates", "scripts/plan_dates.py check", "scripts/plan_dates.py cron",
              "gh repo create", "--private", "--json visibility", "github.com/apps/claude",
              ".git/info/exclude", "git archive", "CRON_TZ", "- **Status:**", "enabled", "RemoteTrigger"]:
        self.assertIn(s, t)
    for ref in ["checklist-template.md", "design-template.md", "plan-template.md", "evaluation-template.md",
                "claude-local-template.md", "routine-prompt.md", "42-notes.md", "free-topic.md"]:
        self.assertIn(ref, t)
```

- [ ] **Step 2: Run the test and see it fail**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest test_skill_files -v`
Expected: `FAILED (errors=1)`, `FileNotFoundError` on `SKILL.md`.

- [ ] **Step 3: Write `SKILL.md`** following the spec's Mode 1, 2 and 3 steps, the Working mode and the Global Constraints.
  - **Set up:**
    - runs `plan_dates.py dates` before writing the plan, and `plan_dates.py check` after writing it;
    - runs `plan_dates.py cron` with the same `--weekdays` as `dates`, before showing the schedule;
    - checks the routine preconditions before creating the routine;
    - uses the `cron_tz` form, falling back to the UTC form plus `{{DST_DATES}}` only if the create is rejected. For each `dst:` date D, the wording is "update before the push of D", never "on D";
    - after the test run, reads the run log and checks it against the Acceptance items.
  - **Re-plan:**
    - marks past days with the status line;
    - continues the numbering with `--first-day`;
    - runs `check`;
    - if the working weekdays changed, shows and (after a yes) applies a RemoteTrigger update of the cron.
  - **Finish:** the open items, `evaluation.md`, the `git archive` hand-off, then a RemoteTrigger update with `enabled: false` after a yes.
  - **Outward actions:** every one (repo creation, commit, push, routine create, test run, update, disable) is shown first, and done or printed only after the student's yes.
  - **Size:** keep `SKILL.md` under 500 lines, with the details in the references.

- [ ] **Step 4: Run all tests and see them pass**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest -v`
Expected: `OK`, 23 tests (13 + 7 + 2 + 1).

- [ ] **Step 5: Dry runs.** Use one fresh general-purpose subagent per run. Each run X gets `SCRATCH/dry-runs/X/`, holding:
  - `study/`: the study repo;
  - `code-repo/`: a fake code repo with `code-repo/.git/info/exclude`, created with `mkdir -p` and `touch`, not git. C gets no `code-repo/` folder.

  D and E start from `cp -r` copies of A's finished folder. Their instructions add: "Your study repo is SCRATCH/dry-runs/X/study and your code repo is SCRATCH/dry-runs/X/code-repo; ignore any path into dry-runs/A." 

  Every instruction includes: "Follow /home/tphung/projects/learning-path-skill/study-coach/SKILL.md. Write only inside SCRATCH/dry-runs/X/. Read the subject PDF, but never write next to it. Do not run git, gh or RemoteTrigger at all, even read-only ones: print them and continue as if the student said yes. Treat the code repo as having no commits, unless the scenario gives a commit list."

  - **A, 42 subject with a bonus part:**
    - Inputs: `/home/tphung/projects/cub3d/en.subject.pdf`; study repo `cub3d-study`; code repo `beeguy74/cub3d` (local: `code-repo/`); assume today is Mon 2026-12-07; start Tue 2026-12-08; Mon–Sat; 2 h; evaluation Sat 2026-12-19; Europe/Paris; 08:40.
    - Expect:
      - `checklist.md` with `## Mandatory` and `## Bonus` sections and the bonus rule;
      - `plan.md` with 11 sessions, Day 1 Tue 2026-12-08 to Day 11 Sat 2026-12-19, that passes `check`;
      - bonus days after the checkpoint;
      - a cut list that starts with bonus items and ends with "The agent writes the rest alone";
      - a filled routine prompt with no `{{` left and two sources;
      - schedule lines `CRON_TZ=Europe/Paris 40 8 * * 1-6`, with fallback `40 7 * * 1-6`;
      - printed, in this order: the first commit, `gh repo create cub3d-study --private --source .` without `--push`, the visibility check, `git push -u origin <branch>`, and the GitHub App precondition;
      - `code-repo/CLAUDE.local.md`, and `CLAUDE.local.md` in `code-repo/.git/info/exclude`.
  - **B, 42 subject without a bonus part:** `/home/tphung/projects/cloud-k3s/cloud.en.subject.pdf`, study repo `cloud1-study`, the other inputs as in A. Expect no bonus section or bonus days anywhere.
  - **C, free topic:**
    - Inputs: "learn Rust ownership"; done = "I can explain the borrowing rules and fix borrow-checker errors in a 200-line program without help"; no code repo; assume today is Tue 2026-12-08; start Wed 2026-12-09; Mon/Wed/Fri; 5 sessions; 1.5 h; Europe/Paris; 08:40.
    - Expect:
      - `topic.md` instead of `subject.pdf`;
      - headings Wed 2026-12-09, Fri 2026-12-11, Mon 2026-12-14, Wed 2026-12-16, Fri 2026-12-18;
      - schedule weekdays `1,3,5` (`CRON_TZ=Europe/Paris 40 8 * * 1,3,5`);
      - self-check questions;
      - no bonus, vogsphere or AI-chapter text;
      - a routine with one source and `{{CODE_REPO_NAME}}` = `none`;
      - `study/CLAUDE.local.md` with the session rules, and `CLAUDE.local.md` in `study/.git/info/exclude` (create `study/.git/info/` with `mkdir -p`, not git).
  - **D, re-plan on a copy of A:**
    - Inputs: "Assume today is Mon 2026-12-14, before the session. Only Days 1–2 are done; Days 3–5 were skipped."
    - Expect:
      - the Day 1–5 heading lines byte-identical to A's, with status lines (done, done, skipped, skipped, skipped);
      - new headings Day 6 Mon 2026-12-14 to Day 11 Sat 2026-12-19, the output of `dates --start 2026-12-14 --weekdays mon-sat --end 2026-12-19 --first-day 6`;
      - `check` passes;
      - cuts applied in cut-list order, bonus first;
      - no routine update, because the weekdays are unchanged.
  - **E, finish on a copy of A:**
    - Inputs: "Assume today is Fri 2026-12-18. Everything up to Day 9 is done, the rest is open."
    - Expect:
      - Day 1–9 items ticked in `checklist.md`, and the open items listed;
      - `evaluation.md`;
      - a printed `git archive`-based vogsphere hand-off;
      - a printed RemoteTrigger update with `enabled: false`.

  For each run, compare the output with its expectations. Fix `SKILL.md` or the templates for every miss, and rerun that scenario until it passes.

- [ ] **Step 6: Final check**

Run: `cd /home/tphung/projects/learning-path-skill/study-coach/scripts && python3 -m unittest -v && ls ../references`
Expected: `OK` with 23 tests, and the eight reference files (seven from Task 2, plus `routine-prompt.md`).

---

## Team and ownership

Executed with the build-team method: a lead, two builders and one devil's advocate (DA). There is no fixer: each builder applies the FIX TASKs for its own files. No file has two owners. Agents never run git.

Paths below are relative to `/home/tphung/projects/learning-path-skill/`. `SCRATCH` is `/tmp/claude-1000/-home-tphung-projects-cloud-k3s/1dca1ec4-e50e-4bd3-8f83-36b8dd4ad764/scratchpad`.

| Owner | Files | Tasks |
|---|---|---|
| lead | `docs/design.md`, `docs/plan.md`, `.gitignore` | plan, routing, verification |
| builder-script | `study-coach/scripts/plan_dates.py`, `study-coach/scripts/test_plan_dates.py` | Task 1 |
| builder-docs | `study-coach/SKILL.md`; `study-coach/references/` files `checklist-template.md`, `design-template.md`, `plan-template.md`, `evaluation-template.md`, `claude-local-template.md`, `42-notes.md`, `free-topic.md`, `routine-prompt.md`; `study-coach/scripts/test_skill_files.py`; dry-run folders `SCRATCH/dry-runs/*` | Tasks 2–4 |
| da | `SCRATCH/da/*.md` (its reports only) | plan review, result review |

**Order:** Task 1 and Tasks 2–3 run in parallel. Task 4 starts when Task 1 is approved, because the dry runs use `plan_dates.py`.

`test_plan_dates.py`'s comment test skips `test_skill_files.py` while that file does not exist yet. The lead's final run covers all three Python files.

**Routing:**
- A comment-test failure that names `test_skill_files.py` goes to builder-docs.
- A dry-run miss caused by `plan_dates.py` (a flag or an output format) goes to builder-script, through the lead.
- A dry-run miss caused by `SKILL.md` or a template goes to builder-docs.
