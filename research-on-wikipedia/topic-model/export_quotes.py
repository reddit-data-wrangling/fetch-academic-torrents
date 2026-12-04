"""Export manually selected, source-verified passages from the retained Reddit archive."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def export(corpus_dir: Path, selection_file: Path) -> None:
    plan = json.loads(selection_file.read_text())
    model_dir = corpus_dir / "lda"
    model = json.loads((model_dir / "selection.json").read_text())
    if model["signature"] != plan["model_signature"]:
        raise ValueError("Quote selection belongs to a different model")
    documents = [json.loads(line) for line in (model_dir / "document-topics.jsonl").read_text().splitlines()]
    by_id = {row["thread_id"]: row for row in documents}
    matches = [json.loads(line) for line in (corpus_dir / "matches.jsonl").read_text().splitlines()]
    matched_ids = {row["fullname"] for row in matches}
    matched_parents = {row["record"].get("parent_id") for row in matches}
    ranks = {k: {row["thread_id"]: rank for rank, row in enumerate(
        sorted(documents, key=lambda row: (-row["theta"][k - 1], row["thread_id"])), 1)}
        for k in {k for section in plan["sections"] for k in section["topics"]}}
    conn = sqlite3.connect(f"file:{(corpus_dir / 'retrieval.sqlite').resolve()}?mode=ro", uri=True)
    records = []
    lines = ["#+title: Representative passages on Wikipedia protection policy",
             "#+date: 2026-09-30", "#+startup: content", "",
             "* Selection and reading conventions",
             plan["selection_method"], "",
             "The topic weights below belong to the entire modeled thread, not the individual quote.",
             f"Rank is among all {len(documents)} modeled threads, ordered by that topic's weight. Topic numbers",
             "refer to the final 50-topic refit. Lower-ranked illustrative cases are identified explicitly.",
             "See [[file:report.org][the full topic report]] for topic labels and word distributions.",
             "These passages document participants' interpretations and disagreements. Their historical",
             "policy descriptions and allegations are not independently verified policy facts.", "",
             "Each quote is one contiguous, verbatim span of its archived source field. Spelling,",
             "punctuation, capitalization, and original Markdown markup are retained; there are no",
             "unmarked omissions or stitched quotations. Author handles are not reproduced.",
             "The JSON companion records source hashes and zero-based Unicode character offsets",
             "[start, end), so every passage can be checked against retrieval.sqlite.", "",
             "Source scope distinguishes records selected for modeling (before text cleaning) from",
             "additional archived context. Neither implies a quote-level topic probability.", "",
             "* Topic coverage", "| Theme | Topics | Reading purpose |",
             "|-------+--------+-----------------|"]
    for section in plan["sections"]:
        lines.append(f"| {section['title']} | {', '.join(map(str, section['topics']))} | {section['purpose']} |")
    for section in plan["sections"]:
        lines.extend(["", f"* {section['title']} — topics {', '.join(map(str, section['topics']))}",
                      section["interpretation"], ""])
        for item in section["passages"]:
            result = conn.execute("SELECT thread, payload FROM records WHERE fullname=?", (item["fullname"],)).fetchone()
            if result is None:
                raise ValueError(f"Missing source {item['fullname']}")
            tid, payload = result
            source = json.loads(payload)
            text = source[item["field"]]
            if digest(text) != item["field_sha256"]:
                raise ValueError(f"Source changed: {item['fullname']}")
            start, end = item["start"], item["end"]
            if not 0 <= start < end <= len(text):
                raise ValueError(f"Invalid span: {item['id']}")
            quote = text[start:end]
            if digest(quote) != item["quote_sha256"]:
                raise ValueError(f"Quote changed: {item['id']}")
            if tid not in by_id:
                raise ValueError(f"Thread not modeled: {tid}")
            base_url = f"https://www.reddit.com/r/{source['subreddit']}/comments/{tid}/"
            url = base_url if source["kind"] == "submissions" else base_url + f"comment/{source['id']}/"
            day = datetime.fromtimestamp(float(source["created_utc"]), timezone.utc).date().isoformat()
            weights = {str(k): {"weight": by_id[tid]["theta"][k - 1], "rank": ranks[k][tid]}
                       for k in section["topics"]}
            support = "; ".join(f"T{k}: {v['weight']:.1%}, rank {v['rank']}/{len(documents)}" for k, v in weights.items())
            in_model = (source["kind"] == "submissions" or "t3_" + tid in matched_ids or
                        item["fullname"] in matched_ids | matched_parents)
            scope = "Selected for modeling before cleaning" if in_model else "Additional archived context"
            thread_post = conn.execute("SELECT payload FROM records WHERE fullname=?", ("t3_" + tid,)).fetchone()
            title = json.loads(thread_post[0]).get("title", "") if thread_post else "[submission unavailable]"
            row = {**item, "section": section["title"], "topics": section["topics"], "quote": quote,
                   "thread_id": tid, "thread_title": title, "subreddit": source["subreddit"],
                   "source_kind": source["kind"], "parent_id": source.get("parent_id"),
                   "created_utc": source["created_utc"], "date_utc": day, "url": url,
                   "source_selected_for_modeling": in_model,
                   "topic_support": weights, "model_signature": model["signature"]}
            records.append(row)
            lines.extend([f"** {item['id']}. {item['role']}", item["context"], "",
                          f"Source: [[{url}][{item['fullname']}]]; r/{source['subreddit']}; {day} UTC.",
                          f"Thread: {title}", f"Model support: {support}.", f"Source scope: {scope}.", "",
                          "#+begin_quote", quote, "#+end_quote", "",
                          f"Why selected: {item['rationale']}", ""])
    conn.close()
    lines.extend(["* Suggested use in the paper",
                  "Use paired exchanges to show competing meanings: protection can preserve integrity,",
                  "limit access, redirect participation, or be perceived as preserving a preferred version.",
                  "Code the mechanism, claimed harm, affected contribution, justification, and requested",
                  "remedy separately. Avoid presenting a participant's account as an established policy",
                  "rule or combining speakers into a single consensus position.", "",
                  f"Selected {len(records)} passages from {len({r['thread_id'] for r in records})} threads.",
                  f"Model signature: ={model['signature']}=.", ""])
    output = model_dir / "representative-excerpts.org"
    output.write_text("\n".join(lines), encoding="utf-8")
    (model_dir / "representative-excerpts.json").write_text(
        json.dumps({"selection_method": plan["selection_method"], "model_signature": model["signature"],
                    "passages": records}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(records)} verbatim passages from {len({r['thread_id'] for r in records})} threads: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus_dir", type=Path)
    parser.add_argument("--selection", type=Path, default=Path(__file__).with_name("quote-selection.json"))
    args = parser.parse_args()
    export(args.corpus_dir, args.selection)
