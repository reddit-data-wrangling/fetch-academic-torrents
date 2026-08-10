#!/usr/bin/env python3
"""Display progress from ``fetch_huggingface_archive.py`` state JSON.

Examples:
    python scripts/monitor_huggingface_fetch.py
    python scripts/monitor_huggingface_fetch.py --watch
    python scripts/monitor_huggingface_fetch.py \
        --state-file /data/reddit/.huggingface-fetch-progress.json --watch
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from fetch_huggingface_archive import (
    DEFAULT_OUTDIR,
    STATE_FILENAME,
    format_bytes,
    format_duration,
)


TERMINAL_STATES = {"complete", "failed", "interrupted"}


def parse_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def render_state(state: dict) -> str:
    summary = state.get("summary", {})
    total_files = int(summary.get("total_files", 0))
    completed_files = int(summary.get("completed_files", 0))
    active_files = int(summary.get("active_files", 0))
    failed_files = int(summary.get("failed_files", 0))
    total_bytes = int(summary.get("total_bytes", 0))
    present_bytes = int(summary.get("present_bytes", 0))
    rate = float(summary.get("rate_bytes_per_second", 0) or 0)
    eta = summary.get("eta_seconds")
    percent = (100 * present_bytes / total_bytes) if total_bytes else 0
    status = str(state.get("status", "unknown"))

    lines = [
        f"Hugging Face archive fetch: {status}",
        (
            f"Files: {completed_files:,}/{total_files:,} complete; "
            f"{active_files:,} active; {failed_files:,} failed"
        ),
        (
            f"Data present: {format_bytes(present_bytes)} / "
            f"{format_bytes(total_bytes)} ({percent:.2f}%)"
        ),
        (
            f"Session rate: {format_bytes(rate)}/s; "
            f"ETA: {format_duration(float(eta)) if eta is not None else 'unknown'}"
        ),
        f"Output: {state.get('output_dir', 'unknown')}",
        f"Updated: {state.get('updated_at', 'unknown')}",
    ]

    updated = parse_timestamp(state.get("updated_at"))
    if updated and status == "running":
        age = (datetime.now(timezone.utc) - updated).total_seconds()
        if age > 30:
            lines.append(f"Warning: state has not updated for {format_duration(age)}")

    active = [row for row in state.get("files", []) if row.get("status") == "downloading"]
    if active:
        lines.append("Active files:")
        for row in active[:8]:
            size = int(row.get("size", 0))
            local = int(row.get("local_bytes", 0))
            item_percent = 100 * local / size if size else 0
            lines.append(
                f"  {row.get('remote_path')} — {format_bytes(local)} / "
                f"{format_bytes(size)} ({item_percent:.1f}%)"
            )

    failed = [row for row in state.get("files", []) if row.get("status") == "failed"]
    if failed:
        lines.append("Failures:")
        for row in failed[:8]:
            lines.append(f"  {row.get('remote_path')}: {row.get('error')}")
    if state.get("error"):
        lines.append(f"Run error: {state['error']}")
    return "\n".join(lines)


def read_state(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8") as stream:
            state = json.load(stream)
    except FileNotFoundError as exc:
        raise RuntimeError(f"progress state does not exist: {path}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"could not read progress state {path}: {exc}") from exc
    if not isinstance(state, dict) or state.get("schema_version") != 1:
        raise RuntimeError(f"unsupported progress state format: {path}")
    return state


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--state-file",
        type=Path,
        default=DEFAULT_OUTDIR / STATE_FILENAME,
    )
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--interval", type=float, default=2)
    args = parser.parse_args(argv)
    if args.interval <= 0 or args.interval > 60:
        parser.error("--interval must be greater than zero and at most 60")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    while True:
        try:
            state = read_state(args.state_file)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 1
        rendered = render_state(state)
        if args.watch and sys.stdout.isatty():
            print("\033[2J\033[H", end="")
        print(rendered, flush=True)
        if not args.watch or state.get("status") in TERMINAL_STATES:
            return 1 if state.get("status") == "failed" else 0
        if not sys.stdout.isatty():
            print()
        time.sleep(args.interval)


if __name__ == "__main__":
    raise SystemExit(main())
