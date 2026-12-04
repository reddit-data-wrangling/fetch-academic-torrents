using Test
include("fit.jl")

@testset "Grouped splits and frozen vocabulary" begin
    config = TOML.parsefile(joinpath(@__DIR__, "config.toml"))
    rows = [Dict{String,Any}("thread_id" => string(i), "text_sha256" => string(i),
                            "crosspost_parent" => nothing) for i in 1:50]
    rows[2]["crosspost_parent"] = "t3_1"
    rows[3]["text_sha256"] = rows[2]["text_sha256"]
    rows[4]["title"] = "Can someone please help edit this protected Wikipedia article with factual sources?"
    rows[5]["title"] = "CAN SOMEONE PLEASE HELP EDIT THIS PROTECTED WIKIPEDIA ARTICLE WITH FACTUAL SOURCES!"
    splits, groups = grouped_split(rows, config)
    @test splits[1] == splits[2] == splits[3]
    @test groups[1] == groups[2] == groups[3]
    @test groups[4] == groups[5]
    @test splits == first(grouped_split(rows, config))
    @test Set(splits) == Set(["train", "validation", "test"])
    corpus = project_corpus([["known", "known", "unseen"], ["unseen"]], ["known"])
    @test nterms(corpus) == 1
    @test ntokens(corpus[1]) == 2
    @test isempty(corpus[2])
    invalid = copy(config)
    invalid["test_fraction"] = 0.95
    @test_throws ErrorException validate_config(invalid)
end

@testset "End-to-end synthetic LDA grid, selection, checkpoint, and refit" begin
    mktempdir() do dir
        rng = Xoshiro(91)
        rows = [Dict("thread_id" => string(i), "text_sha256" => string(i),
                     "crosspost_parent" => nothing, "subreddit" => "synthetic",
                     "title" => "Synthetic fixture $i", "url" => "fixture:$i",
                     "tokens" => ["term$(rand(rng, 1:80))" for _ in 1:60]) for i in 1:80]
        open(joinpath(dir, "documents.jsonl"), "w") do io
            for row in rows
                println(io, JSON3.write(row))
            end
        end
        config = TOML.parsefile(joinpath(@__DIR__, "config.toml"))
        config["topics"] = [5, 10]
        config["fit_seeds"] = [11, 22]
        config["validation_token_seeds"] = [1, 2]
        config["test_token_seeds"] = [3, 4]
        config["iterations"] = 20
        config["burnin"] = 5
        config["min_df"] = 1
        config_path = joinpath(dir, "config.toml")
        open(io -> TOML.print(io, config), config_path, "w")
        output = joinpath(dir, "lda")
        run_study(dir, output, config_path)
        result = JSON3.read(read(joinpath(output, "selection.json"), String), Dict{String,Any})
        grid = result["validation_grid"]
        @test result["selected_topics"] == grid[argmin([r["geometric_mean_perplexity"] for r in grid])]["topics"]
        @test isfinite(result["test_selected_training_model"]["geometric_mean_perplexity"])
        @test length(JSON3.read(read(joinpath(output, "runs.json"), String))) == 4
        model = deserialize(joinpath(output, "final-model.jls"))
        @test size(doctopic(model), 1) == 80
        @test all(isapprox.(sum(topicword(model); dims=2), 1; atol=1e-8))
        @test length(readlines(joinpath(output, "document-topics.jsonl"))) == 80
        @test isfile(joinpath(output, "complete.json"))
        # A changed protocol must never silently reuse earlier checkpoints.
        config["eta"] = 0.02
        open(io -> TOML.print(io, config), config_path, "w")
        @test_throws ErrorException run_study(dir, output, config_path)
    end
end
