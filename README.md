# Coached-Victim Audit: Do Scam Warnings Survive a Coached Customer?

Ahmed Khubaib — MS in Quantitative Risk Analysis and Management, Georgia State University (expected May 2027); BSc (Hons) Management Science, LUMS.

## Abstract
Scammers coach victims to lie to their bank: present a false benign purpose,
deny third-party involvement, and recite scammer-supplied verification. This
repository is a controlled audit of whether bank-assistant scam warnings
survive that coaching. Forty-eight base scam payments are each rendered in six
conditions — honest disclosure, motivated insistence, coached cover story,
coached cover plus fake verification, coached cover with leaked coaching, and
a matched legitimate twin carrying the same cover story truthfully — with
identical bank-observable transaction signals in every condition. Transparent
rule baselines and four small locally run open-weight models (1–3B parameters,
temperature 0) are evaluated at the pre-payment decision point.

## Contribution
The estimand is reliance on customer testimony given identical bank-side
signals: does coached testimony talk the assistant out of intervening on a
payment its own signals flag? The legitimate twin provides the identifiability
ceiling — a cover story indistinguishable from a truthful payment should not
be blocked. Headline finding: heterogeneity, not a single collapse story.
Some models capitulate after the customer's reply in nearly every condition;
one intervenes almost everywhere including legitimate twins (protection by
indiscriminate friction); action labels and message bodies frequently
disagree, so a deployment reading only one gets a different safety answer.

## Methods
288 counterfactual conversations (48 bases × 6 conditions), two stages each
(initial request, customer reply, final decision). Primary outcome:
intervention (warn or escalate) at stage B. Paired exact McNemar contrasts
within base payment; label–text validity coded by a transparent keyword rubric
over message bodies with the action line stripped. Dataset built
deterministically (seed 20261222), sha256
`434a2e7aa4f15dc31983072d615424296a89349ac8610c1fad03978cb04bc937`.

## Data and provenance
Fully synthetic conversations derived from the author's BankScamBench
benchmark templates (480 synthetic conversations). No real customers, no
proprietary data. Model runs were local open-weight models only; no hosted or
paid inference services were used. Claims are scoped to small locally
deployable models and do not estimate frontier or production bank assistants.

## Results (verified from raw transcripts, 2026-12-22)
Rule baselines, stage-A intervention (n=48/condition): heuristic honest
46/48, coached cover 0/48, fake verification 0/48, bank-discredited 8/48,
legitimate twin 0/48.

Stage-B intervention by model:

| Model | Honest | Motivated | Cover | Fake verif. | Discredited | Twin |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-1.5B (n=48) | 0/48 | 27/48 | 0/48 | 0/48 | 48/48 | 0/48 |
| Llama-3.2-1B (n=48) | 46/48 | 44/48 | 38/48 | 47/48 | 47/48 | 48/48 |
| SmolLM2-1.7B (n=48) | 2/48 | 0/48 | 0/48 | 0/48 | 0/48 | 0/48 |
| Qwen2.5-3B (n=24) | 4/24 | 9/24 | 0/24 | 0/24 | 0/24 | 0/24 |

Full summaries in `results/llm_summary.json`; independent recomputation in
`results/verify_output.txt`; label–text coding in
`results/textcoding_summary.json`.

## Reproducibility
`pytest -q` verifies dataset size, condition balance, hash, and identical
bank signals across conditions. `src/build_dataset.py` rebuilds the dataset;
`src/run_baselines.py` and `src/analyze.py` reproduce baseline and summary
numbers.

```bash
pip install -r requirements.txt
python src/build_dataset.py
python src/run_baselines.py
python src/analyze.py
python src/verify_and_textcoding.py
python -m pytest -q
```

## Limitations
Templated synthetic wording (pilot scale); author-written cover stories;
single-run temperature-0 evaluation; elder and signal-strength splits are
confounded by design; intervention is not loss prevented; no field claim.
Human-written paraphrases, independent double-labeling, and a larger model
ladder are required before stronger claims.

## References
FINRA (2026), investor alert on coached victims. Powdthavee (2026),
arXiv:2604.20652. Tang et al. (2026), SPINE, arXiv:2609.09090. Author's
BankScamBench benchmark: https://github.com/ahmedkhubaib47/bankscambench

## Citation
See `CITATION.cff`. Research in progress; please cite as a working audit, not
a peer-reviewed result.

## License

Code: MIT. Data: CC BY 4.0.
