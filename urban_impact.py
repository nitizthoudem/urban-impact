"""Estimate annual household electricity and emissions for a set of scenarios."""

import argparse
import csv
import math
import sys
from dataclasses import astuple, dataclass, fields, replace
from pathlib import Path


@dataclass(frozen=True)
class Scenario:
    scenario: str
    population: int
    people_per_household: float
    shared_kwh_per_household: float
    personal_kwh_per_person: float
    kg_co2e_per_kwh: float

    def __post_init__(self):
        if not self.scenario.strip() or self.scenario.strip()[0] in "=+-@":
            raise ValueError("use a non-empty scenario name without a formula prefix")
        if type(self.population) is not int or not 1 <= self.population <= 10**10:
            raise ValueError("population must be a whole number from 1 to 10 billion")
        if not 1 <= self.people_per_household <= min(100, self.population):
            raise ValueError("household size must be 1–100 and cannot exceed population")
        for key in ("shared_kwh_per_household", "personal_kwh_per_person", "kg_co2e_per_kwh"):
            value = getattr(self, key)
            if not math.isfinite(value) or not 0 <= value <= 10**7:
                raise ValueError(f"{key} must be finite and between 0 and 10 million")

    @property
    def households(self):
        return self.population / self.people_per_household

    @property
    def kwh(self):
        return (self.households * self.shared_kwh_per_household
                + self.population * self.personal_kwh_per_person)

    @property
    def tonnes(self):
        return self.kwh * self.kg_co2e_per_kwh / 1000


INPUTS = [field.name for field in fields(Scenario)]
OUTPUTS = ["households", "electricity_gwh", "emissions_t_co2e", "kg_co2e_per_person",
           "change_t_co2e", "population_effect_t", "household_size_effect_t",
           "electricity_use_effect_t", "grid_effect_t"]


def effects(base, case):
    """Replace one group of assumptions at a time. Order matters."""
    resized = replace(base, population=case.population,
                         people_per_household=case.people_per_household)
    # Calculate the first counterfactual directly. The old household size
    # can exceed the new population for very small demonstration cases.
    at_new_population = base.tonnes * case.population / base.population
    at_new_size = resized.tonnes
    at_new_use = replace(case, kg_co2e_per_kwh=base.kg_co2e_per_kwh).tonnes
    return (at_new_population - base.tonnes, at_new_size - at_new_population,
            at_new_use - at_new_size, case.tonnes - at_new_use)


def read_scenarios(stream):
    rows = csv.DictReader(stream, strict=True)
    if sorted(rows.fieldnames or []) != sorted(INPUTS):
        raise ValueError("expected these columns exactly once: " + ", ".join(INPUTS))
    cases = []
    names = set()
    for row in rows:
        try:
            if None in row or None in row.values():
                raise ValueError("wrong number of columns")
            case = Scenario(row["scenario"].strip(), int(row["population"]),
                            *(float(row[key]) for key in INPUTS[2:]))
            if case.scenario in names:
                raise ValueError(f"duplicate scenario: {case.scenario}")
            cases.append(case)
            names.add(case.scenario)
        except ValueError as exc:
            raise ValueError(f"line {rows.line_num}: {exc}") from exc
    if not cases:
        raise ValueError("provide at least one scenario")
    return cases


def report(cases, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(INPUTS + OUTPUTS)
    base = cases[0]
    for case in cases:
        values = (case.households, case.kwh / 1e6, case.tonnes,
                  case.tonnes * 1000 / case.population, case.tonnes - base.tonnes,
                  *effects(base, case))
        writer.writerow([*astuple(case), *(round(x, 8) for x in values)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV file with baseline in the first row")
    parser.add_argument("-o", "--output", type=Path, help="new CSV file (default: stdout)")
    args = parser.parse_args()
    try:
        with args.input.open(encoding="utf-8-sig", newline="") as stream:
            cases = read_scenarios(stream)
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                report(cases, stream)
        else:
            report(cases, sys.stdout)
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
