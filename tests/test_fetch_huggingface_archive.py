from __future__ import annotations

import hashlib
import io
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import fetch_huggingface_archive as fetch
import monitor_huggingface_fetch as monitor


class FakeResponse:
    def __init__(self, data: bytes, status: int, headers: dict[str, str]) -> None:
        self.stream = io.BytesIO(data)
        self.status = status
        self.headers = headers

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *_args) -> None:
        return None

    def read(self, size: int = -1) -> bytes:
        return self.stream.read(size)

    def getcode(self) -> int:
        return self.status


class DummyProgress:
    def __init__(self) -> None:
        self.starts: list[int] = []
        self.local_bytes = 0
        self.completed = False

    def start(self, _item: fetch.ArchiveFile, local_bytes: int) -> None:
        self.starts.append(local_bytes)

    def advance(
        self, _item: fetch.ArchiveFile, local_bytes: int, _transferred: int
    ) -> None:
        self.local_bytes = local_bytes

    def complete(self, _item: fetch.ArchiveFile) -> None:
        self.completed = True


def archive_file(kind: str, month: str, content: bytes) -> fetch.ArchiveFile:
    prefix = "RC" if kind == "comments" else "RS"
    filename = f"{prefix}_{month}.zst"
    return fetch.ArchiveFile(
        kind=kind,
        filename=filename,
        remote_path=f"original_dump/{kind}/{filename}",
        size=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
    )


class SelectionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.files = [
            archive_file("comments", "2025-01", b"one"),
            archive_file("submissions", "2025-01", b"two"),
            archive_file("comments", "2025-02", b"three"),
            archive_file("submissions", "2025-02", b"four"),
        ]

    def test_select_repeated_months(self) -> None:
        selected = fetch.select_files(
            self.files,
            all_files=False,
            months=["2025-02"],
            from_month=None,
            through_month=None,
        )
        self.assertEqual([item.month for item in selected], ["2025-02", "2025-02"])

    def test_select_inclusive_range(self) -> None:
        selected = fetch.select_files(
            self.files,
            all_files=False,
            months=[],
            from_month="2025-01",
            through_month="2025-01",
        )
        self.assertEqual(len(selected), 2)

    def test_parse_requires_explicit_selection(self) -> None:
        with patch.object(sys, "stderr", io.StringIO()):
            with self.assertRaises(SystemExit):
                fetch.parse_args([])

    def test_revision_is_resolved_to_immutable_commit(self) -> None:
        commit = "7e715923f43af9ddb10529ab6e7db00048d90c07"
        response = FakeResponse(json.dumps({"sha": commit}).encode(), 200, {})
        with patch.object(fetch.urllib.request, "urlopen", return_value=response):
            resolved = fetch.resolve_revision("owner/repo", "main", 1)
        self.assertEqual(resolved, commit)


class DownloadTests(unittest.TestCase):
    def test_new_download_is_verified_and_renamed(self) -> None:
        content = b"complete archive payload"
        item = archive_file("submissions", "2005-06", content)
        progress = DummyProgress()
        response = FakeResponse(content, 200, {"Content-Length": str(len(content))})

        with tempfile.TemporaryDirectory() as directory:
            outdir = Path(directory)
            with patch.object(fetch.urllib.request, "urlopen", return_value=response):
                result = fetch.download_archive_file(
                    item,
                    outdir,
                    repo_id="owner/repo",
                    revision="main",
                    timeout=1,
                    retries=0,
                    verify_existing=False,
                    progress=progress,
                    stop_event=threading.Event(),
                )
            destination, partial = fetch.file_paths(item, outdir)
            self.assertEqual(result, "downloaded")
            self.assertEqual(destination.read_bytes(), content)
            self.assertFalse(partial.exists())
            self.assertTrue(progress.completed)

    def test_partial_download_resumes_with_range(self) -> None:
        content = b"0123456789abcdef"
        offset = 6
        item = archive_file("comments", "2025-01", content)
        progress = DummyProgress()
        seen_range: list[str | None] = []

        def urlopen(request, timeout):
            self.assertEqual(timeout, 1)
            seen_range.append(request.get_header("Range"))
            return FakeResponse(
                content[offset:],
                206,
                {"Content-Range": f"bytes {offset}-{len(content) - 1}/{len(content)}"},
            )

        with tempfile.TemporaryDirectory() as directory:
            outdir = Path(directory)
            destination, partial = fetch.file_paths(item, outdir)
            partial.parent.mkdir(parents=True)
            partial.write_bytes(content[:offset])
            with patch.object(fetch.urllib.request, "urlopen", side_effect=urlopen):
                result = fetch.download_archive_file(
                    item,
                    outdir,
                    repo_id="owner/repo",
                    revision="main",
                    timeout=1,
                    retries=0,
                    verify_existing=False,
                    progress=progress,
                    stop_event=threading.Event(),
                )
            self.assertEqual(result, "downloaded")
            self.assertEqual(seen_range, [f"bytes={offset}-"])
            self.assertEqual(progress.starts, [offset])
            self.assertEqual(destination.read_bytes(), content)

    def test_bad_hash_preserves_partial_for_inspection(self) -> None:
        content = b"unexpected"
        item = fetch.ArchiveFile(
            kind="comments",
            filename="RC_2025-01.zst",
            remote_path="original_dump/comments/RC_2025-01.zst",
            size=len(content),
            sha256="0" * 64,
        )
        response = FakeResponse(content, 200, {})
        with tempfile.TemporaryDirectory() as directory:
            outdir = Path(directory)
            with patch.object(fetch.urllib.request, "urlopen", return_value=response):
                with self.assertRaises(fetch.IntegrityError):
                    fetch.download_archive_file(
                        item,
                        outdir,
                        repo_id="owner/repo",
                        revision="main",
                        timeout=1,
                        retries=0,
                        verify_existing=False,
                        progress=DummyProgress(),
                        stop_event=threading.Event(),
                    )
            destination, partial = fetch.file_paths(item, outdir)
            self.assertFalse(destination.exists())
            self.assertEqual(partial.read_bytes(), content)


class MonitorTests(unittest.TestCase):
    def test_render_state_includes_counts_and_active_file(self) -> None:
        state = {
            "schema_version": 1,
            "status": "running",
            "output_dir": "/data/reddit",
            "updated_at": fetch.utc_now(),
            "summary": {
                "total_files": 2,
                "completed_files": 1,
                "active_files": 1,
                "failed_files": 0,
                "total_bytes": 200,
                "present_bytes": 150,
                "rate_bytes_per_second": 25,
                "eta_seconds": 2,
            },
            "files": [
                {
                    "remote_path": "original_dump/comments/RC_2025-01.zst",
                    "status": "downloading",
                    "size": 100,
                    "local_bytes": 50,
                }
            ],
        }
        rendered = monitor.render_state(state)
        self.assertIn("1/2 complete", rendered)
        self.assertIn("RC_2025-01.zst", rendered)
        self.assertIn("75.00%", rendered)
        self.assertIn("(50.0%)", rendered)

    def test_read_state_rejects_unknown_schema(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "state.json"
            path.write_text(json.dumps({"schema_version": 2}))
            with self.assertRaises(RuntimeError):
                monitor.read_state(path)


if __name__ == "__main__":
    unittest.main()
