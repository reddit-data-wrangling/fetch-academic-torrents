# Post-fit sensitivity diagnostics; these do not change model selection.
using TopicModeling, Serialization, JSON3, Statistics

directory = isempty(ARGS) ? joinpath(@__DIR__, "../../data/derived/wikipedia-protection/lda") : ARGS[1]
selection = JSON3.read(read(joinpath(directory, "selection.json"), String), Dict{String,Any})
runs = JSON3.read(read(joinpath(directory, "runs.json"), String), Vector{Dict{String,Any}})
k = selection["selected_topics"]
kruns = filter(r -> r["topics"] == k, runs)
reference = deserialize(joinpath(directory, "selected-training-model.jls"))
stability = [begin
    other = deserialize(joinpath(directory, r["checkpoint"]))
    permutation, distances = match_topics(topicword(reference), topicword(other))
    Dict("seed" => r["seed"], "matched_topics" => permutation,
         "topic_total_variation_distances" => distances,
         "mean_distance" => mean(distances), "maximum_distance" => maximum(distances))
    end for r in kruns if r["seed"] != selection["selected_seed"]]
traces = [Dict("seed" => r["seed"], "first" => first(r["trace"]), "last" => last(r["trace"]),
               "last_five_range" => maximum(last(r["trace"], 5)) - minimum(last(r["trace"], 5))) for r in kruns]
result = Dict("selected_topics" => k, "reference_seed" => selection["selected_seed"],
              "topic_matching_across_seeds" => stability, "gibbs_objective_traces" => traces,
              "note" => "Total variation ranges from 0 (identical topic distributions) to 1 (disjoint). Topic matching and trace ranges are sensitivity diagnostics, not proof of MCMC convergence.")
open(joinpath(directory, "diagnostics.json"), "w") do io
    JSON3.pretty(io, result)
    println(io)
end
println(joinpath(directory, "diagnostics.json"))
