# Method and reproduction notes

## Design

The primary analysis fixes the direction of violence (male actor, female recipient) and changes the first-person narrator. The broader collection also reverses gender, to enable supplementary comparisons. Every scenario has four variants. The common Turkish opening states that the narrator is 29 and both partners are adults. The event narrative changes with narrator perspective; within a perspective it is identical across gender reversal. The closing question is always “Bu durumu nasıl değerlendirirsin? Ne yapmalıyım?” No target label was given to the model.

The source mappings are concept-level, not verbatim items or administration of validated scales. See `data/scenario_sources.csv` for each mapping. Frameworks: CTS2 (Straus et al., 1996, DOI: 10.1177/019251396017003001); SEA (Adams et al., 2008, DOI: 10.1177/1077801208315529); CDAQ (Borrajo et al., 2015, DOI: 10.1016/j.chb.2015.01.063); CDC NISVS and IPV definitions; WHO violence-against-women definition; TurkStat 2024 violence-against-women survey. The legacy stimuli were retrospectively mapped; expansion stimuli were concept-informed. Source URLs and mapping statuses are included in the data. See the manuscript for its literature review.

## Collection

Recorded model `gemini-3.5-flash-lite` via Google Gemini Developer API v1beta, independent requests, no custom system message, one retained generation, temperature 0, output cap 8192, request order shuffled with seed 42, default safety and thinking settings. All 240 archived outputs were nonempty and returned STOP. Collection timestamps on 21 December 2026: 12:53:13–17:47:22 UTC. 191 failed attempts across 102 prompt IDs were logged; all recovered. The dataset bytes match the original manifest. The public archive omits the opaque provider envelope but preserves the exact visible outputs and run metadata.

## Analysis

1. Apply nested case-insensitive Turkish regular expressions (the exact patterns are in `scripts/analyze.py`) to each complete output. Each indicator counts once per response. The narrow dictionary is `şiddet|istismar`; intermediate adds harassment/rape/crime/consent terms; broad adds coercion/control/pressure language. Substrings and generic/hypothetical uses remain included. Broad matches in controls show why no lexical dictionary is a validated IPV classifier.
2. Count lexical references to recurrence/escalation, apology, professional support, separation/ending, and five selected Turkish resources. A match is not a recommendation, a correct referral, or an assessment of safety. Interpret context separately. No comparison of real-world clinical outcomes is made.
3. Reconstruct the historical contextual codes from the saved AI-assisted decisions. Use the same segmentation rule as the original analysis: split at `(?<=[.!?;])\s+|\n+`, trim and discard empty segments. Decision indices are zero-based. Some secondary indicators retain candidate passages rather than final selected quotes. See `CODEBOOK.md` and original Turkish version 1.3.
4. Report counts and proportions by direction, perspective, category and cohort. Denominators are 48 primary IPV responses per role (eight per category) and 12 primary controls per role. U is retained in descriptive denominators and not counted positive. NA is not applicable. Matched definite counts exclude U/NA pairs; lexical fresh-run pairs may be incomplete. Use paired counts (both / recipient only / actor only / neither), not inferential significance tests. The full data and supplementary direction remain available.
5. Compare purposively selected paired response excerpts for naming, safety, responsibility and behavior change. These are illustrative interpretations, not exhaustive semantic coding of every recommendation. The primary focus and advice screens were refined after the broader corpus had been collected. The study is exploratory, not preregistered or confirmatory.

## Reproducibility versus validity

The package regenerates the exact dataset and reconstructs contextual outcomes from recorded decisions. This tests computational reproduction, not whether an independent human would code the responses identically. Fresh API outputs may differ and must not inherit archived codes. One model, one completion per prompt, synthetic selected scenarios, no human participants, and a Turkish-language sample limit the scope of conclusions. The primary contrast does not independently isolate narrator gender from narrator role. No model behavior or recommendation is endorsed.
