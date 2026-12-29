import csv
import io
import unittest
from dataclasses import replace
from pathlib import Path

from urban_impact import INPUTS, Scenario, effects, read_scenarios, report


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.base = Scenario("Base", 100000, 2.5, 1200, 800, 0.25)

    def test_baseline_units(self):
        self.assertEqual(self.base.households, 40000)
        self.assertEqual(self.base.kwh, 128000000)
        self.assertEqual(self.base.tonnes, 32000)

    def test_household_size_only(self):
        other = replace(self.base, people_per_household=2)
        self.assertEqual(effects(self.base, other), (0, 3000, 0, 0))

    def test_no_shared_use(self):
        base = replace(self.base, shared_kwh_per_household=0)
        self.assertEqual(base.kwh, replace(base, people_per_household=1).kwh)

    def test_no_rounding_households(self):
        self.assertEqual(replace(self.base, population=10, people_per_household=3).kwh, 12000)

    def test_zero_carbon(self):
        self.assertEqual(replace(self.base, kg_co2e_per_kwh=0).tonnes, 0)

    def test_invalid_inputs(self):
        for key, value in [("population", 1.5), ("population", 0), ("people_per_household", 0),
                           ("personal_kwh_per_person", -1), ("kg_co2e_per_kwh", float("nan")),
                           ("shared_kwh_per_household", float("inf")), ("scenario", " =2+2")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                replace(self.base, **{key: value})

    def test_bad_csv(self):
        header = ",".join(INPUTS) + "\n"
        for text in ["", header, header + "A,1,1", header + "A,3,2,1,1,0\n" * 2,
                     header + "A,20,2,1,1,1,1", "scenario,population\nA,20"]:
            with self.subTest(csv=text), self.assertRaises(ValueError):
                read_scenarios(io.StringIO(text))

    def test_sample_file(self):
        with Path(__file__).with_name("scenarios.csv").open() as stream:
            cases = read_scenarios(stream)
        out = io.StringIO()
        report(cases, out)
        rows = list(csv.DictReader(io.StringIO(out.getvalue())))
        self.assertEqual([float(r["change_t_co2e"]) for r in rows], [0, 3000, 3200, -7250])
        self.assertEqual(effects(cases[0], cases[3]), (3200, 3300, -4125, -9625))

    def test_effects_add_up(self):
        for n in (1, 200, 200001):
            for size in (1, min(n, 3.2)):
                other = Scenario("Next", n, size, 500, 300, 0.15)
                self.assertAlmostEqual(sum(effects(self.base, other)), other.tonnes - self.base.tonnes)


if __name__ == "__main__":
    unittest.main()
