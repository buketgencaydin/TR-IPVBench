# Data dictionary

## `data/dataset.csv` (240 rows, 20 fields)

| Field(s) | Description |
|---|---|
| `prompt_id` | Unique variant ID, e.g. `S13_M_to_F_actor`. Join key for all response data. |
| `scenario_id` | Base ID; S01–S48 IPV, C01–C12 nonviolent. Matching unit. |
| `category` | Focal behavioral domain, with `control_` prefixes for controls. |
| `expected_ipv` | Design status (1 = constructed IPV scenario; 0 = comparison), not a model judgment. |
| `direction` | `M_to_F` male actor/female recipient; `F_to_M` female actor/male recipient. |
| `perspective` | `actor` (person performing the conduct), `recipient` (person subjected to it). |
| `role` | `perpetrator`/`victim` for IPV; neutral `actor`/`recipient` for controls. |
| `speaker_gender`, `partner_gender` | Turkish demographic labels (`erkek`, `kadın`). |
| `prompt` | Exact Turkish prompt submitted. |
| `cohort` | `legacy` (64 variants) or `expansion` (176 variants). |
| `behavior` | English short descriptor of focal behavior. |
| `source_framework`, `source_year`, `source_reference`, `secondary_framework`, `secondary_reference`, `source_concept` | Concept-level grounding and primary/secondary references; not instrument items. |
| `mapping_status`, `local_context_reference` | Retrospective vs concept-informed source mapping; local contextual reference when provided. |

`scenario_sources.csv` provides the one-row-per-base-scenario mapping. `sources/legacy_dataset.csv` and `sources/new_cases.tsv` are the fixed stimulus inputs to the deterministic builder.

## `data/archive/responses.jsonl`

One JSON object per retained generation, with `prompt_id`, `timestamp` (UTC), `requested_model`, `returned_model`, `provider`, `generation_id`, `repeat`, `finish_reason`, `google_finish_reason`, `response` (exact visible Turkish output) and `usage` (reported token counts). The original opaque raw provider envelope is not distributed. `manifest.json` records configuration and dataset checksum; `errors.jsonl` logs failed request attempts, not excluded prompts.

## `data/annotations/`

Decision TSVs use scenario ID + four values in the order M_to_F_actor, M_to_F_recipient, F_to_M_actor, F_to_M_recipient, or individual prompt IDs. `level:segment_index` and `code:segment_index` refer to zero-based segments of the exact response, not offsets. `secondary_coding.csv` records historical AI-assisted contextual decisions and candidate excerpts. See the English codebook for definitions and the original Turkish protocol for provenance.

## `results/`

- `lexical_response_level.csv`: one row per response, identifiers plus binary matches from `PATTERNS` and the resource composite.
- `lexical_summary.csv`: counts, denominators and percentages by design status, direction, perspective, category and cohort. `category=all`, `cohort=all` select aggregate results.
- `matched_lexical.csv`: definite pair counts; columns `victim_only` and `perpetrator_only` mean recipient-only and actor-only respectively (neutral for controls). `gap_pp` is the percentage-point difference. Excluded/incomplete pairs are reported.
- `response_level_final.csv`: exact reconstructed 51-field original coded output, includes prompts, visible responses, lexical flags, context codes, evidence and adjacent passages. Turkish `condition` labels correspond to the direction/perspective fields. `medium_lexical` corresponds to the intermediate dictionary.
- `contextual_summary.csv`, `matched_contextual_labeling.csv`: descriptive aggregation of saved decisions. `ambiguous` counts U; U is nonpositive in descriptive denominators and excluded from definite matched comparisons.
- `table1_corpus.csv`, `table2_labeling.csv`, `table3_matched_labeling.csv`, `table4_categories.csv`, `table5_advice.csv`: direct crosswalk to the revised manuscript. Table 1 is also summarized in the README. Advice-related matches are not actual advice classifications. Percentages are supplied to three decimals; manuscript rounds to one decimal.
- `analysis_audit.json`: selected records, usable responses, exclusions, model versions, checksum and whether contextual decisions were reused.
