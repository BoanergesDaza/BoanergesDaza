import contextlib, datetime as dt, io, os, sys, tempfile, unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build
from readme_art import data, render

NS = "{http://www.w3.org/2000/svg}"
STARTS = [str(dt.date(2026, 1, 4) + dt.timedelta(weeks=i)) for i in range(52)]


def stats(**changes):
    base = {"total": 32, "weeks": [0] * 50 + [13, 15], "week_starts": STARTS, "longest_streak": 2,
            "current_streak": 0, "weekly_mean": 32 / 52, "stars": 0, "prs": 0, "issues": 0,
            "languages": [["Python", 4], ["Other", 2]]}
    return {**base, **changes}


EMPTY = stats(total=0, weeks=[0] * 52, longest_streak=0, weekly_mean=0, languages=[])


def groups(svg, kind):
    return [g for g in ET.fromstring(svg).iter(NS + "g") if g.get("class") == kind]


def lit(building):
    return [(r.get("x"), r.get("y")) for r in building.findall(NS + "rect") if r.get("class") == "lit"]


class RenderTest(unittest.TestCase):
    def test_svgs_parse(self):
        for s in (stats(), EMPTY):
            for svg in (render.skyline(s), render.results(s)):
                root = ET.fromstring(svg)
                self.assertIsNotNone(root.find(NS + "title"))
                self.assertEqual(root.get("width"), "600")

    def test_52_slots(self):
        for s, buildings in ((stats(), 2), (EMPTY, 0)):
            svg = render.skyline(s)
            self.assertEqual(len(groups(svg, "building")), buildings)
            self.assertEqual(len(groups(svg, "building")) + len(groups(svg, "lot")), 52)

    def test_one_lit_window_per_contribution(self):
        first, second = groups(render.skyline(stats()), "building")
        self.assertEqual((len(lit(first)), len(lit(second))), (13, 15))

    def test_windows_follow_the_week_not_the_slot(self):
        today = groups(render.skyline(stats(weeks=[0] * 50 + [5, 0])), "building")[0]
        later = groups(render.skyline(stats(weeks=[0] * 49 + [5, 0, 0], week_starts=STARTS[1:] + ["2027-01-03"])),
                       "building")[0]
        def pattern(b):
            body = b.find(NS + "rect")
            return [(round(float(x) - float(body.get("x")), 1), y) for x, y in lit(b)]
        self.assertEqual(pattern(today), pattern(later))

    def test_huge_week_stays_inside_and_says_the_unit(self):
        svg = render.skyline(stats(weeks=[0] * 50 + [1, 500]))
        for rect in ET.fromstring(svg).iter(NS + "rect"):
            self.assertGreaterEqual(float(rect.get("y", 0)), 0)
        small, big = groups(svg, "building")
        self.assertEqual(len(lit(small)), 1)
        self.assertNotIn("= one contribution", svg)
        self.assertRegex(svg, r"One lit window = \d+ contributions")

    def test_count_labels_never_overlap(self):
        for weeks in ([53] * 52, [80 + i for i in range(52)]):
            svg = render.skyline(stats(weeks=weeks))
            rows = {}
            for g in groups(svg, "building"):
                label = g.find(NS + "text")
                if label is not None:
                    rows.setdefault(g.get("data-row"), []).append((float(label.get("x")), len(label.text) * 13))
            for spans in rows.values():
                spans.sort()
                for (x1, w1), (x2, w2) in zip(spans, spans[1:]):
                    self.assertGreaterEqual(x2 - x1, (w1 + w2) / 2)

    def test_no_languages(self):
        self.assertIn("no data yet", render.results(EMPTY))

    def test_language_names_are_escaped_and_shortened(self):
        svg = render.results(stats(languages=[["C&<", 3], ["Microsoft Developer Studio Project", 1]]))
        ET.fromstring(svg)
        self.assertIn("C&amp;&lt;", svg)
        self.assertNotIn(">Microsoft Developer Studio Project<", svg)

    def test_hidden_zeros(self):
        labels = ("stars", "pull requests", "issues", "current streak")
        hidden = render.results(stats())
        shown = render.results(stats(stars=2, prs=2, issues=2, current_streak=2))
        for label in labels:
            self.assertNotIn(label, hidden)
            self.assertIn(label, shown)

    def test_singular_day(self):
        self.assertIn("best streak (day)", render.results(stats(longest_streak=1)))

    def test_failed_fetch_keeps_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = Path(tmp, "assets/readme/skyline.svg")
            old.parent.mkdir(parents=True)
            old.write_text("old")
            with mock.patch.object(data, "fetch", side_effect=RuntimeError("boom")), \
                 mock.patch.dict(os.environ, {"GITHUB_TOKEN": "t", "USERNAME": "u"}):
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertNotEqual(build.main([], Path(tmp)), 0)
            self.assertEqual(old.read_text(), "old")


if __name__ == "__main__":
    unittest.main()
