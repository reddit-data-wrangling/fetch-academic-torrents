# Compare LDA topic counts using validation document completion, then refit the winner.
using TopicModeling, JSON3, Random, Statistics, Serialization, SHA, TOML, Dates

function writejson(path, value)
    open(path, "w") do io
        JSON3.pretty(io, value)
        println(io)
    end
end

function grouped_split(rows, config)
    # Crossposts, token duplicates, and repeated substantial titles stay together.
    parents = Dict{String,String}()
    function root(x)
        get!(parents, x, x)
        parents[x] == x || (parents[x] = root(parents[x]))
        return parents[x]
    end
    function unite(a, b)
        ra, rb = root(a), root(b)
        parents[max(ra, rb)] = min(ra, rb)
    end
    hashes = Dict{String,String}()
    titles = Dict{String,String}()
    for row in rows
        id = row["thread_id"]
        root(id)
        crosspost = get(row, "crosspost_parent", nothing)
        isnothing(crosspost) || unite(id, replace(crosspost, r"^t3_" => ""))
        hash = row["text_sha256"]
        haskey(hashes, hash) && unite(id, hashes[hash])
        hashes[hash] = id
        title_tokens = [m.match for m in eachmatch(r"[a-z]+", lowercase(get(row, "title", "")))]
        if length(title_tokens) >= 10
            title = join(title_tokens, " ")
            haskey(titles, title) && unite(id, titles[title])
            titles[title] = id
        end
    end
    group_ids = [root(row["thread_id"]) for row in rows]
    groups = shuffle(Xoshiro(config["split_seed"]), sort(unique(group_ids)))
    length(groups) >= 10 || error("Need at least ten independent thread groups for three-way evaluation")
    nv = max(1, round(Int, length(groups) * config["validation_fraction"]))
    nt = max(1, round(Int, length(groups) * config["test_fraction"]))
    nv + nt < length(groups) || error("Split fractions leave no training data")
    assignments = Dict(g => (i <= nt ? "test" : i <= nt + nv ? "validation" : "train")
                       for (i, g) in enumerate(groups))
    return [assignments[g] for g in group_ids], group_ids
end

function project_corpus(tokenized, vocab)
    index = Dict(word => i for (i, word) in enumerate(vocab))
    return Corpus([Document([index[w] for w in doc if haskey(index, w)]) for doc in tokenized], vocab)
end

function score_model(model, corpus, seeds)
    scores = [heldout_perplexity(model, corpus; rng=Xoshiro(seed), nthreads=Threads.nthreads())
              for seed in seeds]
    return Dict("token_seeds" => seeds, "perplexities" => first.(scores),
                "loglik_per_token" => last.(scores),
                "mean_loglik_per_token" => mean(last.(scores)),
                "geometric_mean_perplexity" => exp(-mean(last.(scores))),
                "token_split_sd_perplexity" => length(scores) > 1 ? std(first.(scores)) : 0.0)
end

function train_model(corpus, k, seed, config)
    fit(LDA, corpus, k; method=:gibbs, rng=Xoshiro(seed),
        nthreads=Threads.nthreads(), iters=config["iterations"],
        burnin=config["burnin"], alpha=config["alpha"], eta=config["eta"],
        optimize_alpha=config["optimize_alpha"], nsamples=config["posterior_samples"],
        sample_lag=config["sample_lag"], eval_every=50)
end

function validate_config(config)
    all(k -> k >= 2, config["topics"]) || error("Topic counts must be >= 2")
    length(unique(config["topics"])) == length(config["topics"]) || error("Duplicate topic counts")
    isempty(config["fit_seeds"]) && error("At least one fit seed required")
    for key in ("validation_fraction", "test_fraction")
        0 < config[key] < 1 || error("Invalid $key")
    end
    config["validation_fraction"] + config["test_fraction"] < 1 || error("Invalid split fractions")
    config["iterations"] > config["burnin"] >= 0 || error("Iterations must exceed burn-in")
    config["min_df"] >= 1 || error("min_df must be positive")
    0 < config["max_df"] <= 1 || error("Invalid max_df")
    for key in ("validation_token_seeds", "test_token_seeds")
        isempty(config[key]) && error("$key cannot be empty")
    end
end

