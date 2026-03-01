import unittest
from pathlib import Path

from roamy_solver.normalize import candidate_lookup_keys, canonicalize_location_name, normalize_location_name, read_alias_map


class NormalizeTests(unittest.TestCase):
    def test_ascii_fold_normalization(self):
        self.assertEqual(normalize_location_name("L'Ascensi\u00f3n"), "LASCENSION")

    def test_alias_resolution(self):
        aliases = read_alias_map(Path("data/solver/location_aliases.tsv"))
        self.assertEqual(canonicalize_location_name("Toad Suck, AR", aliases), "TOADSUCKAR")

    def test_candidate_keys_include_first_segment(self):
        keys = candidate_lookup_keys("Accra, Ghana")
        self.assertIn("ACCRA", keys)


if __name__ == "__main__":
    unittest.main()
