import re, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "static_art"))
try:
    import numpy as np
    import pinn
except ImportError:
    np = None


class ReadmeTest(unittest.TestCase):
    def test_local_images_exist_and_have_alt_text(self):
        for tag in re.findall(r"<img\b[^>]*>", (ROOT / "README.md").read_text(encoding="utf-8")):
            src = re.search(r'src="([^"]+)"', tag)[1]
            self.assertRegex(tag, r'alt="[^"]+"')
            if not src.startswith("http"):
                self.assertTrue((ROOT / src).is_file(), src)


@unittest.skipIf(np is None, "numpy is only needed to redraw the static figures")
class PinnTest(unittest.TestCase):
    def test_learns_the_deflection_without_solution_data(self):
        _, history = pinn.run(0)
        self.assertLess(history[-1][2], 1e-3)


if __name__ == "__main__":
    unittest.main()
