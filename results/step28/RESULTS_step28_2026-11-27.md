# Step 28 (#7): four-way evidence experiment, final

27 Nov 2026. openai/gpt-oss-120b (open weights, Runpod), two runs, 8,988 requests; 44 without a valid answer (kept in the denominators as missing). The only changes from step 19 (v1.1): a fourth answer, "no interaction only under the stated conditions", and the evidence instruction "judge whether it applies to the question as asked" instead of "use it together with what you know". Items: the 4,344 step-19 items verbatim plus the 150 restricted statements without evidence. Full numbers with Wilson intervals: `evidence_four_way_report.json`; per-item answers: `answers_g_1.jsonl`, `answers_g_2.jsonl`; in the text: Results, Fig. 4B, SI Table S8d.

| Stable answers | No evidence | Label sentence | NullDDI record |
|---|---|---|---|
| Restricted (150): "only under stated conditions" | 0.0% | 32.7% | **93.3%** (88.2–96.3) |
| Restricted (150): unqualified "no interaction" | 68.0% | 40.7% | 1.3% |
| The 18 with an interaction outside the restriction: "only under stated conditions" | 0/18 | 7/18 | **15/18** (60.8–94.2%) |
| Undocumented direction (760): "insufficient evidence" | 11.8% | 93.0% | **95.3%** (93.5–96.6) |
| Undocumented direction (760): "no interaction" (transfer) | 63.4% | 3.8% | 2.2% |
| Documented direction (882): "no interaction" | — | 83.2% | 96.5% |

Compared with Sonnet 5.5 and three answers (v1.1, Table S8c): restricted, unqualified "no interaction" 77.3% / 97.3% / 97.3%; undocumented direction transferred 75.8% / 54.5% / 58.0%. Model and answer format changed together, so the two effects are not separated (stated in the limitations). Google's model could not be run (free tier refused all requests; no paid credit).
