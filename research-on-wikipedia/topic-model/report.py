"""Write an Org research report and exportable model-comparison figures."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
import json
from pathlib import Path


def load(path):
    return json.loads(path.read_text())


def date_label(timestamp):
    return datetime.fromtimestamp(float(timestamp), timezone.utc).strftime("%Y-%m-%d") if timestamp else "unknown"


def write_report(corpus_dir: Path, model_dir: Path) -> None:
    if not (model_dir / "complete.json").is_file():
        raise SystemExit("Model run is incomplete; finish fit.jl before reporting.")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    retrieval = load(corpus_dir / "retrieval.json")
    inventory = load(corpus_dir / "inventory.json")
    selection = load(model_dir / "selection.json")
    preprocessing = load(model_dir / "preprocessing.json")
    topics = load(model_dir / "topics.json")
    diagnostics = load(model_dir / "diagnostics.json") if (model_dir / "diagnostics.json").is_file() else None
    label_path = Path(__file__).parent / "interpretation.json"
    labels = load(label_path) if label_path.is_file() else {}
    if labels.get("model_signature") != selection["signature"]:
        labels = {}
    grid = sorted(selection["validation_grid"], key=lambda row: row["topics"])
    documents = [json.loads(line) for line in (corpus_dir / "documents.jsonl").read_text().splitlines()]
    counts = Counter(row["subreddit"] for row in documents)
    with (model_dir / "model-comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(grid[0]))
        writer.writeheader()
        writer.writerows(grid)
    x = [row["topics"] for row in grid]
    y = [row["geometric_mean_perplexity"] for row in grid]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8), constrained_layout=True)
    axes[0].plot(x, y, "o-", color="#21618c")
    axes[0].fill_between(x, [r["seed_min_perplexity"] for r in grid],
                         [r["seed_max_perplexity"] for r in grid], color="#21618c", alpha=0.15)
    axes[0].axvline(selection["selected_topics"], color="#b03a2e", linestyle="--")
    axes[0].set_ylabel("Validation perplexity (lower is better)")
    axes[0].set_title("Band: range across fit seeds")
    axes[1].plot(x, [r["mean_npmi"] for r in grid], "o-", color="#148f77")
    axes[1].set_ylabel("Mean top-10 NPMI coherence")
    axes[2].plot(x, [r["mean_diversity_top25"] for r in grid], "o-", color="#7d3c98")
    axes[2].set_ylabel("Top-25 word diversity")
    for ax in axes:
        ax.set_xlabel("Number of topics")
        ax.set_xticks(x)
        ax.grid(alpha=0.2)
    for extension in ("png", "svg"):
        fig.savefig(model_dir / f"model-comparison.{extension}", dpi=180)
    plt.close(fig)
    used = sum(row["documents_used"] for row in preprocessing["splits"].values())
    dates = [row["created_utc"] for row in documents if row.get("created_utc")]
    test = selection["test_selected_training_model"]["geometric_mean_perplexity"]
    lines = ["#+title: Wikipedia protection policy: exploratory Reddit topics",
             "#+startup: content", "", "* Result and scope",
             f"The selected model has *{selection['selected_topics']} topics*. It minimizes validation",
             "document-completion perplexity averaged on the log scale across fit seeds and token splits.",
             f"Its selected training fit has test perplexity *{test:.2f}* on untouched threads.",
             "This is the best predictive fit within the configured grid and retrieval protocol,",
             "not an estimate of the true number of meanings or a causal test of protection effects.", "",
             f"MongoDB scanning covered {sum(r['records'] for r in inventory):,} records in the reviewed panel.",
             f"It retrieved {retrieval['matching_records']:,} matching records in {retrieval['matching_threads']:,} threads;",
             f"{retrieval['documents']:,} threads met the initial token minimum and {used:,} entered the final refit.",
             f"Observed eligible thread dates: {date_label(min(dates)) if dates else 'unknown'} to "
             f"{date_label(max(dates)) if dates else 'unknown'} (UTC; missing posts use earliest available comment).",
             "All matching dates and eligible threads were included; no size-limited modeling sample was taken.",
             f"Threads without an available submission: {retrieval['missing_submissions']:,}.", "",
             "* Coverage and preprocessing", "| Subreddit | Eligible threads before vocabulary filtering |",
             "|-----------+-----------------------------------------------------|"]
    lines.extend(f"| {sub} | {count} |" for sub, count in counts.most_common())
    lines.extend(["", f"Vocabulary: {preprocessing['vocabulary_size']:,} terms learned from training threads only.",
                  "Terms are lowercase English-oriented tokens with a fixed stoplist and policy phrases.",
                  "URLs, handles, email addresses, quoted blocks, and removed/deleted placeholders are excluded from modeling.",
                  "No automatic language identification or stemming is applied.", "",
                  "| Split | Threads | Tokens | Out-of-vocabulary share before short-document filtering |",
                  "|-------+---------+--------+--------------------------------------------------------|"])
    for split, row in preprocessing["splits"].items():
        lines.append(f"| {split} | {row['documents_used']} | {row['in_vocabulary_tokens']} | {row['oov_fraction_before_filter']:.1%} |")
    lines.extend(["", "* Model comparison", "[[file:model-comparison.png]]", "",
                  "| Topics | Validation perplexity | Seed SD of log likelihood/token | NPMI | Diversity |",
                  "|--------+-----------------------+---------------------------------+------+-----------|"])
    for row in grid:
        lines.append(f"| {row['topics']} | {row['geometric_mean_perplexity']:.2f} | {row['seed_sd_loglik']:.4f} | {row['mean_npmi']:.3f} | {row['mean_diversity_top25']:.3f} |")
    lines.extend(["", "Seed variation describes optimization sensitivity, not a confidence interval.",
                  "The test score belongs to the selected training model. Topic descriptions below use",
                  "a separate refit on all usable threads with the same frozen vocabulary and chosen seed.",
                  "Gibbs traces are saved in runs.json; inspect them before treating the iteration budget as sufficient."])
    if diagnostics:
        lines.extend(["", "Selected-K topic matching against the chosen seed (total variation: zero identical, one disjoint):"])
        for row in diagnostics["topic_matching_across_seeds"]:
            lines.append(f"- Seed {row['seed']}: mean distance {row['mean_distance']:.3f}; maximum {row['maximum_distance']:.3f}.")
        lines.append("These distances and trace summaries are sensitivity diagnostics, not convergence certification.")
    lines.extend(["",
                  "* Topics and reading anchors",
                  "Topic numbers are arbitrary. Mean shares weight each thread equally; the likelihood weights tokens.",
                  "Distinctive words rank 0.6 × log(word probability) + 0.4 × log(lift over corpus frequency).",
                  "These lists and links support human labeling; they are not automatically validated meanings."])
    for topic in sorted(topics, key=lambda row: -row["mean_document_share"]):
        label = labels.get("topics", {}).get(str(topic["topic"]), {})
        label_text = f": {label['label']} (provisional; {label['kind']})" if label else ""
        lines.extend(["", f"** Topic {topic['topic']}{label_text} — mean share {topic['mean_document_share']:.1%}",
                      f"Top words: {', '.join(topic['top_words'])}.",
                      f"Distinctive words: {', '.join(topic['distinctive_words'])}.",
                      f"Top-10 NPMI: {topic['npmi']:.3f}.", "", "Representative threads:"])
        for example in topic["representative_threads"][:5]:
            title = " ".join(example["title"].replace("[", "(").replace("]", ")").split())
            lines.append(f"- [[{example['url']}][{title}]] (r/{example['subreddit']}, share {example['topic_share']:.2f}).")
    lines.extend(["", "* Interpretation in the study",
                  "Read these topics alongside main.org and page-protection-assessments.org. For each topic,",
                  "record the policy mechanism, whose participation is constrained, the harm invoked, and",
                  "whether the speaker describes protection as legitimate, excessive, ineffective, or necessary.",
                  "Treat safeguarding, newcomer exclusion, concentrated authority, and procedural alternatives",
                  "as sensitizing questions from the study, not labels imposed on the fitted topics.",
                  "Read both high-share threads and contrasting cases before naming a topic; preserve mixed cases.", "",
                  "* Retrieval validity and limitations",
                  "This is a lexical candidate corpus. Manual relevance review is not yet complete.",
                  "Use positive-review.jsonl (up to 20 threads per community) and negative-review.jsonl",
                  "(a uniform reservoir of 100 nonmatching records) to audit false positives and possible misses.",
                  "The negative sample is a record-level diagnostic, not a thread-level recall estimate.",
                  "Compare direct policy references with broader editing-access matches in matches.jsonl.",
                  "Internet Archive and software-community matches require explicit Wikipedia context but may",
                  "still refer to other governance problems; inspect their relevance separately.",
                  "Non-English discussions, image-only posts, deleted text, and implicit references can be missed.",
                  "Bag-of-words topics do not resolve negation, irony, or the direction of a speaker's stance.",
                  "Archived Reddit speakers are not a representative sample of Wikipedia editors, and their",
                  "claims about policy are not verified accounts of administrator behavior. Topic prevalence",
                  "does not identify protection's effects on participation, network structure, or article quality.", "",
                  "* Reproducibility",
                  f"Corpus SHA-256: ={retrieval['documents_sha256']}=.",
                  f"Model signature: ={selection['signature']}=.",
                  f"Julia {selection['julia_version']}; {selection['threads']} threads.",
                  "The pinned package revision is recorded in the study's Manifest.toml.",
                  "See retrieval.json, split-membership.json, selection.json, and runs.json for the audit trail.",
                  "Method: [[https://simonesantoni.github.io/TopicModeling.jl/dev/tutorial/#Held-Out-Perplexity][TopicModeling.jl document-completion evaluation]].", ""])
    (model_dir / "report.org").write_text("\n".join(lines), encoding="utf-8")
    print(model_dir / "report.org")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus_dir", type=Path)
    parser.add_argument("--model-dir", type=Path)
    args = parser.parse_args()
    write_report(args.corpus_dir, args.model_dir or args.corpus_dir / "lda")
