import unittest
from pathlib import Path

from roamy_solver.io import load_config, load_problem, read_tsv_rows


class IOTests(unittest.TestCase):
    def test_raw_file_counts(self):
        self.assertEqual(len(read_tsv_rows(Path("memory-bank/parsed/stage1-delfinadap-51.tsv"))), 51)
        self.assertEqual(len(read_tsv_rows(Path("memory-bank/parsed/stage2-delfinadap-locations.tsv"))), 40)
        self.assertEqual(len(read_tsv_rows(Path("memory-bank/analysis/stage1-answer-pairs.tsv"))), 26)

    def test_problem_bundle_default(self):
        config = load_config(Path("configs/roamy/default.json"))
        problem = load_problem(config)
        self.assertEqual(len(problem.stage2_locations), 40)
        self.assertEqual(len(problem.pairs), 26)
        self.assertEqual(problem.metadata["stage2_mode_counts"], {"car": 15, "horse": 9, "plane": 16})
        self.assertGreaterEqual(len(problem.stage1_locations), 35)


if __name__ == "__main__":
    unittest.main()
