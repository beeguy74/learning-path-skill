# CLAUDE.local.md template

study-coach set up (Mode 1) uses this file to write `CLAUDE.local.md`, the session rules for the student's daily work sessions.
Claude Code loads `CLAUDE.local.md` in every session started in the folder that holds it. The file is never committed.

## How to use this template

Pick the placement first:

- **Code repo placement** (42 path, and any topic with a code repo): write `<code repo>/CLAUDE.local.md`. Work sessions run in the code repo and read the study repo from outside.
- **Study repo placement** (no code repo at all, usual for a free topic): write `<study repo>/CLAUDE.local.md`. Study sessions run in the study repo itself.
- **The code repo exists but not locally yet:** write nothing now, and print this step for the student to do later.

Then:

- Copy everything below the `TEMPLATE START` line, replace every `{{UPPER_SNAKE}}` placeholder, and delete every `<!-- guide: ... -->` comment.
- Add the line `CLAUDE.local.md` to the `.git/info/exclude` of the repo that holds the file. Create the file if it is missing.
  - The file is then never committed: it never reaches vogsphere, and the routine's clone of the study repo never loads it.
  - Do not use `.gitignore` for this: `.gitignore` is committed.
  - Study repo placement: the exclude line must exist before the first `git add` in the study repo.
- `{{STUDY_REPO_PATH}}` is the absolute local path of the study repo, for example `/home/<user>/projects/{{PROJECT}}-study`.
- **Code repo placement only:** the session must read `plan.md` and edit `checklist.md` outside its project folder. Give it access in one of two ways:
  - start each session with `claude --add-dir {{STUDY_REPO_PATH}}` (or type `/add-dir {{STUDY_REPO_PATH}}` in a running session);
  - or add the path to `permissions.additionalDirectories` in the code repo's `.claude/settings.local.json`, for example `{"permissions": {"additionalDirectories": ["{{STUDY_REPO_PATH}}"]}}`. When you write that file yourself, also add `.claude/settings.local.json` to the code repo's `.git/info/exclude`: Claude Code keeps it out of git only when it creates the file itself.
- **Free topic:** write "self-check questions" instead of "defense questions", and drop the README AI-usage step.

<!-- TEMPLATE START -->
# {{PROJECT}}: study session rules

This file is local only: it is listed in `.git/info/exclude`. Never commit it.
<!-- guide: code repo placement only, add: "Never copy study files into this repo." -->

## Where things are

- Study repo: `{{STUDY_REPO_PATH}}` ({{STUDY_REPO_URL}}, private).
- Day plan: `{{STUDY_REPO_PATH}}/plan.md`. Each session starts with a heading `### Day N — Dow YYYY-MM-DD`.
- Requirements: `{{STUDY_REPO_PATH}}/checklist.md`, with item IDs `M1`, `M2`, ...
<!-- guide: with a bonus part, add "and B1, B2, ... for the bonus" to the line above. -->
- Learning design: `{{STUDY_REPO_PATH}}/design.md`.
- Code repo: {{CODE_REPO_URL}}. Timezone: {{TZ}}.
<!-- guide: code repo placement: add "Start sessions here with claude --add-dir {{STUDY_REPO_PATH}}, so the study repo is readable and editable." Study repo placement: delete the code repo line and keep only the timezone. -->

## Start of a session

1. Get today's date with `TZ={{TZ}} date +%F`.
2. Read today's block in `plan.md`: the `### Day` heading with today's date. If there is none, say so, and ask the student what they want to work on.
3. If the student has not answered yesterday's defense questions from the morning brief yet, ask them first, and check the answers honestly.
4. State today's Goal, Done when and Time split in three short lines.

## During the session

- Learn comes before Build: go through today's Learn links first, and explain with them.
- The student writes the code together with you. The student drives and decides.
- Explain every line you write before the student keeps it. Code the student cannot explain stays out of the repo.
- Stay inside today's block. If the student is far behind, suggest a re-plan with the study-coach skill.

## End of a session

1. Ask today's 3 defense questions from the block, about the work done today. Check the answers honestly, and explain what was missing.
2. Ask which checklist items are finished. Tick them in `{{STUDY_REPO_PATH}}/checklist.md` only after the student confirms each one.
3. Remind the student to add one line to the AI-usage notes in `README.md`: what the agent wrote or suggested today.
4. Commit and push the study repo, and the code repo when there is one, only on the student's word. Show the diff and the commands first.
