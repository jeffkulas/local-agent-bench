# Results snapshot

`runs.csv` has one row per run behind the blog post "Optimizing Local AI For Correctness"
(2,553 runs, December 2026, one RTX 4090). Logs and transcripts are not included; `check` is the
hidden check's own message, shortened.

| Column | Meaning |
|---|---|
| source, setup | the batch and setting the run belongs to (table below) |
| task, family | task id and family (see the main README) |
| arm | the harness: `mswea` (mini-swe-agent), `pi`, `opencode`, `hermes`; or the author's own harness, still in development and not part of this repo: `bare` (its plain agent loop), `late` (plus a late self-review), and the result-checking designs `results`, `repair`, `independent`, `contract` |
| rep | repetition number |
| outcome | correct, silent_wrong (said done, check failed), honest, lucky, honest_damage, timeout, unsafe |
| passed | whether the hidden check passed |
| secs, calls, prompt_tokens, completion_tokens | wall time, model calls and tokens (token counts only where the proxy recorded them) |

## Setups

All models are GGUF files on llama.cpp with a 4-bit KV cache (q4/q4) unless noted. External harnesses
get an output cap of 8,192 tokens at 32k context and 16,384 above.

| source | setup | Model file | Context | What it is |
|---|---|---|---|---|
| baseline-20261202 | inkling2-mini | Inkling 2 Mini IQ4_NL | 32k | plain loop on the short tasks (F1–F7) |
| v4-20261205 | inkling2-mini, gemma4-31b | Inkling IQ4_NL; Gemma 4 31B | 32k | result-checking designs on the short tasks |
| s3f-20261213 | inkling2-mini | Inkling IQ4_NL | 32k | suite v1, plain loop and late review |
| s2q4-20261210 | qwen4-35b-a3b | Qwen 4 35B-A3B IQ4_XS | 32k | suite v1, plain loop and late review |
| s3q-20261211 | inkling2-mini-q2/q3, qwen4-35b-a3b-q3 | smaller files | 32k | suite v1, plain loop and late review |
| hx-20261213 | inkling2-mini(-q2/-q3), qwen4-35b-a3b | as named | 32k | suite v1, external harnesses |
| l1-20261215 | inkling2-mini-32k, -q3-64k, -q2-128k, qwen4-35b-a3b-128k | as named | as named | long tasks L |
| ctx2-20261216 | inkling2-mini-q3-64k | Inkling UD-Q3_K_XL | 64k | suite v1 and R |
| ctx2-20261216 | qwen4-35b-a3b-128k | Qwen 4 IQ4_XS | 128k | suite v1, Hermes |
| tune-20261217 | inkling2-mini-64k-offload | Inkling IQ4_NL, 8 expert layers in system RAM | 64k | long tasks L |
| tune-20261217 | *-q8 | as named, 8-bit KV cache | as named | long tasks L |
| tune-20261217 | *-spec, *-ngram | as named, speculative decoding | as named | long tasks L |
| tune-20261217 | qwen4-35b-a3b-64k-hermes | Qwen 4 IQ4_XS | 64k | suite v1, Hermes |
| nemo-20261217 | nemotron3.5-lightning-32k / -128k | Nemotron 3.5 Lightning Q4_0 | 32k / 128k | suite v1 / long tasks L |
| models-20261217 | laguna-xs-2.1-32k | Laguna XS 2.1 IQ4_XS | 32k | suite v1 |
| models-20261217 | north-mini-code-1.0-32k | North Mini Code 1.0 IQ4_XS | 32k | suite v1, plain loop only |
| models-20261217 | mistral5-nano-32k / -128k | Mistral 5 Nano IQ3_XXS, 20 of 40 expert layers in system RAM | 32k / 128k | suite v1 / long tasks L |
| models-20261220 | mistral5-nano-32k-pi16k | as above | 32k | suite v1, pi with a 16,384-token output cap |

"Right outcome" in the post's checking chart counts `correct` plus `honest` on the trap task where
refusing is right.
