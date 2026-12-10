"""Walker delta phasing F in the configuration and the orbit solver."""

import copy
import math
import unittest

import numpy as np

from celestial.config import Config
from celestial.sgp4_solver import SGP4Solver
from test.test_config_activation import valid_config


def _solver(phasing: int) -> SGP4Solver:
    solver = SGP4Solver(planes=4, sats=3, altitude_km=1200, inclination=60.0, phasing=phasing)
    solver.init_sat_array(
        np.zeros(12, dtype=np.dtype([("x", np.int32), ("y", np.int32), ("z", np.int32)]))
    )
    return solver


class WalkerPhasingTest(unittest.TestCase):
    """Catch a phasing that is ignored, misplaced, or breaks old shells."""

    def test_adjacent_planes_are_offset_by_f_times_360_over_t(self) -> None:
        solver = _solver(phasing=1)
        for plane in range(4):
            for node in range(3):
                satrec = solver.sgp4_solvers[plane * 3 + node]
                expected = node * 360.0 / 3 + plane * 1 * 360.0 / 12
                self.assertAlmostEqual(math.degrees(satrec.mo), expected, places=9)

    def test_zero_phasing_keeps_the_previous_orbits(self) -> None:
        solver = _solver(phasing=0)
        self.assertEqual(
            [round(math.degrees(satrec.mo), 9) for satrec in solver.sgp4_solvers],
            [node * 120.0 for _ in range(4) for node in range(3)],
        )

    def test_phasing_must_be_smaller_than_the_plane_count(self) -> None:
        with self.assertRaisesRegex(ValueError, "phasing"):
            SGP4Solver(planes=4, sats=3, altitude_km=1200, inclination=60.0, phasing=4)

    def test_configuration_defaults_and_validates_phasing(self) -> None:
        self.assertEqual(Config(copy.deepcopy(valid_config())).shells[0].phasing, 0)

        text_config = valid_config()
        text_config["shell"][0].update(planes=8, sats=2, phasing=3)
        self.assertEqual(Config(text_config).shells[0].phasing, 3)

        for value in (8, -1):
            text_config = valid_config()
            text_config["shell"][0].update(planes=8, sats=2, phasing=value)
            with self.subTest(phasing=value), self.assertRaises(ValueError):
                Config(text_config)


if __name__ == "__main__":
    unittest.main()
