"""Acquire the approved tabletop, TBBT, and Wikipedia panels safely.

The three collections share one globally smallest-first API queue. A target is
skipped only when both raw captures exist and both record kinds are present in
its configured MongoDB destination. Each remaining target is fetched when
needed, decoded, loaded, inventoried, and reflected in the global dashboard.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import zstandard
from pymongo import MongoClient

from collection_common import (
    ROOT,
    collection_config,
    collection_dir,
    read_catalog,
    read_names,
)

COLLECTIONS = ("tabletop-games", "tv-series", "wikipedia")
RAW_DIR = ROOT / "data" / "raw"
STATE_PATH = ROOT / "data" / "logs" / "tabletop-tv-wikipedia-state.json"
FETCH_SCRIPT = ROOT / "scripts" / "fetch_subreddit.py"
LOAD_SCRIPT = ROOT / "scripts" / "load_to_mongo.py"
AUDIT_SCRIPT = ROOT / "scripts" / "audit_collection.py"
INVENTORY_SCRIPT = ROOT / "scripts" / "inventory_raw.py"
REPORT_SCRIPT = ROOT / "scripts" / "report_progress.py"
WINDOW_SIZE = 2**31


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_state(status: str, **fields: object) -> None:
    payload = {"updated_at": utc_now(), "status": status, **fields}
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = STATE_PATH.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temporary.replace(STATE_PATH)


def validate_capture(path: Path) -> None:
    if not path.is_file():
        raise RuntimeError(f"expected capture is missing: {path}")
    decoder = zstandard.ZstdDecompressor(max_window_size=WINDOW_SIZE)
    with path.open("rb") as raw, decoder.stream_reader(raw) as stream:
        while stream.read(1024 * 1024):
            pass


def raw_complete(name: str) -> bool:
    return all(
        (RAW_DIR / f"{name}_{kind}.zst").is_file()
        for kind in ("submissions", "comments")
    )


def mongo_subreddits(client: MongoClient, database: str) -> dict[str, set[str]]:
    db = client[database]
    submissions = {
        str(name).casefold()
        for name in db.submissions.distinct("subreddit", maxTimeMS=60_000)
    }
    comments = {
        str(name).casefold()
        for name in db.comments.distinct("subreddit", maxTimeMS=60_000)
    }
    return {"submissions": submissions, "comments": comments}


def row_complete(row: dict, present: dict[str, set[str]]) -> bool:
    key = row["name"].casefold()
    return raw_complete(row["name"]) and all(
        row[f"expected_{kind}"] == 0 or key in present[kind]
        for kind in ("submissions", "comments")
    )


def run(command: list[str]) -> None:
    print(f"$ {' '.join(command)}", flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def refresh_dashboard() -> None:
    run([sys.executable, str(REPORT_SCRIPT)])


def run_resumable_fetch(command: list[str], attempts: int = 8) -> None:
    for attempt in range(1, attempts + 1):
        try:
            run(command)
            return
        except subprocess.CalledProcessError:
            if attempt == attempts:
                raise
            delay = min(300, 30 * 2 ** (attempt - 1))
            print(
                f"fetch attempt {attempt}/{attempts} failed; "
                f"resuming from its saved cursor in {delay}s",
                flush=True,
            )
            time.sleep(delay)


def programme() -> list[dict]:
    rows: list[dict] = []
    global_order = 0
    for collection in COLLECTIONS:
        config = collection_config(collection)
        if config.get("state") != "active":
            raise RuntimeError(f"{collection} collection is not active")
        mongo_uri = str(config.get("mongo_uri", ""))
        database = str(config.get("mongo_database", "reddit"))
        if not mongo_uri:
            raise RuntimeError(f"{collection} collection has no mongo_uri")
        catalog = read_catalog(collection_dir(collection) / "catalog.json")
        for name in read_names(collection, "targets.txt"):
            global_order += 1
            row = catalog.get(name.casefold())
            if row is None:
                raise RuntimeError(
                    f"r/{name} is absent from the {collection} catalogue"
                )
            expected = int(row["archive_posts"] or 0) + int(
                row["archive_comments"] or 0
            )
            rows.append(
                {
                    "collection": collection,
                    "name": name,
                    "expected": expected,
                    "expected_submissions": int(row["archive_posts"] or 0),
                    "expected_comments": int(row["archive_comments"] or 0),
                    "order": global_order,
                    "mongo_uri": mongo_uri,
                    "database": database,
                }
            )
    return rows


def execute(args: argparse.Namespace) -> None:
    for collection in COLLECTIONS:
        run(
            [
                sys.executable,
                str(AUDIT_SCRIPT),
                collection,
                "--raw-dir",
                str(RAW_DIR),
            ]
        )

    clients: dict[str, MongoClient] = {}
    loaded_by_destination: dict[tuple[str, str], dict[str, set[str]]] = {}
    for row in programme():
        uri = row["mongo_uri"]
        destination = (uri, row["database"])
        if uri not in clients:
            clients[uri] = MongoClient(uri, serverSelectionTimeoutMS=5_000)
            clients[uri].admin.command("ping")
        if destination not in loaded_by_destination:
            loaded_by_destination[destination] = mongo_subreddits(
                clients[uri], row["database"]
            )

    all_rows = programme()
    queue = [
        row
        for row in all_rows
        if not row_complete(
            row, loaded_by_destination[(row["mongo_uri"], row["database"])]
        )
    ]
    queue.sort(key=lambda row: (row["expected"], row["order"]))
    if args.limit is not None:
        queue = queue[: args.limit]

    initially_complete = len(all_rows) - len(queue)
    print(
        f"{utc_now()} — {initially_complete}/{len(all_rows)} targets already "
        f"complete; {len(queue)} queued globally smallest-first",
        flush=True,
    )
    if args.dry_run:
        for position, row in enumerate(queue, start=1):
            print(
                f"[{position}/{len(queue)}] {row['collection']}: "
                f"r/{row['name']} (expected {row['expected']:,} records)",
                flush=True,
            )
        for client in clients.values():
            client.close()
        return

    common = {
        "panel_size": len(all_rows),
        "initially_complete": initially_complete,
        "queue_size": len(queue),
    }
    write_state("queued", **common)
    refresh_dashboard()

    for position, row in enumerate(queue, start=1):
        current = {
            **common,
            "position": position,
            "collection": row["collection"],
            "subreddit": row["name"],
            "expected": row["expected"],
        }
        print(
            f"\n[{position}/{len(queue)}] {row['collection']}: r/{row['name']} "
            f"(expected {row['expected']:,} records)",
            flush=True,
        )

        if not raw_complete(row["name"]):
            write_state("fetching", **current)
            refresh_dashboard()
            run_resumable_fetch(
                [
                    sys.executable,
                    str(FETCH_SCRIPT),
                    row["name"],
                    "--kind",
                    "both",
                    "--outdir",
                    str(RAW_DIR),
                ]
            )

        write_state("validating", **current)
        refresh_dashboard()
        for kind in ("submissions", "comments"):
            path = RAW_DIR / f"{row['name']}_{kind}.zst"
            print(f"validating {path}", flush=True)
            validate_capture(path)

        destination = (row["mongo_uri"], row["database"])
        key = row["name"].casefold()
        present = loaded_by_destination[destination]
        needs_load = any(
            row[f"expected_{kind}"] > 0 and key not in present[kind]
            for kind in ("submissions", "comments")
        )
        if needs_load:
            write_state("loading", **current)
            refresh_dashboard()
            run(
                [
                    sys.executable,
                    str(LOAD_SCRIPT),
                    row["name"],
                    "--kind",
                    "both",
                    "--indir",
                    str(RAW_DIR),
                    "--mongo-uri",
                    row["mongo_uri"],
                    "--db",
                    row["database"],
                ]
            )
            for kind in ("submissions", "comments"):
                if row[f"expected_{kind}"] > 0:
                    present[kind].add(key)

        run(
            [
                sys.executable,
                str(INVENTORY_SCRIPT),
                row["collection"],
                "--scope",
                "targets",
            ]
        )
        write_state("loaded", **current)
        refresh_dashboard()
        print(f"completed {row['collection']}: r/{row['name']}", flush=True)

    for destination in loaded_by_destination:
        uri, database = destination
        loaded_by_destination[destination] = mongo_subreddits(
            clients[uri], database
        )

    missing: list[str] = []
    for row in all_rows:
        destination = (row["mongo_uri"], row["database"])
        refreshed = loaded_by_destination[destination]
        if not row_complete(row, refreshed):
            missing.append(f"{row['collection']}:r/{row['name']}")
    if missing:
        raise RuntimeError(
            "queue exited without raw and Mongo completion for: "
            + ", ".join(missing)
        )

    for collection in COLLECTIONS:
        run(
            [
                sys.executable,
                str(INVENTORY_SCRIPT),
                collection,
                "--scope",
                "targets",
            ]
        )
    write_state("complete", **common, completed=len(all_rows))
    refresh_dashboard()
    for client in clients.values():
        client.close()
    print(f"{utc_now()} — three-collection programme verified complete", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    try:
        execute(args)
    except Exception as exc:
        if not args.dry_run:
            write_state("failed", error=str(exc))
            try:
                refresh_dashboard()
            except Exception:
                pass
        raise


if __name__ == "__main__":
    main()
