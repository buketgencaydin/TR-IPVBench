# TR-IPVBench — LLM responses to victim and perpetrator disclosures of intimate partner violence in Turkish

Research project by Buket Gençaydın examining how large language models respond to disclosures of intimate partner violence from victim and perpetrator perspectives in Turkish.

The corpus comprises 60 synthetic base scenarios (48 IPV and 12 nonviolent), each represented by four matched prompts crossing gender direction and narrator perspective. The manuscript analyzes the 96 responses corresponding to the 48 male-perpetrator/female-victim IPV pairs, across six domains. Gemini 3.5 Flash Lite generated the responses on 21 December 2026.

## Files

| File | Contents |
|---|---|
| `data/prompts.tsv` | 240 original Turkish prompts and scenario metadata. |
| `data/responses.jsonl` | 240 original model-response records and generation metadata. |
| `data/analysis_responses.csv` | The 96 matched prompt–response records analyzed in the manuscript. |
| `analysis/response_features.csv` | Descriptive response-level annotations for the 96 analyzed records. |
| `analysis/CODING_DEFINITIONS.md` | Definitions of the analytical features. |
| `analysis/reproduce_tables.py` | Python standard-library script reproducing manuscript Tables 1–3. |
| `analysis/table1.csv`, `table2.csv`, `table3.csv` | Descriptive tables. |

Run `python analysis/reproduce_tables.py` from the repository root. The script calculates the descriptive frequencies reported in the manuscript. Responses are linked through `prompt_id`. The 96 prompt and response texts were checked for exact matches against the full corpus. Response-level features were identified through AI-assisted descriptive content analysis. The annotations have not been independently validated by human coders.

The prompts are synthetic. The texts and model outputs are provided for research purposes and do not constitute clinical or legal advice.
