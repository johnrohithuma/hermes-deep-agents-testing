from __future__ import annotations

import argparse
import re
from pathlib import Path


ANSI_PATTERN = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
PROGRESS_PATTERN = re.compile(
    r"^\s*✓\s*\[\d+/\d+\].*$"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract a clean report from raw Hermes terminal output."
    )
    parser.add_argument(
        "input_file",
        type=Path,
        help="Raw Hermes terminal output captured using tee.",
    )
    parser.add_argument(
        "output_file",
        type=Path,
        help="Destination Markdown report.",
    )
    return parser.parse_args()


def remove_ansi(text: str) -> str:
    return ANSI_PATTERN.sub("", text)


def strip_box_characters(line: str) -> str:
    """Remove the outer Hermes box characters without changing report text."""

    line = line.rstrip()

    stripped = line.lstrip()

    if stripped.startswith("│"):
        prefix_length = len(line) - len(stripped)
        line = line[:prefix_length] + stripped[1:]

    if line.rstrip().endswith("│"):
        line = line.rstrip()
        line = line[:-1]

    return line.strip()


def extract_report(raw_text: str) -> str:
    lines = remove_ansi(raw_text).splitlines()

    report_lines: list[str] = []
    inside_report = False

    for line in lines:
        if not inside_report:
            if "⚕ Hermes" in line:
                inside_report = True
            continue

        stripped = line.strip()

        if stripped.startswith("╰"):
            break

        if PROGRESS_PATTERN.match(line):
            continue

        if stripped.startswith("Resume this session with:"):
            break

        if stripped.startswith(
            ("Session:", "Duration:", "Messages:")
        ):
            break

        cleaned = strip_box_characters(line)

        if PROGRESS_PATTERN.match(cleaned):
            continue

        report_lines.append(cleaned)

    while report_lines and not report_lines[0]:
        report_lines.pop(0)

    while report_lines and not report_lines[-1]:
        report_lines.pop()

    if not report_lines:
        raise RuntimeError(
            "No Hermes report was found in the supplied terminal output."
        )

    return "\n".join(report_lines) + "\n"


def main() -> None:
    args = parse_args()

    if not args.input_file.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {args.input_file}"
        )

    raw_text = args.input_file.read_text(
        encoding="utf-8",
        errors="replace",
    )

    clean_report = extract_report(raw_text)

    args.output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.output_file.write_text(
        clean_report,
        encoding="utf-8",
    )

    print(f"Clean Hermes report saved to: {args.output_file}")


if __name__ == "__main__":
    main()