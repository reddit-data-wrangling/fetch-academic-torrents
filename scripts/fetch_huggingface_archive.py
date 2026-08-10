#!/usr/bin/env python3
"""Download the monthly Reddit archive mirror from Hugging Face.

The public ``Avni2110/pushshift-reddit`` mirror contains the raw monthly
``RC_YYYY-MM.zst`` and ``RS_YYYY-MM.zst`` files from 2005 through 2025.  This
command downloads individual months or an explicitly requested range, resumes
``.part`` files with HTTP Range requests, verifies Hugging Face's published
SHA-256 for every completed download, and records machine-readable progress.

Examples:
    python scripts/fetch_huggingface_archive.py --month 2005-12 --dry-run
    python scripts/fetch_huggingface_archive.py --month 2005-12
    python scripts/fetch_huggingface_archive.py \
        --from-month 2025-01 --through-month 2025-12 --kind comments
    python scripts/fetch_huggingface_archive.py --all --outdir /data/reddit

Downloading the complete mirror requires about 3.8 TB.  ``--all`` is required
for a whole-archive transfer so it cannot be started accidentally.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable


DEFAULT_REPO_ID = "Avni2110/pushshift-reddit"
DEFAULT_REVISION = "main"
DEFAULT_OUTDIR = Path("data/archive")
STATE_FILENAME = ".huggingface-fetch-progress.json"
USER_AGENT = "fetch-academic-torrents/0.3 (archival research)"
CHUNK_SIZE = 8 * 1024 * 1024
KINDS = ("comments", "submissions")
FILE_PATTERN = re.compile(r"^(RC|RS)_(\d{4}-\d{2})\.zst$")
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class DownloadError(RuntimeError):
    """A download could not be completed."""


class IntegrityError(DownloadError):
    """Downloaded content does not match the remote manifest."""


@dataclass(frozen=True)
class ArchiveFile:
    kind: str
    filename: str
    remote_path: str
    size: int
    sha256: str

    @property
    def month(self) -> str:
        match = FILE_PATTERN.fullmatch(self.filename)
        if not match:  # Inventory construction validates this first.
            raise ValueError(f"unexpected archive filename: {self.filename}")
        return match.group(2)

    def resolve_url(self, repo_id: str, revision: str) -> str:
        repo = urllib.parse.quote(repo_id, safe="/")
        rev = urllib.parse.quote(revision, safe="")
        path = urllib.parse.quote(self.remote_path, safe="/")
        return f"https://huggingface.co/datasets/{repo}/resolve/{rev}/{path}"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def format_bytes(value: float | int) -> str:
    size = float(value)
    units = ("B", "KiB", "MiB", "GiB", "TiB", "PiB")
    for unit in units:
        if abs(size) < 1024 or unit == units[-1]:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024
    raise AssertionError("unreachable")


def format_duration(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "unknown"
    value = int(seconds)
    days, value = divmod(value, 86_400)
    hours, value = divmod(value, 3_600)
    minutes, secs = divmod(value, 60)
    if days:
        return f"{days}d {hours:02d}h"
    if hours:
        return f"{hours}h {minutes:02d}m"
    if minutes:
        return f"{minutes}m {secs:02d}s"
    return f"{secs}s"


def validate_month(value: str) -> str:
    try:
        parsed = datetime.strptime(value, "%Y-%m")
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"invalid month {value!r}; expected YYYY-MM"
        ) from exc
    if parsed.strftime("%Y-%m") != value:
        raise argparse.ArgumentTypeError(
            f"invalid month {value!r}; expected zero-padded YYYY-MM"
        )
    return value


def _next_link(header: str | None) -> str | None:
    if not header:
        return None
    for part in header.split(","):
        match = re.match(r'\s*<([^>]+)>;\s*rel="next"\s*$', part)
        if match:
            return match.group(1)
    return None


def resolve_revision(repo_id: str, revision: str, timeout: float) -> str:
    repo = urllib.parse.quote(repo_id, safe="/")
    rev = urllib.parse.quote(revision, safe="")
    url = f"https://huggingface.co/api/datasets/{repo}/revision/{rev}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            value = json.load(response)
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        raise DownloadError(
            f"could not resolve Hugging Face revision {revision!r}: {exc}"
        ) from exc
    commit = str(value.get("sha", "")) if isinstance(value, dict) else ""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise DownloadError(
            f"Hugging Face returned an invalid commit for revision {revision!r}"
        )
    return commit


def fetch_inventory_kind(
    kind: str,
    repo_id: str,
    revision: str,
    timeout: float,
) -> tuple[list[ArchiveFile], str | None]:
    if kind not in KINDS:
        raise ValueError(f"unknown archive kind: {kind}")
    repo = urllib.parse.quote(repo_id, safe="/")
    rev = urllib.parse.quote(revision, safe="")
    url: str | None = (
        f"https://huggingface.co/api/datasets/{repo}/tree/{rev}/"
        f"original_dump/{kind}?recursive=true&limit=1000"
    )
    rows: list[dict] = []
    resolved_revision: str | None = None
    page_count = 0

    while url:
        page_count += 1
        if page_count > 20:
            raise DownloadError("Hugging Face inventory pagination exceeded 20 pages")
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                page = json.load(response)
                if not isinstance(page, list):
                    raise DownloadError("unexpected Hugging Face inventory response")
                rows.extend(page)
                commit = response.headers.get("X-Repo-Commit")
                if commit:
                    resolved_revision = commit
                url = _next_link(response.headers.get("Link"))
        except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
            raise DownloadError(
                f"could not retrieve Hugging Face {kind} inventory: {exc}"
            ) from exc

    files: list[ArchiveFile] = []
    for row in rows:
        remote_path = str(row.get("path", ""))
        filename = remote_path.rsplit("/", 1)[-1]
        if row.get("type") != "file" or not filename.endswith(".zst"):
            continue
        match = FILE_PATTERN.fullmatch(filename)
        expected_prefix = "RC" if kind == "comments" else "RS"
        if not match or match.group(1) != expected_prefix:
            raise DownloadError(f"unexpected archive entry: {remote_path}")
        try:
            size = int(row["size"])
            sha256 = str(row["lfs"]["oid"])
        except (KeyError, TypeError, ValueError) as exc:
            raise DownloadError(
                f"archive entry lacks size or LFS hash: {remote_path}"
            ) from exc
        if size <= 0 or not SHA256_PATTERN.fullmatch(sha256):
            raise DownloadError(f"invalid archive metadata for {remote_path}")
        files.append(
            ArchiveFile(
                kind=kind,
                filename=filename,
                remote_path=remote_path,
                size=size,
                sha256=sha256,
            )
        )

    if not files:
        raise DownloadError(f"Hugging Face inventory contained no {kind} files")
    return sorted(files, key=lambda item: item.filename), resolved_revision


def fetch_inventory(
    kinds: tuple[str, ...],
    repo_id: str,
    revision: str,
    timeout: float,
) -> tuple[list[ArchiveFile], str | None]:
    resolved_revision = resolve_revision(repo_id, revision, timeout)
    files: list[ArchiveFile] = []
    resolved: set[str] = set()
    for kind in kinds:
        kind_files, commit = fetch_inventory_kind(
            kind, repo_id, resolved_revision, timeout
        )
        files.extend(kind_files)
        if commit:
            resolved.add(commit)
    if len(resolved) > 1:
        raise DownloadError(
            "Hugging Face inventories resolved to different repository commits"
        )
    if resolved and resolved != {resolved_revision}:
        raise DownloadError(
            "Hugging Face inventory did not match the resolved repository commit"
        )
    return sorted(files, key=lambda item: (item.month, item.kind)), resolved_revision


def select_files(
    inventory: list[ArchiveFile],
    *,
    all_files: bool,
    months: list[str],
    from_month: str | None,
    through_month: str | None,
) -> list[ArchiveFile]:
    if all_files:
        selected = list(inventory)
    elif months:
        wanted = set(months)
        selected = [item for item in inventory if item.month in wanted]
    else:
        selected = [
            item
            for item in inventory
            if (from_month is None or item.month >= from_month)
            and (through_month is None or item.month <= through_month)
        ]
    return sorted(selected, key=lambda item: (item.month, item.kind))


def file_paths(item: ArchiveFile, outdir: Path) -> tuple[Path, Path]:
    destination = outdir / item.kind / item.filename
    partial = destination.with_name(destination.name + ".part")
    return destination, partial


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


class ProgressState:
    """Thread-safe persistent progress for the downloader and external monitor."""

    def __init__(
        self,
        files: list[ArchiveFile],
        outdir: Path,
        state_path: Path,
        repo_id: str,
        requested_revision: str,
        resolved_revision: str | None,
    ) -> None:
        self.outdir = outdir
        self.state_path = state_path
        self.lock = threading.Lock()
        self.started_monotonic = time.monotonic()
        self.last_publish = 0.0
        self.session_downloaded = 0
        self.status = "running"
        self.error: str | None = None
        self.started_at = utc_now()
        self.files: dict[str, dict] = {}

        for item in files:
            destination, partial = file_paths(item, outdir)
            destination_size = destination.stat().st_size if destination.is_file() else 0
            partial_size = partial.stat().st_size if partial.is_file() else 0
            complete = destination_size == item.size
            local_size = item.size if complete else min(partial_size, item.size)
            self.files[item.remote_path] = {
                "kind": item.kind,
                "filename": item.filename,
                "remote_path": item.remote_path,
                "destination": str(destination.resolve()),
                "size": item.size,
                "sha256": item.sha256,
                "local_bytes": local_size,
                "status": "complete" if complete else (
                    "partial" if local_size else "pending"
                ),
                "error": None,
            }

        self.metadata = {
            "schema_version": 1,
            "repo_id": repo_id,
            "requested_revision": requested_revision,
            "resolved_revision": resolved_revision,
            "output_dir": str(outdir.resolve()),
            "state_file": str(state_path.resolve()),
            "process_id": os.getpid(),
        }
        with self.lock:
            self._publish_locked(force=True)

    def _snapshot_locked(self) -> dict:
        rows = sorted(self.files.values(), key=lambda row: row["remote_path"])
        total_bytes = sum(row["size"] for row in rows)
        present_bytes = sum(min(row["local_bytes"], row["size"]) for row in rows)
        completed = [row for row in rows if row["status"] == "complete"]
        failed = [row for row in rows if row["status"] == "failed"]
        active = [row for row in rows if row["status"] == "downloading"]
        elapsed = max(time.monotonic() - self.started_monotonic, 0.001)
        rate = self.session_downloaded / elapsed
        remaining = max(total_bytes - present_bytes, 0)
        eta = remaining / rate if rate > 0 else None
        return {
            **self.metadata,
            "status": self.status,
            "error": self.error,
            "started_at": self.started_at,
            "updated_at": utc_now(),
            "elapsed_seconds": elapsed,
            "summary": {
                "total_files": len(rows),
                "completed_files": len(completed),
                "active_files": len(active),
                "failed_files": len(failed),
                "total_bytes": total_bytes,
                "present_bytes": present_bytes,
                "completed_bytes": sum(row["size"] for row in completed),
                "session_downloaded_bytes": self.session_downloaded,
                "rate_bytes_per_second": rate,
                "eta_seconds": eta,
            },
            "files": rows,
        }

    def _publish_locked(self, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self.last_publish < 1:
            return
        atomic_write_json(self.state_path, self._snapshot_locked())
        self.last_publish = now

    def start(self, item: ArchiveFile, local_bytes: int) -> None:
        with self.lock:
            row = self.files[item.remote_path]
            row.update(status="downloading", local_bytes=local_bytes, error=None)
            self._publish_locked(force=True)

    def advance(self, item: ArchiveFile, local_bytes: int, transferred: int) -> None:
        with self.lock:
            row = self.files[item.remote_path]
            row["local_bytes"] = local_bytes
            row["status"] = "downloading"
            self.session_downloaded += transferred
            self._publish_locked()

    def complete(self, item: ArchiveFile) -> None:
        with self.lock:
            row = self.files[item.remote_path]
            row.update(status="complete", local_bytes=item.size, error=None)
            self._publish_locked(force=True)

    def fail(self, item: ArchiveFile, error: BaseException) -> None:
        with self.lock:
            row = self.files[item.remote_path]
            row.update(status="failed", error=str(error))
            self._publish_locked(force=True)

    def finish(self, status: str, error: str | None = None) -> None:
        with self.lock:
            self.status = status
            self.error = error
            self._publish_locked(force=True)

    def snapshot(self) -> dict:
        with self.lock:
            return self._snapshot_locked()


def _verify_existing_destination(
    item: ArchiveFile, destination: Path, verify_existing: bool
) -> bool:
    if not destination.exists():
        return False
    if not destination.is_file():
        raise DownloadError(f"destination is not a regular file: {destination}")
    size = destination.stat().st_size
    if size != item.size:
        raise DownloadError(
            f"existing destination has {size:,} bytes, expected {item.size:,}: "
            f"{destination}"
        )
    if verify_existing:
        actual = sha256_file(destination)
        if actual != item.sha256:
            raise IntegrityError(
                f"existing file SHA-256 mismatch for {destination}: "
                f"actual={actual} expected={item.sha256}"
            )
    return True


def _hash_partial(partial: Path) -> tuple[hashlib._Hash, int]:
    digest = hashlib.sha256()
    size = 0
    if partial.exists():
        if not partial.is_file():
            raise DownloadError(f"partial path is not a regular file: {partial}")
        with partial.open("rb") as stream:
            while chunk := stream.read(CHUNK_SIZE):
                digest.update(chunk)
                size += len(chunk)
    return digest, size


def _download_attempt(
    item: ArchiveFile,
    destination: Path,
    partial: Path,
    *,
    repo_id: str,
    revision: str,
    timeout: float,
    progress: ProgressState,
    stop_event: threading.Event,
) -> None:
    digest, offset = _hash_partial(partial)
    if offset > item.size:
        raise DownloadError(
            f"partial file exceeds expected size ({offset:,} > {item.size:,}): "
            f"{partial}"
        )
    progress.start(item, offset)

    if offset == item.size:
        actual = digest.hexdigest()
        if actual != item.sha256:
            raise IntegrityError(
                f"partial file SHA-256 mismatch for {partial}: "
                f"actual={actual} expected={item.sha256}"
            )
        os.replace(partial, destination)
        return

    headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "identity"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    request = urllib.request.Request(
        item.resolve_url(repo_id, revision), headers=headers
    )

    with urllib.request.urlopen(request, timeout=timeout) as response:
        status = getattr(response, "status", response.getcode())
        if offset and status != 206:
            raise DownloadError(
                f"server did not honor resume request for {item.remote_path}; "
                f"HTTP {status}"
            )
        if not offset and status not in (200, 206):
            raise DownloadError(f"unexpected HTTP {status} for {item.remote_path}")
        if offset:
            content_range = response.headers.get("Content-Range", "")
            if not content_range.startswith(f"bytes {offset}-"):
                raise DownloadError(
                    f"unexpected Content-Range for {item.remote_path}: "
                    f"{content_range!r}"
                )

        partial.parent.mkdir(parents=True, exist_ok=True)
        with partial.open("ab") as stream:
            local_bytes = offset
            while True:
                if stop_event.is_set():
                    raise InterruptedError("download interrupted")
                chunk = response.read(CHUNK_SIZE)
                if not chunk:
                    break
                stream.write(chunk)
                digest.update(chunk)
                local_bytes += len(chunk)
                progress.advance(item, local_bytes, len(chunk))
            stream.flush()
            os.fsync(stream.fileno())

    actual_size = partial.stat().st_size
    if actual_size != item.size:
        raise DownloadError(
            f"incomplete response for {item.remote_path}: "
            f"received {actual_size:,} of {item.size:,} bytes"
        )
    actual_hash = digest.hexdigest()
    if actual_hash != item.sha256:
        raise IntegrityError(
            f"SHA-256 mismatch for {item.remote_path}: "
            f"actual={actual_hash} expected={item.sha256}"
        )
    os.replace(partial, destination)


def download_archive_file(
    item: ArchiveFile,
    outdir: Path,
    *,
    repo_id: str,
    revision: str,
    timeout: float,
    retries: int,
    verify_existing: bool,
    progress: ProgressState,
    stop_event: threading.Event,
    retry_notice: Callable[[str], None] | None = None,
) -> str:
    destination, partial = file_paths(item, outdir)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if _verify_existing_destination(item, destination, verify_existing):
        progress.complete(item)
        return "verified" if verify_existing else "existing"

    for attempt in range(retries + 1):
        if stop_event.is_set():
            raise InterruptedError("download interrupted")
        try:
            _download_attempt(
                item,
                destination,
                partial,
                repo_id=repo_id,
                revision=revision,
                timeout=timeout,
                progress=progress,
                stop_event=stop_event,
            )
            progress.complete(item)
            return "downloaded"
        except IntegrityError:
            raise
        except InterruptedError:
            raise
        except (DownloadError, OSError, urllib.error.URLError) as exc:
            if attempt >= retries:
                raise DownloadError(
                    f"failed after {retries + 1} attempt(s): {item.remote_path}: {exc}"
                ) from exc
            delay = min(2**attempt, 30)
            if retry_notice:
                retry_notice(
                    f"retry {attempt + 1}/{retries} for {item.remote_path} "
                    f"in {delay}s: {exc}"
                )
            stop_event.wait(delay)
    raise AssertionError("unreachable")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--month",
        action="append",
        type=validate_month,
        default=[],
        help="download one month (YYYY-MM); repeat for multiple months",
    )
    parser.add_argument(
        "--from-month",
        type=validate_month,
        help="inclusive beginning of a month range",
    )
    parser.add_argument(
        "--through-month",
        type=validate_month,
        help="inclusive end of a month range",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="explicitly select the complete approximately 3.8 TB archive",
    )
    parser.add_argument(
        "--kind",
        choices=("comments", "submissions", "both"),
        default="both",
    )
    parser.add_argument("--outdir", type=Path, default=DEFAULT_OUTDIR)
    parser.add_argument(
        "--state-file",
        type=Path,
        help=f"progress JSON path (default: <outdir>/{STATE_FILENAME})",
    )
    parser.add_argument("--repo-id", default=DEFAULT_REPO_ID)
    parser.add_argument("--revision", default=DEFAULT_REVISION)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--timeout", type=float, default=60)
    parser.add_argument(
        "--retries",
        type=int,
        default=4,
        help="retries after the first attempt (default: 4)",
    )
    parser.add_argument(
        "--verify-existing",
        action="store_true",
        help="SHA-256-check complete destination files before skipping them",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="resolve and summarize files without creating download state",
    )
    parser.add_argument(
        "--list-files",
        action="store_true",
        help="print every selected remote file",
    )
    args = parser.parse_args(argv)

    modes = int(args.all) + int(bool(args.month)) + int(
        bool(args.from_month or args.through_month)
    )
    if modes != 1:
        parser.error(
            "choose exactly one selection mode: --month, a --from-month/"
            "--through-month range, or --all"
        )
    if args.from_month and args.through_month:
        if args.from_month > args.through_month:
            parser.error("--from-month must not follow --through-month")
    if args.workers < 1 or args.workers > 16:
        parser.error("--workers must be between 1 and 16")
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    if args.retries < 0:
        parser.error("--retries must be non-negative")
    return args


def print_selection(files: list[ArchiveFile], list_files: bool) -> None:
    total = sum(item.size for item in files)
    months = sorted({item.month for item in files})
    kinds = ", ".join(
        f"{kind}={sum(item.kind == kind for item in files)}" for kind in KINDS
        if any(item.kind == kind for item in files)
    )
    print(
        f"Selected {len(files):,} files ({kinds}), {format_bytes(total)}; "
        f"months {months[0]} through {months[-1]}"
    )
    if list_files or len(files) <= 24:
        for item in files:
            print(f"  {item.remote_path}\t{format_bytes(item.size)}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    kinds = KINDS if args.kind == "both" else (args.kind,)
    try:
        inventory, resolved_revision = fetch_inventory(
            kinds, args.repo_id, args.revision, args.timeout
        )
    except DownloadError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    selected = select_files(
        inventory,
        all_files=args.all,
        months=args.month,
        from_month=args.from_month,
        through_month=args.through_month,
    )
    if not selected:
        available = sorted({item.month for item in inventory})
        print(
            f"error: selection matched no files; available months are "
            f"{available[0]} through {available[-1]}",
            file=sys.stderr,
        )
        return 1
    print_selection(selected, args.list_files)
    if args.dry_run:
        return 0

    outdir = args.outdir
    state_path = args.state_file or outdir / STATE_FILENAME
    progress = ProgressState(
        selected,
        outdir,
        state_path,
        args.repo_id,
        args.revision,
        resolved_revision,
    )
    print(f"Progress state: {state_path}")
    print(
        "Monitor: python scripts/monitor_huggingface_fetch.py "
        f"--state-file {state_path} --watch"
    )

    output_lock = threading.Lock()
    stop_event = threading.Event()
    failures: list[tuple[ArchiveFile, BaseException]] = []
    download_revision = resolved_revision or args.revision

    def notice(message: str) -> None:
        with output_lock:
            print(message, file=sys.stderr, flush=True)

    def worker(item: ArchiveFile) -> tuple[ArchiveFile, str]:
        notice(f"starting {item.remote_path} ({format_bytes(item.size)})")
        outcome = download_archive_file(
            item,
            outdir,
            repo_id=args.repo_id,
            revision=download_revision,
            timeout=args.timeout,
            retries=args.retries,
            verify_existing=args.verify_existing,
            progress=progress,
            stop_event=stop_event,
            retry_notice=notice,
        )
        return item, outcome

    executor = concurrent.futures.ThreadPoolExecutor(max_workers=args.workers)
    futures = {executor.submit(worker, item): item for item in selected}
    interrupted = False
    try:
        for future in concurrent.futures.as_completed(futures):
            item = futures[future]
            try:
                _item, outcome = future.result()
                notice(f"{outcome}: {item.remote_path}")
            except InterruptedError:
                if not stop_event.is_set():
                    failures.append((item, InterruptedError("download interrupted")))
            except BaseException as exc:  # Preserve all worker failures in state.
                failures.append((item, exc))
                progress.fail(item, exc)
                notice(f"failed: {item.remote_path}: {exc}")
    except KeyboardInterrupt:
        interrupted = True
        stop_event.set()
        for future in futures:
            future.cancel()
        notice("interrupt received; preserving partial files for the next run")
    finally:
        executor.shutdown(wait=True, cancel_futures=True)

    if interrupted:
        progress.finish("interrupted", "interrupt received")
        return 130
    if failures:
        progress.finish("failed", f"{len(failures)} file(s) failed")
        return 1
    progress.finish("complete")
    summary = progress.snapshot()["summary"]
    print(
        f"Complete: {summary['completed_files']:,}/{summary['total_files']:,} "
        f"files; {format_bytes(summary['completed_bytes'])} verified/present"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
