import unittest
from pathlib import Path

ROOT = Path(__file__).parent.parent


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class SkillFilesTest(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
