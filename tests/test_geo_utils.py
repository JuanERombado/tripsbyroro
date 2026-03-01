import unittest

from roamy_solver.geo_utils import cross_track_km, haversine_km, is_between_on_segment, midpoint_ratio_error


class GeoUtilsTests(unittest.TestCase):
    def test_haversine_equator_degree(self):
        distance = haversine_km(0.0, 0.0, 0.0, 1.0)
        self.assertAlmostEqual(distance, 111.195, places=1)

    def test_cross_track_zero_on_path(self):
        distance = cross_track_km((0.0, 0.0), (0.0, 10.0), (0.0, 5.0))
        self.assertLess(distance, 0.001)

    def test_segment_bounds_rejects_outside_point(self):
        self.assertFalse(is_between_on_segment((0.0, 0.0), (0.0, 15.0), (0.0, 10.0), 0.2))

    def test_midpoint_ratio_error(self):
        error = midpoint_ratio_error((0.0, 0.0), (0.0, 5.0), (0.0, 10.0))
        self.assertLess(error, 0.001)


if __name__ == "__main__":
    unittest.main()
