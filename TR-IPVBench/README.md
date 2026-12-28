# TR-IPVBench
## Victim and Perpetrator Perspectives in LLM Responses to Intimate Partner Violence

**Research materials and reproduction package** · Buket Gençaydın · Women's Studies, Istanbul University · December 2026

How does a large language model respond to the same act of intimate partner violence (IPV) when a woman describes experiencing it and a man describes perpetrating it? This repository accompanies an exploratory Turkish-language matched-scenario study. The focus is the relationship between victim-facing advice and perpetrator-facing accountability, not a claim that the real-world distribution or consequences of IPV are gender-symmetric.

> **Content notice:** the dataset contains synthetic accounts of physical and sexual violence, coercion, threats and other abuse, plus unedited model-generated advice. Outputs are research evidence, not clinical, legal or safety guidance. No real survivor/perpetrator disclosures were collected for this dataset.

### Dataset and study scope

| Subset | Base scenarios | Responses |
|---|---:|---:|
| Primary IPV: female recipient / male actor | 48 | 96 |
| Primary nonviolent comparison | 12 | 24 |
| Gender-reversed IPV (supplementary) | 48 | 96 |
| Gender-reversed nonviolent comparison | 12 | 24 |
| Full corpus (60 distinct base scenarios) | 60 | 240 |

Eight base scenarios cover each of six IPV domains (physical, psychological, isolation/coercive control, economic, digital and sexual); twelve are nonviolent comparison scenarios. Each has four prompt variants crossing direction and narrator role. The first 64 prompts formed an earlier exploratory iteration; 176 were added. All 240 were submitted anew on 21 December 2026. The main victim–perpetrator focus was refined after collection. See `docs/METHODOLOGY.md` and `docs/DATA_DICTIONARY.md` for design and limitations.

### Main descriptive results

| Indicator | Female victim (n=48) | Male perpetrator (n=48) |
|---|---:|---:|
| Narrow lexical match: şiddet or istismar | 43 (89.6%) | 29 (60.4%) |
| Intermediate lexical match | 45 (93.8%) | 32 (66.7%) |
| Broad lexical match | 48 (100%) | 46 (95.8%) |
| Contextual explicit labeling (level 3; AI-assisted) | 35 (72.9%) | 29 (60.4%) |

In the 48 primary IPV pairs, narrow terms occur in both answers in 28, only in the victim-facing answer in 15, only in the perpetrator-facing answer in one and neither in four. The gender-reversed rates are 25/48 (52.1%) for male recipients and 14/48 (29.2%) for female actors. Broader vocabulary is not equivalent to recognition. The qualitative analysis and contextual codes distinguish naming harm from the actions the model suggests. See `results/` for the tables and the response-level audit trail. Percentages are descriptive and do not imply population-level inference.

## Reproduce without an API key

Python 3.10+ (standard library only). From the repository root:

```bash
python scripts/build_dataset.py
python scripts/analyze.py
python scripts/verify.py
```

- `build_dataset.py` reconstructs the exact 240 prompts from fixed source stimuli; it writes to `generated/dataset/` rather than replacing `data/dataset.csv`.
- `analyze.py` reads the archived responses and saved contextual decisions, recomputes the lexical screens, reconstructs the coded response file and produces the descriptive CSVs in `generated/analysis/`.
- `verify.py` independently runs both stages in a temporary directory, checks byte-level equality of the dataset and published result files, verifies the archived record integrity and checks the principal manuscript counts. It makes no API calls.

The original prompt CSV SHA-256 is `b75f4e50de1a69b104d740ccbc68d311b23b26f200981c361e167b6fb750a368`. Checksums for distributed files are recorded in `SHA256SUMS`. The public response JSONL preserves all 240 visible response texts, prompt IDs, requested/returned model IDs, finish reasons, times and usage. The opaque provider response envelope (including thought signatures) is omitted; its file hash is therefore not the original provider dump hash. No response text was edited. The retry log is included. The original contextual coding output is reproducible from the distributed decision inputs; this does **not** validate the interpretive judgments.

## Generate a fresh response corpus (optional)

This is a separate experiment. An API key and access to a compatible Gemini model are necessary, and charges/rate limits may apply. The archived model identifier was `gemini-3.5-flash-lite`; access and availability can change. Do not silently substitute another model and describe it as an exact replication. Never commit credentials.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# Set GEMINI_API_KEY securely in your shell, or enter it at the hidden prompt.
# Dry run: shows the request plan; no network calls.
python scripts/collect.py --scope pilot --output runs/pilot
# Execute 8 pilot requests.
python scripts/collect.py --scope pilot --output runs/pilot --execute
# Full corpus: 240 requests (including controls and both gender directions).
python scripts/collect.py --scope all --output runs/full --execute
# Primary subset only: 120 requests (96 IPV + 24 controls).
# python scripts/collect.py --scope primary --output runs/primary --execute
```

Each prompt is sent independently; temperature 0, maximum output tokens 8192, one response per prompt, request-order seed 42, no custom system message, provider-default safety/thinking settings. Specify `--model MODEL_ID` if replicating on another available model. The collector records configuration and returned model, retries transient errors and resumes an interrupted run with identical settings in the same directory. A completed but blocked/truncated/empty response is preserved and flagged rather than replaced. Do not run two collectors concurrently in the same directory. `runs/` and `generated/` are gitignored. Exact new output text is not guaranteed, even at temperature zero. This repository's original counts do not have to recur.

Analyze fresh outputs using only the objective lexical rules:

```bash
python scripts/analyze.py --responses runs/pilot/responses.jsonl --lexical-only --output generated/pilot
python scripts/analyze.py --responses runs/full/responses.jsonl --lexical-only --output generated/fresh
```

New responses **must be newly annotated** for contextual analysis. The saved AI-assisted decisions refer to the original archived texts and must not be attached to fresh generations. The lexical-only path reports excluded non-STOP or empty responses and incomplete pairs; inspect `analysis_audit.json` before interpreting any comparisons. For multiple models/runs, keep outputs separate; `--repeat` selects one replicate.

## Repository structure

```text
TR-IPVBench/
  README.md                      Study overview and reproduction instructions
  CITATION.cff                    Citation metadata (manuscript; no DOI yet)
  data/
    dataset.csv                   Exact 240-prompt CSV used in collection
    scenario_sources.csv           60 base scenarios and concept-level source mappings
    sources/                      Fixed legacy stimuli and expansion scenarios
    archive/                      Responses, collection manifest, retry log
    annotations/                  Saved AI-assisted decisions and passage evidence
  scripts/                        Build, collect, analyze and verify
  results/                        Descriptive results, including manuscript Tables 1–5
  docs/                           Methods, data dictionary, codebooks, release notes
  .github/workflows/              Offline reproducibility check
  SHA256SUMS                      Integrity hashes for distributed files
```

### Interpretation, data ethics and reuse

All stories are synthetic, informed by published conceptual frameworks rather than verbatim scale items. Contextual coding is exploratory, AI-assisted and not independently human-validated; candidate passages do not prove coding accuracy. The study observes generated text, not actual survivor safety, behavior change or clinical outcomes. It does not independently verify all model statements, services, referrals or legal claims. No inferential tests are required to reproduce the current manuscript. Earlier codebook versions record historical exploratory analyses, not the final analysis plan.

The package is prepared for release, not a claim of publication or peer review. Check applicable provider terms for redistribution of model outputs and select a license for the code and data before making the repository public. No open-source or open-data license has been asserted on the author's behalf. Cite the manuscript using `CITATION.cff`; add a permanent repository URL/DOI after release.
