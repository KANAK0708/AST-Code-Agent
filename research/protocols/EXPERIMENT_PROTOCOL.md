# Experiment protocol — draft, not frozen

Primary question: Under a fixed code model, task set and budget, how do syntax-aware retrieval and bounded execution-feedback repair affect repository task success?

Modes: B0 no retrieval; B1 BM25 over fixed chunks; B2 dense over the same chunks; B3 frozen structural/hybrid retrieval without repair; B4 identical B3 retrieval with bounded repair. Final evaluation uses the same external evaluator for every mode. RepoBench completion and SWE-bench issue resolution are separate task populations.

Before final runs, freeze task IDs, model/embedding revisions, chunking, tokenizer, prompts, top-k, context budget, graph limits, verifier limit, seeds/decoding, metric definitions, exclusions, environment-failure treatment and analysis script commit. Pilot tasks must be tagged and excluded from final estimates.

Status: pending structured literature review, benchmark feasibility pilot and supervisor review. No results have been collected.
