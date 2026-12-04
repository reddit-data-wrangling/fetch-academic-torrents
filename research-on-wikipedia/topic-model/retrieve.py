"""Read MongoDB Wikipedia holdings and export an auditable protection-policy corpus."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import html
import json
import os
from pathlib import Path
import random
import re
import sqlite3
import tomllib
from urllib.parse import unquote

from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "data/derived/wikipedia-protection"
CORE = {"wikipedia", "wikimedia", "wikipedians", "wikipediavandalism",
        "wikipediamemes", "creepywikipedia", "wikipediarandomness"}
WIKI = re.compile(r"\b(?:wikipedia|wikimedia|wikipedian\w*|wp:(?:pp|rfpp|ecp|semi))\b", re.I)
RULES = {
    "protection_type": r"\b(?:semi[\s-]?protect\w*|full[\s-]protect\w*|extended[\s-]confirmed|pending[\s-]changes|autoconfirmed|move[\s-]protection|creation[\s-]protection|cascade?\s+protection|cascading\s+protection)\b",
    "policy_reference": r"\b(?:wp:(?:pp|rfpp|ecp|semi)|wikipedia:protection|protection\s+policy|requests?\s+for\s+(?:page\s+)?protection)\b",
    "page_restriction": r"\b(?:pages?|articles?)\b(?:\W+\w+){0,5}\W+(?:protected|locked|unprotected|unlocked|protection|protecting|locking)\b|\b(?:protect(?:ed|ing|ion)?|unprotect(?:ed|ing)?|lock(?:ed|ing)?|unlock(?:ed|ing)?)\b(?:\W+\w+){0,5}\W+(?:pages?|articles?)\b",
    "editing_restriction": r"\bedit(?:ing|s)?\b.{0,45}\b(?:restricted|restrictions?|locked|protection|protected)\b|\b(?:restricted|restrictions?|locked|protection|protected)\b.{0,45}\bedit(?:ing|s)?\b",
    "eligibility_threshold": r"\b(?:30\s*/\s*500|500\s+edits?|four\s+days?\s+and\s+(?:ten|10)\s+edits?)\b",
    "edit_access": r"\b(?:can(?:not|'t|’t)|unable\s+to|not\s+allowed\s+to)\s+edit\b|\bedit(?:ing)?\s+(?:requests?|restrictions?|permissions?|privileges?)\b|\b(?:unprotect\w*|un[\s-]?lock\w*)\b.{0,60}\b(?:page|article)\b",
}
PATTERNS = {key: re.compile(value, re.I) for key, value in RULES.items()}
ACCESS_EVIDENCE = re.compile(r"\b(?:protect\w*|lock\w*|autoconfirmed|confirmed|500)\b", re.I)
OTHER_WIKI = re.compile(r"(?:fandom|wikia)\.com", re.I)
URL = re.compile(r"https?://[^\s<>)]+", re.I)
FIELDS = {key: 1 for key in ("id", "subreddit", "created_utc", "title", "selftext",
          "body", "url", "permalink", "link_id", "parent_id", "crosspost_parent", "author")}
FIELDS["_id"] = 0
EMPTY = {"[removed]", "[deleted]", ""}
PHRASES = {
    r"extended[\s-]confirmed": "extended_confirmed",
    r"semi[\s-]?protect(?:ed|ion|ing)?": "semi_protection",
    r"full[\s-]protect(?:ed|ion|ing)?": "full_protection",
    r"pending[\s-]changes": "pending_changes",
    r"talk[\s-]pages?": "talk_page",
    r"edit[\s-]wars?|edit[\s-]warring": "edit_war",
    r"edit[\s-]requests?": "edit_request",
    r"page[\s-]protection": "page_protection",
    r"30\s*/\s*500|500\s+edits?": "edit_threshold_500",
}


def clean_text(value: str, *, modeling: bool = False) -> str:
    text = html.unescape(value or "")
    if text.strip().lower() in EMPTY:
        return ""
    if modeling:
        text = re.sub(r"(?m)^\s*>.*$", " ", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"https?://\S+|/?[ru]/[\w-]+", " ", text)
        text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[a-z]+\b", " ", text, flags=re.I)
    return " ".join(text.split()) if modeling else text.strip()


def record_text(record: dict, kind: str) -> str:
    fields = ("title", "selftext") if kind == "submissions" else ("body",)
    return " ".join(clean_text(record.get(field, "")) for field in fields).strip()


def matching_rules(record: dict, kind: str) -> list[str]:
    if str(record.get("author", "")).lower() in {"automoderator", "wikipedia_answer_bot"}:
        return []
    text = record_text(record, kind)
    raw = text + " " + str(record.get("url", ""))
    wiki_context = WIKI.search(unquote(raw))
    if record.get("subreddit", "").lower() not in CORE and not wiki_context:
        return []
    if OTHER_WIKI.search(raw) and not wiki_context:
        return []
    def policy_url(match):
        url = unquote(match.group())
        if re.match(r"https?://(?:[\w-]+\.)?wikipedia\.org/", url, re.I):
            # Only policy namespace URL paths count as lexical evidence; other links
            # establish Wikipedia context without importing arbitrary slug words.
            return " " + (url if "wikipedia:" in url.lower() else "wikipedia") + " "
        return " "
    search = " ".join(URL.sub(policy_url, raw).replace("_", " ").split())
    search = re.sub(r"\bachievement\s+unlocked\b", "achievement", search, flags=re.I)
    rules = [name for name, pattern in PATTERNS.items() if pattern.search(search)
             and (name != "edit_access" or ACCESS_EVIDENCE.search(search))]
    if "eligibility_threshold" in rules and re.search(r"\bwikipedia\s+library\b", search, re.I):
        if not re.search(r"\b(?:protect\w*|lock\w*)\b", search, re.I):
            rules.remove("eligibility_threshold")
    return rules


def tokenize(text: str, stopwords: set[str]) -> list[str]:
    text = clean_text(text, modeling=True).lower()
    for phrase, replacement in PHRASES.items():
        text = re.sub(r"\b(?:" + phrase + r")\b", replacement, text)
    return [word for word in re.findall(r"[a-z]+(?:_[a-z0-9]+)*", text)
            if len(word) >= 3 and word not in stopwords]


def thread_id(record: dict, kind: str) -> str | None:
    value = record.get("id") if kind == "submissions" else record.get("link_id")
    if not value:
        return None
    return str(value).removeprefix("t3_")


def public_record(record: dict, kind: str) -> dict:
    result = {key: value for key, value in record.items() if FIELDS.get(key) == 1 and key != "author"}
    result["kind"] = kind
    return result


def reservoir_add(sample: list, item: dict, seen: int, size: int, rng: random.Random) -> None:
    if len(sample) < size:
        sample.append(item)
    else:
        index = rng.randrange(seen)
        if index < size:
            sample[index] = item


def focused_records(records: list[dict], matched_ids: set[str]) -> list[dict]:
    posts = [r for r in records if r["kind"] == "submissions"]
    if any("t3_" + r["id"] in matched_ids for r in posts):
        return records
    parents = {r.get("parent_id") for r in records if "t1_" + r["id"] in matched_ids}
    return [r for r in records if r["kind"] == "submissions" or
            "t1_" + r["id"] in matched_ids | parents]


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows) -> None:
    with path.open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def retrieve(args) -> None:
    if args.out.exists() and any(args.out.iterdir()):
        raise SystemExit("Output directory is not empty; choose a new --out to preserve prior runs.")
    config = tomllib.loads((ROOT / "collections/wikipedia/collection.toml").read_text())
    uri = args.mongo_uri or os.environ.get("MONGO_URI") or config["mongo_uri"]
    database = args.db or config["mongo_database"]
    targets = [line.strip() for line in (ROOT / "collections/wikipedia/targets.txt").read_text().splitlines()
               if line.strip() and not line.lstrip().startswith("#")]
    client = MongoClient(uri, serverSelectionTimeoutMS=5000, appname="wikipedia-protection-readonly")
    client.admin.command("ping")
    args.out.mkdir(parents=True, exist_ok=True)
    db = client[database]
    cache = sqlite3.connect(args.out / "retrieval.sqlite")
    cache.execute("CREATE TABLE records (fullname TEXT PRIMARY KEY, thread TEXT, payload TEXT)")
    cache.execute("CREATE INDEX by_thread ON records(thread)")
    matched: dict[str, dict] = {}
    candidate_ids: set[str] = set()
    inventory = []
    negative_sample: list[dict] = []
    rng = random.Random(args.seed)
    negative_count = 0
    started = datetime.now(timezone.utc).isoformat()
    actual_names = {}
    for kind in ("submissions", "comments"):
        names = db[kind].distinct("subreddit", maxTimeMS=120000)
        actual_names[kind] = sorted(n for n in names if isinstance(n, str) and n.lower() in {t.lower() for t in targets})
        for target in targets:
            variants = [name for name in actual_names[kind] if name.lower() == target.lower()]
            count = hits = 0
            earliest = latest = None
            query = {"subreddit": {"$in": variants}}
            for record in db[kind].find(query, FIELDS).batch_size(2000):
                count += 1
                timestamp = record.get("created_utc")
                if timestamp is not None:
                    timestamp = int(float(timestamp))
                    earliest = timestamp if earliest is None else min(earliest, timestamp)
                    latest = timestamp if latest is None else max(latest, timestamp)
                reasons = matching_rules(record, kind)
                tid = thread_id(record, kind)
                clean = public_record(record, kind)
                if reasons and tid:
                    hits += 1
                    fullname = ("t3_" if kind == "submissions" else "t1_") + record["id"]
                    matched[fullname] = {"fullname": fullname, "thread_id": tid, "rules": reasons,
                                         "record": clean}
                    candidate_ids.add(tid)
                    cache.execute("INSERT OR REPLACE INTO records VALUES (?, ?, ?)",
                                  (fullname, tid, json.dumps(clean)))
                elif record_text(record, kind):
                    negative_count += 1
                    reservoir_add(negative_sample, clean, negative_count, 100, rng)
            inventory.append({"subreddit": target, "kind": kind, "mongo_spellings": variants,
                              "records": count, "matching_records": hits,
                              "earliest_utc": earliest, "latest_utc": latest})
            cache.commit()
            print(f"{kind} r/{target}: {count:,} records; {hits:,} matches", flush=True)
    if not candidate_ids:
        write_json(args.out / "inventory.json", inventory)
        raise SystemExit("No matching threads; inspect the inventory and retrieval rules.")

    # Indexed post lookup, then one scoped comment scan: no production index changes.
    ids = sorted(candidate_ids)
    for offset in range(0, len(ids), 500):
        query = {"id": {"$in": ids[offset:offset + 500]}, "subreddit": {"$in": actual_names["submissions"]}}
        for record in db.submissions.find(query, FIELDS):
            cache.execute("INSERT OR REPLACE INTO records VALUES (?, ?, ?)",
                          ("t3_" + record["id"], record["id"], json.dumps(public_record(record, "submissions"))))
    context_count = 0
    for record in db.comments.find({"subreddit": {"$in": actual_names["comments"]}}, FIELDS).batch_size(2000):
        tid = thread_id(record, "comments")
        if tid in candidate_ids:
            if str(record.get("author", "")).lower() in {"automoderator", "wikipedia_answer_bot"}:
                continue
            cache.execute("INSERT OR REPLACE INTO records VALUES (?, ?, ?)",
                          ("t1_" + record["id"], tid, json.dumps(public_record(record, "comments"))))
            context_count += 1
            if context_count % 10000 == 0:
                cache.commit()
    cache.commit()
    stopwords = set((Path(__file__).parent / "stopwords.txt").read_text().split())
    documents, exclusions, review = [], [], []
    missing_posts = 0
    matched_ids = set(matched)
    with (args.out / "threads.jsonl").open("w", encoding="utf-8") as thread_stream:
        for tid in ids:
            records = [json.loads(row[0]) for row in cache.execute("SELECT payload FROM records WHERE thread=?", (tid,))]
            records.sort(key=lambda r: (r["kind"] != "submissions", float(r.get("created_utc", 0)), r["id"]))
            post = next((r for r in records if r["kind"] == "submissions"), None)
            missing_posts += post is None
            selected = focused_records(records, matched_ids)
            texts = list(dict.fromkeys(record_text(r, r["kind"]) for r in selected))
            text = "\n\n".join(t for t in texts if t)
            tokens = tokenize(text, stopwords)
            anchor = post or records[0]
            metadata = {"thread_id": tid, "subreddit": anchor["subreddit"],
                        "created_utc": anchor.get("created_utc"),
                        "title": (post or {}).get("title", "[submission unavailable]"),
                        "url": f"https://www.reddit.com/comments/{tid}/",
                        "crosspost_parent": (post or {}).get("crosspost_parent"),
                        "missing_submission": post is None, "context_records": len(records),
                        "model_records": len(selected), "token_count": len(tokens),
                        "text_sha256": hashlib.sha256(" ".join(tokens).encode()).hexdigest()}
            thread_stream.write(json.dumps({**metadata, "records": records}) + "\n")
            review.append({**metadata, "relevance": "", "notes": ""})
            if len(tokens) < args.min_tokens:
                exclusions.append({**metadata, "reason": "fewer_than_minimum_tokens"})
            else:
                documents.append({**metadata, "tokens": tokens})
    write_jsonl(args.out / "documents.jsonl", documents)
    write_jsonl(args.out / "matches.jsonl", (matched[key] for key in sorted(matched)))
    write_jsonl(args.out / "excluded.jsonl", exclusions)
    write_jsonl(args.out / "negative-review.jsonl", negative_sample)
    # A reproducible, subreddit-stratified reading sample; fitting uses every eligible thread.
    review_sample = []
    for sub in sorted({row["subreddit"] for row in review}):
        rows = [row for row in review if row["subreddit"] == sub]
        review_sample.extend(rng.sample(rows, min(20, len(rows))))
    write_jsonl(args.out / "positive-review.jsonl", review_sample)
    write_json(args.out / "inventory.json", inventory)
    manifest = {"started_utc": started, "finished_utc": datetime.now(timezone.utc).isoformat(),
                "source": "MongoDB", "database": database, "targets": targets,
                "date_filter": None, "thread_sample_limit": None, "seed": args.seed,
                "retrieval_rules": RULES, "core_subreddits": sorted(CORE),
                "edit_access_requires": ACCESS_EVIDENCE.pattern,
                "other_wiki_exclusion": OTHER_WIKI.pattern,
                "url_evidence": "Wikipedia policy-namespace URLs only; other URL paths removed",
                "negative_contexts": ["achievement unlocked", "500 edits for Wikipedia Library without protection/locking"],
                "documents": len(documents), "matching_threads": len(ids),
                "matching_records": len(matched), "excluded_short_threads": len(exclusions),
                "missing_submissions": missing_posts, "context_comments": context_count,
                "minimum_tokens": args.min_tokens, "manual_relevance_review_complete": False,
                "documents_sha256": hashlib.sha256((args.out / "documents.jsonl").read_bytes()).hexdigest(),
                "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "stopwords_sha256": hashlib.sha256((Path(__file__).parent / "stopwords.txt").read_bytes()).hexdigest()}
    write_json(args.out / "retrieval.json", manifest)
    cache.close()
    client.close()
    print(json.dumps(manifest, indent=2), flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mongo-uri", help="Defaults to MONGO_URI or the Wikipedia manifest")
    parser.add_argument("--db")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--seed", type=int, default=20260930)
    parser.add_argument("--min-tokens", type=int, default=20)
    args = parser.parse_args()
    if args.min_tokens < 2:
        parser.error("--min-tokens must be at least 2")
    retrieve(args)


if __name__ == "__main__":
    main()
