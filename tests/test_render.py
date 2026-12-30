import contextlib, io, os, sys, tempfile, unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build
from readme_art import data, render

NS = "{http://www.w3.org/2000/svg}"


def stats(**changes):
    base = {"total": 32, "weeks": [0] * 50 + [13, 15], "longest_streak": 2, "current_streak": 0,
            "weekly_mean": 32 / 52, "stars": 0, "prs": 0, "issues": 0,
            "languages": [["Python", 4], ["Other", 2]]}
    return {**base, **changes}


EMPTY = stats(total=0, weeks=[0] * 52, longest_streak=0, weekly_mean=0, languages=[])


def groups(svg, kind):
    return [g for g in ET.fromstring(svg).iter(NS + "g") if g.get("class") == kind]


class RenderTest(unittest.TestCase):
    def test_svgs_parse(self):
        for s in (stats(), EMPTY):
            for svg in (render.hero(), render.equations(), render.skyline(s), render.languages(s), render.stats(s)):
                root = ET.fromstring(svg)
                self.assertIsNotNone(root.find(NS + "title"))
                self.assertIn("viewBox", root.attrib)

    def test_skyline_52_slots(self):
        for s, buildings in ((stats(), 2), (EMPTY, 0)):
            svg = render.skyline(s)
            self.assertEqual(len(groups(svg, "building")), buildings)
            self.assertEqual(len(groups(svg, "building")) + len(groups(svg, "lot")), 52)

    def test_outlier_week(self):
        svg = render.skyline(stats(weeks=[0] * 50 + [1, 500]))
        for rect in ET.fromstring(svg).iter(NS + "rect"):
            self.assertGreaterEqual(float(rect.get("y", 0)), 0)
        small = groups(svg, "building")[0]
        self.assertEqual(small.get("data-commits"), "1")
        self.assertGreaterEqual(float(small.find(NS + "rect").get("height")), 20)

    def test_sparse_year_gets_wide_towers(self):
        width = lambda weeks: float(groups(render.skyline(stats(weeks=weeks)), "building")[0].find(NS + "rect").get("width"))
        self.assertGreaterEqual(width([0] * 48 + [1] * 4), 40)
        self.assertLess(width([1] * 52), 22)

    def test_data_loss_is_a_real_subscript(self):
        self.assertNotIn("ℒ_data", render.equations())
        self.assertIn(">data</tspan>", render.equations())

    def test_count_labels_never_overlap(self):
        for weeks in ([0] * 7 + [53] * 45, [53] * 52, [80 + i for i in range(52)], [1] * 51 + [500]):
            labels = [g.find(NS + "text") for g in groups(render.skyline(stats(weeks=weeks)), "building")]
            spans = sorted((float(t.get("x")), len(t.text) * 11) for t in labels if t is not None)
            for (x1, w1), (x2, w2) in zip(spans, spans[1:]):
                self.assertGreaterEqual(x2 - x1, (w1 + w2) / 2)
            self.assertIn(str(max(weeks)), [t.text for t in labels if t is not None])

    def test_no_languages(self):
        self.assertIn("no data yet", render.languages(EMPTY))

    def test_escapes_names(self):
        svg = render.languages(stats(languages=[["C&<", 3]]))
        ET.fromstring(svg)
        self.assertIn("C&amp;&lt;", svg)

    def test_hidden_zeros(self):
        labels = ("Stars", "Pull requests", "Issues", "Current streak")
        hidden = render.stats(stats())
        shown = render.stats(stats(stars=2, prs=2, issues=2, current_streak=2))
        for label in labels:
            self.assertNotIn(label, hidden)
            self.assertIn(label, shown)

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
