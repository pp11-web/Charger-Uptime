import sys
from typing import Dict, List, Tuple


class InvalidInput(Exception):
    """Raised when the input file does not meet the expected format."""


def parse_bool(value: str) -> bool:
    lowered = value.strip().lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise InvalidInput(f"Invalid boolean value: {value}")


def parse_input(path: str) -> Tuple[Dict[int, List[int]], Dict[int, List[Tuple[int, int, bool]]]]:
    try:
        with open(path, "r", encoding="ascii") as f:
            lines = [line.strip() for line in f.readlines()]
    except OSError as exc:
        raise InvalidInput(f"Unable to read input file: {exc}") from exc

    idx = 0
    total_lines = len(lines)

    def skip_empty(i: int) -> int:
        while i < total_lines and lines[i] == "":
            i += 1
        return i

    idx = skip_empty(idx)
    if idx >= total_lines or lines[idx] != "[Stations]":
        raise InvalidInput("Missing [Stations] section header")
    idx += 1

    stations: Dict[int, List[int]] = {}
    charger_to_station: Dict[int, int] = {}

    idx = skip_empty(idx)
    while idx < total_lines and lines[idx] != "[Charger Availability Reports]":
        parts = lines[idx].split()
        if len(parts) < 2:
            raise InvalidInput("Station line must contain a station id and at least one charger id")
        try:
            station_id = int(parts[0])
            if station_id < 0:
                raise ValueError
            charger_ids = []
            for raw_charger in parts[1:]:
                charger_id = int(raw_charger)
                if charger_id < 0:
                    raise ValueError
                if charger_id in charger_to_station:
                    raise InvalidInput("Charger id must be unique across stations")
                charger_to_station[charger_id] = station_id
                charger_ids.append(charger_id)
        except ValueError as exc:
            raise InvalidInput("Station or charger id must be a non-negative integer") from exc

        if station_id in stations:
            raise InvalidInput("Duplicate station id encountered")
        stations[station_id] = charger_ids
        idx += 1
        idx = skip_empty(idx)

    if idx >= total_lines or lines[idx] != "[Charger Availability Reports]":
        raise InvalidInput("Missing [Charger Availability Reports] section header")
    idx += 1

    charger_reports: Dict[int, List[Tuple[int, int, bool]]] = {}

    idx = skip_empty(idx)
    while idx < total_lines:
        if lines[idx] == "":
            idx += 1
            continue
        parts = lines[idx].split()
        if len(parts) != 4:
            raise InvalidInput("Availability report must have 4 fields")
        try:
            charger_id = int(parts[0])
            start = int(parts[1])
            end = int(parts[2])
        except ValueError as exc:
            raise InvalidInput("Charger id, start time, and end time must be integers") from exc

        if charger_id < 0 or start < 0 or end < 0:
            raise InvalidInput("Numeric values must be non-negative")
        if start >= end:
            raise InvalidInput("Start time must be less than end time")

        is_up = parse_bool(parts[3])

        if charger_id not in charger_to_station:
            raise InvalidInput("Availability report references unknown charger id")

        charger_reports.setdefault(charger_id, []).append((start, end, is_up))
        idx += 1
        idx = skip_empty(idx)

    if not charger_reports:
        raise InvalidInput("No availability reports found")

    return stations, charger_reports


def merge_intervals(intervals: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])
    merged: List[Tuple[int, int]] = [intervals[0]]

    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end:
            merged[-1] = (last_start, max(last_end, end))
        else:
            merged.append((start, end))
    return merged


def compute_station_uptime(
    station_id: int,
    charger_ids: List[int],
    charger_reports: Dict[int, List[Tuple[int, int, bool]]],
) -> int:
    all_reports: List[Tuple[int, int, bool]] = []
    for cid in charger_ids:
        all_reports.extend(charger_reports.get(cid, []))

    if not all_reports:
        raise InvalidInput(f"No availability reports for station {station_id}")

    min_start = min(report[0] for report in all_reports)
    max_end = max(report[1] for report in all_reports)
    if min_start >= max_end:
        raise InvalidInput(f"Invalid time range for station {station_id}")

    up_intervals = [(start, end) for start, end, is_up in all_reports if is_up]
    merged_up = merge_intervals(up_intervals)

    total_up = sum(end - start for start, end in merged_up)
    total_time = max_end - min_start

    return (total_up * 100) // total_time


def main(argv: List[str]) -> None:
    if len(argv) != 2:
        print("ERROR")
        print("Expected exactly one argument: path to input file", file=sys.stderr)
        sys.exit(1)

    try:
        stations, charger_reports = parse_input(argv[1])
        station_ids = sorted(stations.keys())
        uptimes = []
        for station_id in station_ids:
            uptimes.append((station_id, compute_station_uptime(station_id, stations[station_id], charger_reports)))

        for station_id, uptime in uptimes:
            print(f"{station_id} {uptime}")
    except InvalidInput as exc:
        print("ERROR")
        print(str(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv)
