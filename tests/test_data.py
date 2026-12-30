import datetime as dt, io, json, sys, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from readme_art import data


def raw(counts, langs=(), stars=(), prs=0, issues=0):
    start = dt.date(2026, 1, 4)
    days = [{"date": str(start + dt.timedelta(i)), "contributionCount": c} for i, c in enumerate(counts)]
    return {
        "contributionsCollection": {
            "contributionCalendar": {
                "totalContributions": sum(counts),
                "weeks": [{"contributionDays": days[i:i + 7]} for i in range(0, len(days), 7)],
            },
            "totalPullRequestContributions": prs,
            "totalIssueContributions": issues,
            "commitContributionsByRepository": [
                {"repository": {"primaryLanguage": {"name": n} if n else None},
                 "contributions": {"totalCount": c}} for n, c in langs],
        },
        "repositories": {"nodes": [{"stargazerCount": s} for s in stars]},
    }


class SummarizeTest(unittest.TestCase):
    def test_keeps_last_52_weeks(self):
        s = data.summarize(raw([9] * 7 + [1] * 7 * 52))
        self.assertEqual((len(s["weeks"]), s["weeks"][0], s["weeks"][-1]), (52, 7, 7))

    def test_week_starts_and_total_match_the_drawn_weeks(self):
        s = data.summarize(raw([9] * 7 + [1] * 7 * 52))
        self.assertEqual((s["week_starts"][0], len(s["week_starts"]), s["total"]), ("2026-01-11", 52, 364))

    def test_streaks(self):
        s = data.summarize(raw([1, 1, 0, 1, 1, 1, 0]))
        self.assertEqual((s["longest_streak"], s["current_streak"]), (3, 3))

    def test_languages(self):
        s = data.summarize(raw([1], [("PowerShell", 9), ("Python", 4), ("JavaScript", 3),
                                     (None, 5), ("Go", 1), ("Rust", 1)]))
        self.assertEqual(s["languages"], [["PowerShell", 9], ["Python", 4], ["JavaScript", 3], ["Other", 7]])

    def test_empty_year(self):
        s = data.summarize(raw([0] * 364))
        self.assertEqual((s["total"], s["longest_streak"], s["current_streak"], s["weekly_mean"], s["languages"]),
                         (0, 0, 0, 0, []))

    def test_counts_stars_prs_issues(self):
        s = data.summarize(raw([52], stars=(2, 3), prs=4, issues=1))
        self.assertEqual((s["stars"], s["prs"], s["issues"], s["weekly_mean"]), (5, 4, 1, 1.0))

    def test_graphql_errors_raise(self):
        body = io.BytesIO(json.dumps({"errors": [{"message": "bad"}]}).encode())
        with mock.patch("urllib.request.urlopen", return_value=body):
            with self.assertRaises(RuntimeError):
                data.fetch("u", "t")


if __name__ == "__main__":
    unittest.main()
