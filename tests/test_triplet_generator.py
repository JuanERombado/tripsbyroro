import unittest
from pathlib import Path

from roamy_solver.io import load_config, load_problem
from roamy_solver.triplet_generator import generate_triplets_inventory


class TripletGeneratorTests(unittest.TestCase):
    def test_inventory_and_seeded_examples(self):
        config = load_config(Path("configs/roamy/default.json"))
        problem = load_problem(config)
        raw_triplets, pruned_triplets = generate_triplets_inventory(problem)
        self.assertGreaterEqual(len(raw_triplets), len(pruned_triplets))
        self.assertLessEqual(len(pruned_triplets), len(problem.stage2_locations) * config.max_triplets_per_stage2)
        self.assertGreaterEqual(sum(1 for item in raw_triplets if item.seeded_match), 3)


if __name__ == "__main__":
    unittest.main()
