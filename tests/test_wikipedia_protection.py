"""Regression tests for policy retrieval, thread context, and corpus cleaning."""
import importlib.util
import argparse
import contextlib
import io
import json
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "research-on-wikipedia/topic-model/retrieve.py"
SPEC = importlib.util.spec_from_file_location("wikipedia_retrieve", SOURCE)
retrieve = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(retrieve)


class ProtectionRetrievalTests(unittest.TestCase):
    def match(self, text, subreddit="wikipedia"):
        return retrieve.matching_rules({"body": text, "subreddit": subreddit}, "comments")

    def test_specific_protection_types(self):
        for phrase in ("semi-protected", "extended confirmed", "pending changes", "30/500", "WP:RFPP"):
            with self.subTest(phrase=phrase):
                self.assertTrue(self.match(phrase))

    def test_non_wikipedia_community_requires_wikipedia_context(self):
        self.assertFalse(self.match("This page is protected by copyright", "internetarchive"))
        self.assertTrue(self.match("Wikipedia's page is protected against editing", "internetarchive"))

    def test_unrelated_harm_is_not_used_to_force_theoretical_topics(self):
        self.assertFalse(self.match("Harassment and censorship are serious problems"))
        self.assertFalse(self.match("Protect endangered species and privacy"))

    def test_described_barrier_and_multiline_match(self):
        self.assertIn("edit_access", self.match("I can't edit this protected entry"))
        self.assertIn("page_restriction", self.match("The article\nis permanently locked"))

    def test_generic_editing_and_article_subject_protection_are_not_policy(self):
        self.assertFalse(self.match("I can't edit my draft; the browser crashes"))
        self.assertFalse(self.match("Well-written article about the Animal Enterprise Terrorism Act, which protects meat industries"))
        self.assertFalse(self.match("Pro-Palestinian editors accused of protecting Linda Sarsour"))
        self.assertFalse(self.match("The protected article at https://starwars.fandom.com/wiki/Test", "WikipediaVandalism"))

    def test_url_slugs_library_access_and_achievement_jokes_are_not_evidence(self):
        self.assertFalse(self.match("Read https://example.com/en/article/door-unlocked-kink"))
        self.assertFalse(self.match("Achievement unlocked: serious dedication. Vandalize multiple pages."))
        self.assertFalse(self.match("Active editors with more than 500 edits can get access to the Wikipedia Library."))
        self.assertTrue(self.match("500 edits allow editing protected pages and also access to the Wikipedia Library."))

    def test_policy_url_can_retrieve_link_only_submission(self):
        record = {"subreddit": "wikimedia", "title": "Interesting policy",
                  "url": "https://en.wikipedia.org/wiki/Wikipedia:Protection_policy"}
        self.assertIn("policy_reference", retrieve.matching_rules(record, "submissions"))

    def test_bot_and_removed_text_excluded(self):
        self.assertFalse(retrieve.matching_rules({"subreddit": "wikipedia", "author": "AutoModerator",
                                                 "body": "page protection"}, "comments"))
        self.assertEqual(retrieve.record_text({"body": "[removed]"}, "comments"), "")

    def test_comments_are_attached_to_submission(self):
        self.assertEqual(retrieve.thread_id({"link_id": "t3_abc"}, "comments"), "abc")
        self.assertIsNone(retrieve.thread_id({"id": "comment"}, "comments"))

    def test_comment_match_keeps_post_and_parent_but_not_unrelated_siblings(self):
        rows = [{"kind": "submissions", "id": "post"},
                {"kind": "comments", "id": "parent", "parent_id": "t3_post"},
                {"kind": "comments", "id": "hit", "parent_id": "t1_parent"},
                {"kind": "comments", "id": "unrelated", "parent_id": "t3_post"}]
        self.assertEqual([r["id"] for r in retrieve.focused_records(rows, {"t1_hit"})],
                         ["post", "parent", "hit"])
        self.assertEqual(retrieve.focused_records(rows, {"t3_post"}), rows)

    def test_tokenization_preserves_policy_phrases_and_negation(self):
        tokens = retrieve.tokenize("> copied words\nI cannot edit a semi-protected page after 500 edits. "
                                   "See https://example.com/private and u/username", {"and", "after", "see"})
        self.assertIn("semi_protection", tokens)
        self.assertIn("edit_threshold_500", tokens)
        self.assertIn("cannot", tokens)
        self.assertNotIn("copied", tokens)
        self.assertNotIn("username", tokens)
        self.assertNotIn("private", tokens)

    def test_export_omits_authors_and_unrequested_mongo_fields(self):
        clean = retrieve.public_record({"id": "a", "author": "person", "_id": "secret", "body": "text"}, "comments")
        self.assertEqual(clean, {"id": "a", "body": "text", "kind": "comments"})

    def test_reservoir_is_seeded_and_bounded(self):
        samples = []
        for _ in range(2):
            sample, rng = [], random.Random(42)
            for seen in range(1, 101):
                retrieve.reservoir_add(sample, {"id": seen}, seen, 10, rng)
            samples.append(sample)
        self.assertEqual(samples[0], samples[1])
        self.assertEqual(len(samples[0]), 10)

    def test_mongo_export_retains_all_context_and_logs_short_exclusions(self):
        class Cursor(list):
            def batch_size(self, _size):
                return self

        class Collection:
            def __init__(self, rows):
                self.rows = rows

            def distinct(self, field, **_kwargs):
                return sorted({row[field] for row in self.rows})

            def find(self, query, projection):
                return Cursor({key: value for key, value in row.items() if projection.get(key)}
                              for row in self.rows
                              if all(row.get(key) in value["$in"] for key, value in query.items()))

        class Database(dict):
            def __getattr__(self, key):
                return self[key]

        class Client:
            admin = None

            def __init__(self, database):
                self.database = database
                self.admin = self

            def command(self, value):
                assert value == "ping"
                return {"ok": 1}

            def __getitem__(self, _name):
                return self.database

            def close(self):
                pass

        base = {"subreddit": "Wikipedia", "created_utc": 1000}
        db = Database(submissions=Collection([
            {**base, "id": "a", "title": "Protected page"},
            {**base, "id": "b", "title": "An ongoing article discussion"},
        ]), comments=Collection([
            {**base, "id": "parent", "link_id": "t3_b", "parent_id": "t3_b",
             "body": "Editors debate evidence and inclusion with their colleagues. " * 4},
            {**base, "id": "hit", "link_id": "t3_b", "parent_id": "t1_parent",
             "body": "This page is protected because repeated vandalism makes collaboration difficult."},
            {**base, "id": "sibling", "link_id": "t3_b", "parent_id": "t3_b",
             "body": "Unrelatedsibling discussion."},
        ]))
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            collection = root / "collections/wikipedia"
            collection.mkdir(parents=True)
            (collection / "collection.toml").write_text('mongo_uri="mongodb://fixture"\nmongo_database="reddit"\n')
            (collection / "targets.txt").write_text("wikipedia\n")
            out = root / "output"
            args = argparse.Namespace(out=out, mongo_uri=None, db=None, seed=42, min_tokens=20)
            with patch.object(retrieve, "ROOT", root), patch.object(retrieve, "MongoClient", return_value=Client(db)):
                with contextlib.redirect_stdout(io.StringIO()):
                    retrieve.retrieve(args)
            manifest = json.loads((out / "retrieval.json").read_text())
            self.assertEqual(manifest["matching_threads"], 2)
            self.assertEqual(manifest["excluded_short_threads"], 1)
            documents = [json.loads(line) for line in (out / "documents.jsonl").read_text().splitlines()]
            self.assertEqual(len(documents), 1)
            self.assertEqual(documents[0]["model_records"], 3)
            self.assertEqual(documents[0]["context_records"], 4)
            self.assertNotIn("unrelatedsibling", documents[0]["tokens"])
            self.assertIsNone(manifest["thread_sample_limit"])


if __name__ == "__main__":
    unittest.main()
