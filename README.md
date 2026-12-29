# Urban Impact

How can a city use more electricity without gaining a single resident?

When 100,000 people live in households averaging 2.5 people, they share 40,000 homes. At two people per household, they need 50,000 homes. Each extra home can add a refrigerator and other shared appliances. This small, offline calculator lets you test that mechanism with your own assumptions.

**Scope** — annual household electricity and the greenhouse gas emissions associated with it. All examples are fictional. No account, external data service or Python packages are required.

## Try it

Download the repository using **Code → Download ZIP** and extract it.

- **Browser** — open `index.html`. Edit either column or try a preset. Export the inputs as `comparison.csv` for Python. The results download contains totals for the two cases.
- **Python 3.10+** — in the extracted folder, run the following commands. On Windows, you can use `py` in place of `python`.

```sh
python urban_impact.py scenarios.csv
python urban_impact.py scenarios.csv -o results.csv
python -m unittest -v
```

The first row is the baseline. Each later row is compared with that same baseline. The output includes inputs, totals, changes and four effects. Use a fresh output filename each time to protect your earlier results.

## Worked example

| Scenario | People | People per household | Households | GWh/year | Tonnes CO₂e/year | Change in tonnes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 100,000 | 2.5 | 40,000 | 128 | 32,000 | 0 |
| Smaller households | 100,000 | 2 | 50,000 | 140 | 35,000 | +3,000 |
| Population growth | 110,000 | 2.5 | 44,000 | 140.8 | 35,200 | +3,200 |
| Combined changes | 110,000 | 2 | 55,000 | 137.5 | 24,750 | −7,250 |

For the first two rows, shared consumption is 1,200 kWh per household, personal consumption is 800 kWh per resident and each kWh emits 0.25 kg CO₂e. The extra 10,000 households add 12 million kWh. At that grid factor, this adds 3,000 tonnes CO₂e, a 9.375% increase. Try setting shared consumption to zero in both columns. Does changing household size still matter?

## Bring your own data

Copy `scenarios.csv` and keep its column names. Use UTF-8, comma separators, decimal points and no thousands separators.

| Field | Meaning |
| --- | --- |
| `scenario` | Unique case name, without a leading spreadsheet formula symbol |
| `population` | Residents in the households covered by the estimate, whole number from 1 to 10 billion |
| `people_per_household` | Average residents per occupied household, 1–100, at most the population |
| `shared_kwh_per_household` | Annual electricity use that scales with household count |
| `personal_kwh_per_person` | Additional annual electricity use that scales with resident count |
| `kg_co2e_per_kwh` | Grid emissions per kWh, in kilograms of CO₂ equivalent |

Use non-negative rates. The input limit of ten million per rate is a software guard, not a realistic range. Use figures from the same boundary and reference year. Document the source, units and assumptions for each value. When a dataset only reports total use per household, estimate the shared part before deriving the personal rate. Entering the whole total as shared and adding a personal rate double counts consumption.

## Calculation

1. Estimated households = population ÷ average household size. Keep fractional estimates until display.
2. Annual kWh = households × shared rate + population × personal rate.
3. GWh = kWh ÷ 1,000,000. Tonnes CO₂e = kWh × grid factor ÷ 1,000.
4. Change = scenario emissions − baseline emissions. Relative change is undefined at zero baseline emissions.

To explain the change, replace baseline values in sequence — population, household size, both electricity rates together, then grid factor. Each effect is the difference from the preceding step. The four effects sum to the total change before rounding. Their individual values depend on the order because the inputs interact.

In the combined example, population and household size add 3,200 and 3,300 tonnes. Lower use rates remove 4,125 tonnes and the grid factor removes another 9,625 tonnes. Electricity rises while emissions fall.

## Limits and contributions

This is a scenario exercise. It assumes uniform rates within each case and does not model housing availability, behaviour, age structure, fuel heating, transport, construction or other consumption. It cannot establish causation or predict a city's future footprint.

Issues and pull requests are welcome. For a numerical correction, include a small fictional input, expected result and a test. Keep the Python and browser calculations consistent. Avoid posting personal household records. The project was developed with AI assistance.

Released under the [MIT license](LICENSE).
