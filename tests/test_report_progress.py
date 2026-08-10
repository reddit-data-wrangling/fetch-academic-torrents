from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from pymongo.errors import ExecutionTimeout, ServerSelectionTimeoutError

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import report_progress


class CompletedInMongoTests(unittest.TestCase):
    def setUp(self) -> None:
        report_progress.MONGO_COMPLETE_CACHE.clear()
        self.config = {
            "mongo_uri": "mongodb://localhost:27019",
            "mongo_database": "reddit",
        }

    def client(self) -> tuple[MagicMock, MagicMock, MagicMock]:
        client = MagicMock()
        database = client.__getitem__.return_value
        return client, database.submissions, database.comments

    def test_distinct_is_restricted_to_requested_names(self) -> None:
        client, submissions, comments = self.client()
        submissions.distinct.return_value = ["ComicBooks", "movies"]
        comments.distinct.return_value = ["comicbooks"]

        with patch.object(report_progress, "MongoClient", return_value=client):
            complete = report_progress.completed_in_mongo(
                self.config, ["ComicBooks", "movies"]
            )

        self.assertEqual(complete, {"comicbooks"})
        expected_query = {"subreddit": {"$in": ["ComicBooks", "movies"]}}
        submissions.distinct.assert_called_once_with(
            "subreddit", expected_query, maxTimeMS=10_000
        )
        comments.distinct.assert_called_once_with(
            "subreddit", expected_query, maxTimeMS=10_000
        )

    def test_timeout_falls_back_to_indexed_point_lookups(self) -> None:
        client, submissions, comments = self.client()
        submissions.distinct.side_effect = ExecutionTimeout("busy")
        comments.distinct.side_effect = ExecutionTimeout("busy")
        submissions.find_one.side_effect = [{"_id": 1}, {"_id": 2}]
        comments.find_one.side_effect = [{"_id": 3}, None]

        with patch.object(report_progress, "MongoClient", return_value=client):
            complete = report_progress.completed_in_mongo(
                self.config, ["ComicBooks", "movies"]
            )

        self.assertEqual(complete, {"comicbooks"})
        self.assertEqual(submissions.find_one.call_count, 2)
        self.assertEqual(comments.find_one.call_count, 2)

    def test_catalogue_and_target_case_variants_are_both_queried(self) -> None:
        client, submissions, comments = self.client()
        submissions.distinct.return_value = ["AfricanCinema"]
        comments.distinct.return_value = ["africancinema"]

        with patch.object(report_progress, "MongoClient", return_value=client):
            complete = report_progress.completed_in_mongo(
                self.config, ["AfricanCinema", "africancinema"]
            )

        self.assertEqual(complete, {"africancinema"})
        expected_query = {
            "subreddit": {"$in": ["AfricanCinema", "africancinema"]}
        }
        submissions.distinct.assert_called_once_with(
            "subreddit", expected_query, maxTimeMS=10_000
        )
        comments.distinct.assert_called_once_with(
            "subreddit", expected_query, maxTimeMS=10_000
        )

    def test_database_failure_does_not_become_an_empty_result(self) -> None:
        client, submissions, _comments = self.client()
        submissions.distinct.side_effect = ServerSelectionTimeoutError("offline")
        submissions.find_one.side_effect = ServerSelectionTimeoutError("offline")

        with patch.object(report_progress, "MongoClient", return_value=client):
            with self.assertRaises(report_progress.MongoCompletionUnavailable):
                report_progress.completed_in_mongo(self.config, ["ComicBooks"])


if __name__ == "__main__":
    unittest.main()
