"""Command line interface for offline-only protocol discovery."""

from __future__ import annotations

import argparse
from pathlib import Path

from .core import DiscoveryInputError, DiscoveryOptions, discover, parse_iso_filter


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="navimow-discover")
    result.add_argument("--input", type=Path, default=Path("data/raw-mqtt"))
    result.add_argument("--output", type=Path, default=Path("docs"))
    result.add_argument("--correlation-window-seconds", type=float, default=5.0)
    result.add_argument("--device")
    result.add_argument("--since", type=parse_iso_filter)
    result.add_argument("--until", type=parse_iso_filter)
    result.add_argument("--include-device-ids", action="store_true")
    result.add_argument("--summary", action="store_true")
    return result


def main() -> None:
    args = parser().parse_args()
    try:
        result = discover(
            DiscoveryOptions(
                input_dir=args.input,
                output_dir=args.output,
                correlation_window_seconds=args.correlation_window_seconds,
                device=args.device,
                since=args.since,
                until=args.until,
                include_device_ids=args.include_device_ids,
            )
        )
    except DiscoveryInputError as exc:
        raise SystemExit(f"Discovery fehlgeschlagen: {exc}") from None
    if args.summary:
        print(result.summary())
    else:
        print(f"Discovery abgeschlossen; {result.files} Datei(en) analysiert.")


if __name__ == "__main__":
    main()
