# Charger Uptime Calculator

A small Python CLI that reads station/charger availability reports and prints each station's uptime percentage (rounded down) in ascending station order.

## Files
- `main.py` – CLI entry point and uptime calculation logic.
- `input_1.txt`, `input_2.txt` – sample inputs.
- `input_1_expected_stdout.txt`, `input_2_expected_stdout.txt` – expected outputs for the samples.
- `README.pdf` – PDF copy of the run instructions.

## Requirements
- Python 3.8 or newer.
- No third-party dependencies.

## How to Run
From the repository root:
```bash
python3 main.py <path-to-input-file>
```
Example using the provided sample:
```bash
python3 main.py input_1.txt
```
The program prints station IDs and integer uptime percentages to stdout. On invalid input it prints `ERROR` to stdout and a reason to stderr.

## Quick Verification with Provided Samples
```bash
python3 main.py input_1.txt   # expected: 0 100 / 1 0 / 2 75
python3 main.py input_2.txt   # expected: 0 66 / 1 100
```

## Approach (abridged)
- Parse the `[Stations]` section to map stations to chargers; validate IDs are non-negative and unique.
- Parse `[Charger Availability Reports]` validating time ordering and boolean values; require each referenced charger to exist.
- For each station, collect all up-intervals across its chargers, merge overlaps, and divide total up time by the full window from the earliest start to latest end seen for that station. Gaps count as downtime. Percentages are floored.

## Error Handling Highlights
- Missing section headers, malformed lines, negative IDs, or start times not less than end times cause `ERROR`.
- Reports for unknown chargers or stations with no reports also produce `ERROR`.

## Notes and Assumptions
- Time units are treated as opaque integers; no clock/calendar logic is assumed.
- The uptime window per station is the inclusive span from the earliest start to latest end among that station's chargers.
- Output order is ascending by station ID, as required.
