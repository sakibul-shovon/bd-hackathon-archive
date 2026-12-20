import unittest
from sync_contributors import START, END, badge, collect, render

REPO = "sakibul-shovon/bd-hackathon-archive"


class ContributorSyncTest(unittest.TestCase):
    def test_backfill_direct_and_pr_contributors_excluding_bots(self):
        contributors = [
            {"login": "sakibul-shovon", "type": "User"},
            {"login": "DirectAuthor", "type": "User"},
            {"login": "Copilot", "type": "User"},
            {"login": "github-actions[bot]", "type": "Bot"},
            {"login": "dependabot", "type": "User"},
        ]
        pulls = [
            {"number": 1, "merged_at": "2026-08-25", "user": {"login": "hossainrasel1042", "type": "User"}},
            {"number": 2, "merged_at": "2026-10-02", "user": {"login": "saifshahriar", "type": "User"}},
            {"number": 3, "merged_at": "2026-10-02", "user": {"login": "Copilot", "type": "Bot"}},
            {"number": 4, "merged_at": "2026-12-20", "user": {"login": "sakibul-shovon", "type": "User"}},
            {"number": 5, "merged_at": None, "user": {"login": "NotMerged", "type": "User"}},
            {"number": 6, "merged_at": "2026-12-20", "user": {"login": "SAIFSHAHRIAR", "type": "User"}},
        ]
        people = collect(contributors, pulls)
        self.assertEqual(set(people), {"sakibul-shovon", "directauthor", "hossainrasel1042", "saifshahriar"})
        template = badge(0) + "\n## Hall of Fame\n" + START + "\nold text\n" + END + "\nOther content\n"
        output = render(template, REPO, people)
        self.assertIn(badge(4), output)
        self.assertIn("PR #2", output)
        self.assertIn("PR #6", output)
        self.assertNotIn("Copilot", output)
        self.assertNotIn("github-actions", output)
        self.assertNotIn("NotMerged", output)
        self.assertIn("Other content", output)
        self.assertEqual(render(output, REPO, people), output)
        rows = output.split(START)[1].split(END)[0].strip().splitlines()
        self.assertTrue(rows[0].startswith("- [@sakibul-shovon]"))

    def test_no_results_refuses_to_overwrite(self):
        with self.assertRaises(RuntimeError):
            render(badge(1) + "\n" + START + "\nold\n" + END, REPO, {})

    def test_bad_markers_refuse_to_overwrite(self):
        with self.assertRaises(RuntimeError):
            render(badge(1), REPO, {"owner": {"login": "owner", "prs": []}})


if __name__ == "__main__":
    unittest.main()
