import runpy
import tempfile
import unittest
from pathlib import Path

import h5py
import numpy as np

script = Path(__file__).resolve().parents[1] / "labs/01-pickcube/03_inspect.py"
inspect_file = runpy.run_path(str(script))["inspect_file"]


class TestTrajectory(unittest.TestCase):
    def check(self, n=3, t=2, value=0.0):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic.h5"
            with h5py.File(path, "w") as data:
                g = data.create_group("traj_0")
                g["obs"] = np.full((n, 4), value)
                g["actions"] = np.zeros((t, 2))
            return inspect_file(path)

    def test_valid(self):
        self.assertEqual(self.check(), [("traj_0", (3, 4), (2, 2))])

    def test_missing_terminal_state(self):
        with self.assertRaisesRegex(ValueError, "observations"):
            self.check(n=2)

    def test_empty(self):
        with self.assertRaisesRegex(ValueError, "nonempty"):
            self.check(n=1, t=0)

    def test_nan(self):
        with self.assertRaisesRegex(ValueError, "nonfinite"):
            self.check(value=np.nan)