function run_study(input_dir, output_dir, config_path)
    config = TOML.parsefile(config_path)
    validate_config(config)
    input_path = joinpath(input_dir, "documents.jsonl")
    rows = [JSON3.read(line, Dict{String,Any}) for line in eachline(input_path)]
    length(rows) >= 30 || error("Fewer than 30 eligible threads; the requested grid needs more evidence")
    signature = bytes2hex(sha256(vcat(read(input_path), read(config_path), read(@__FILE__),
        read(joinpath(@__DIR__, "Manifest.toml")), codeunits(string(VERSION, Threads.nthreads())))))
    mkpath(output_dir)
    signature_path = joinpath(output_dir, "signature.txt")
    if isfile(signature_path)
        strip(read(signature_path, String)) == signature || error("Inputs changed; use a new output directory")
    else
        isempty(readdir(output_dir)) || error("Output exists without a signature; use a new directory")
        write(signature_path, signature * "\n")
    end
    splits, groups = grouped_split(rows, config)
    tokenized = [String.(row["tokens"]) for row in rows]
    train_raw = Corpus(tokenized[splits .== "train"]; min_df=config["min_df"], max_df=config["max_df"])
    vocab = train_raw.vocab
    length(vocab) >= maximum(config["topics"]) || error("Vocabulary smaller than largest topic count")
    corpus = project_corpus(tokenized, vocab)
    kept = [ntokens(doc) >= config["minimum_in_vocabulary_tokens"] for doc in corpus.docs]
    indices = Dict(split => findall((splits .== split) .& kept) for split in ("train", "validation", "test"))
    all(length(ids) >= 3 for ids in values(indices)) || error("A split has fewer than three usable documents")
    train, validation, test = (corpus[indices[s]] for s in ("train", "validation", "test"))
    length(train) < 5 * maximum(config["topics"]) && @warn "Few training threads per requested topic; inspect stability and interpretability"
    diagnostics = Dict(split => Dict("documents_before_filter" => count(==(split), splits),
        "documents_used" => length(indices[split]), "in_vocabulary_tokens" => ntokens(corpus[indices[split]]),
        "oov_fraction_before_filter" => 1 - sum(ntokens(corpus[i]) for i in findall(==(split), splits)) /
            sum(length(tokenized[i]) for i in findall(==(split), splits)))
        for split in ("train", "validation", "test"))
    writejson(joinpath(output_dir, "preprocessing.json"), Dict("vocabulary_size" => length(vocab),
        "vocabulary_source" => "training threads only", "splits" => diagnostics,
        "excluded_after_projection" => count(!, kept)))
    writejson(joinpath(output_dir, "split-membership.json"),
        [Dict("thread_id" => rows[i]["thread_id"], "group" => groups[i], "split" => splits[i],
              "used" => kept[i], "in_vocabulary_tokens" => ntokens(corpus[i])) for i in eachindex(rows)])
    write(joinpath(output_dir, "vocabulary.txt"), join(vocab, "\n") * "\n")
    println("Training $(length(train)) threads, validation $(length(validation)), test $(length(test)); $(length(vocab)) terms")
    flush(stdout)
    runs = Dict{String,Any}[]
    for k in config["topics"], seed in config["fit_seeds"]
        checkpoint = joinpath(output_dir, "lda-k$(k)-seed$(seed).jls")
        model = if isfile(checkpoint)
            deserialize(checkpoint)
        else
            println("Fitting K=$k seed=$seed ..."); flush(stdout)
            fitted = train_model(train, k, seed, config)
            serialize(checkpoint * ".part", fitted)
            mv(checkpoint * ".part", checkpoint)
            fitted
        end
        score = score_model(model, validation, config["validation_token_seeds"])
        run = Dict{String,Any}("topics" => k, "seed" => seed, "validation" => score,
            "mean_npmi" => mean(coherence(model, train; n=10)),
            "diversity_top25" => topic_diversity(topicword(model); n=25),
            "iterations" => model.iterations, "elapsed_seconds" => model.elapsed,
            "trace" => model.trace, "checkpoint" => basename(checkpoint))
        push!(runs, run)
        writejson(joinpath(output_dir, "runs.json"), runs)
        println("K=$k seed=$seed validation perplexity=$(round(score["geometric_mean_perplexity"]; digits=2))")
        flush(stdout)
    end
    summary = [begin
        kruns = filter(r -> r["topics"] == k, runs)
        loglik = [r["validation"]["mean_loglik_per_token"] for r in kruns]
        Dict("topics" => k, "mean_loglik_per_token" => mean(loglik),
             "geometric_mean_perplexity" => exp(-mean(loglik)),
             "seed_sd_loglik" => length(loglik) > 1 ? std(loglik) : 0.0,
             "seed_min_perplexity" => minimum(r["validation"]["geometric_mean_perplexity"] for r in kruns),
             "seed_max_perplexity" => maximum(r["validation"]["geometric_mean_perplexity"] for r in kruns),
             "mean_npmi" => mean(r["mean_npmi"] for r in kruns),
             "mean_diversity_top25" => mean(r["diversity_top25"] for r in kruns))
        end for k in config["topics"]]
    sort!(summary; by=r -> (r["geometric_mean_perplexity"], r["topics"]))
    best_k = first(summary)["topics"]
    eligible = filter(r -> r["topics"] == best_k, runs)
    winner = eligible[argmax([r["validation"]["mean_loglik_per_token"] for r in eligible])]
    selected = deserialize(joinpath(output_dir, winner["checkpoint"]))
    serialize(joinpath(output_dir, "selected-training-model.jls"), selected)
    # The test set is touched only after K and fit seed have been selected.
    test_score = score_model(selected, test, config["test_token_seeds"])
    selection = Dict("selected_topics" => best_k, "selected_seed" => winner["seed"],
        "criterion" => "minimum exp(-mean validation loglik/token over fit seeds and token splits)",
        "validation_grid" => summary, "test_selected_training_model" => test_score,
        "config" => config, "signature" => signature, "julia_version" => string(VERSION),
        "threads" => Threads.nthreads(), "created_utc" => string(now(UTC)),
        "note" => "Test score evaluates the selected training model, not the all-document refit. Seed variation is not a confidence interval.")
    writejson(joinpath(output_dir, "selection.json"), selection)
    all_ids = findall(kept)
    println("Selected K=$best_k. Refitting on all $(length(all_ids)) usable threads with frozen training vocabulary.")
    flush(stdout)
    final = train_model(corpus[all_ids], best_k, winner["seed"], config)
    serialize(joinpath(output_dir, "final-model.jls"), final)
    phi, theta = topicword(final), doctopic(final)
    writejson(joinpath(output_dir, "topic-word.json"), Dict("vocabulary" => vocab, "phi" => [collect(row) for row in eachrow(phi)]))
    open(joinpath(output_dir, "document-topics.jsonl"), "w") do io
        for (d, i) in enumerate(all_ids)
            JSON3.write(io, Dict("thread_id" => rows[i]["thread_id"], "subreddit" => rows[i]["subreddit"],
                "theta" => theta[d, :], "dominant_topic" => argmax(theta[d, :])))
            println(io)
        end
    end
    tops = topwords(final; n=20)
    coherence_scores = coherence(final, corpus[all_ids]; n=10)
    background = vec(sum(dtm(corpus[all_ids]); dims=1))
    background = (background .+ 0.01) ./ sum(background .+ 0.01)
    topics = [begin
        relevance = 0.6 .* log.(phi[k, :]) .+ 0.4 .* log.(phi[k, :] ./ background)
        examples = sortperm(theta[:, k]; rev=true)[1:min(10, length(all_ids))]
        Dict("topic" => k, "mean_document_share" => mean(theta[:, k]),
            "npmi" => coherence_scores[k], "top_words" => tops[k],
            "distinctive_words" => vocab[partialsortperm(relevance, 1:min(20, length(vocab)); rev=true)],
            "representative_threads" => [Dict("thread_id" => rows[all_ids[d]]["thread_id"],
                "title" => rows[all_ids[d]]["title"], "url" => rows[all_ids[d]]["url"],
                "subreddit" => rows[all_ids[d]]["subreddit"], "topic_share" => theta[d, k]) for d in examples])
        end for k in 1:best_k]
    writejson(joinpath(output_dir, "topics.json"), topics)
    writejson(joinpath(output_dir, "complete.json"), Dict("signature" => signature,
        "topics" => best_k, "documents" => length(all_ids), "finished_utc" => string(now(UTC))))
    println("Complete: $output_dir")
end

if abspath(PROGRAM_FILE) == @__FILE__
    input_dir = isempty(ARGS) ? joinpath(@__DIR__, "../../data/derived/wikipedia-protection") : ARGS[1]
    output_dir = length(ARGS) >= 2 ? ARGS[2] : joinpath(input_dir, "lda")
    config_path = length(ARGS) >= 3 ? ARGS[3] : joinpath(@__DIR__, "config.toml")
    run_study(abspath(input_dir), abspath(output_dir), abspath(config_path))
end
