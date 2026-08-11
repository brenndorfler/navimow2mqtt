"""CLI for the offline RAW Location CSV exporter."""

from __future__ import annotations

import argparse
from pathlib import Path

from .core import ExportInputError, ExportOptions, export_location_csv, parse_iso_time


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="navimow-export")
    result.add_argument("--input", type=Path, default=Path("data/raw-mqtt"))
    result.add_argument("--output", type=Path, default=Path("exports/location.csv"))
    result.add_argument("--device")
    result.add_argument("--since", type=parse_iso_time)
    result.add_argument("--until", type=parse_iso_time)
    result.add_argument("--delimiter", default=";")
    result.add_argument("--decimal-point", default=".")
    result.add_argument("--include-raw", action="store_true")
    return result


def main() -> None:
    args = parser().parse_args()
    try:
        exported = export_location_csv(
            ExportOptions(
                input_dir=args.input,
                output_file=args.output,
                device=args.device,
                since=args.since,
                until=args.until,
                delimiter=args.delimiter,
                decimal_point=args.decimal_point,
                include_raw=args.include_raw,
            )
        )
    except (ExportInputError, OSError) as exc:
        raise SystemExit(f"CSV-Export fehlgeschlagen: {type(exc).__name__}") from None
    print(exported.summary())


if __name__ == "__main__":
    main()
