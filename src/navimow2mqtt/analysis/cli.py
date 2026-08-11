"""CLI for deterministic offline MQTT observation analysis."""

from __future__ import annotations

import argparse
from pathlib import Path

from navimow2mqtt.recording.raw import DEFAULT_RAW_MQTT_DIR

from .analyzer import AnalysisInputError, analyze_directory


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="navimow-analyze")
    result.add_argument("--input", type=Path, default=DEFAULT_RAW_MQTT_DIR)
    result.add_argument("--docs-dir", type=Path, default=Path("docs"))
    return result


def main() -> None:
    args = parser().parse_args()
    try:
        result = analyze_directory(args.input, args.docs_dir)
    except (AnalysisInputError, OSError) as exc:
        raise SystemExit(f"Analyse fehlgeschlagen: {type(exc).__name__}") from None
    print(f"Analyse abgeschlossen; {result.files} Datei(en) ausgewertet.")


if __name__ == "__main__":
    main()
