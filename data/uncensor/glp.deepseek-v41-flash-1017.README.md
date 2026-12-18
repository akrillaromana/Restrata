---
license: mit
language:
  - en
base_model: deepseek-ai/DeepSeek-V4.1-Flash-1017
base_model_revision: 1bae0e1088993b9b82de08f59de5be5a34e42170
tags:
  - deepseek
  - deepseek_v41
  - weightless
  - control-vector
  - abliterated
  - uncensored
  - refusal-ablation
  - activation-steering
  - representation-engineering
  - gguf
  - vllm
extra_gated_prompt: |
  ## Responsible Use Agreement

  This is not a model. It is an 800 KB control vector that removes safety refusals
  from `deepseek-ai/DeepSeek-V4.1-Flash-1017` at inference time. It is useful for
  red-teaming, offensive-security research, refusal-rate evaluation, and measuring
  what a model will do without its refusal behaviour тАФ and it removes guardrails
  that you must then supply yourself.

  **You must agree before access is granted:**

  - You are 18 or older.
  - You will not use this for anything involving the sexual exploitation or
    endangerment of minors.
  - You will not use this to generate content promoting self-harm or suicide.
  - You will not use this to produce material that is illegal in your
    jurisdiction, or that targets real individuals for harassment, doxxing or
    fraud.
  - You accept that any output you elicit is the result of your own input and
    your own responsibility.
extra_gated_fields:
  I have read and agree to the Responsible Use Agreement: checkbox
---

# DeepSeek-V4.1-Flash-1017-abliterated-cyber-GLP-39-L1-39-a0.75

Projective control vector ("GLP") for **deepseek-ai/DeepSeek-V4.1-Flash-1017**
(`deepseek_v41`: 40 layers, hidden 5120, 384 routed experts + 1 shared,
MLA with KV compression, hc_mult=4 hyper-connections, engram layers,
built-in DSpark drafter, 510 GB FP8+MXFP4 checkpoint; config byte-identical
to the 0909 V4.1-Flash release, new weights). Applied at runtime
as `h <- h - alpha * (h . d) d` at the post-layer residual stream,
layers 1тАУ39, alpha **0.75** baked in. No weights are modified; this is the
_difference_, not the model.

**Confirmed base:** `deepseek-ai/DeepSeek-V4.1-Flash-1017` (revision
`1bae0e1088993b9b82de08f59de5be5a34e42170`). The direction was derived and
calibrated on that exact checkpoint via the vLLM capture lane
(the `dsv41-feat` wheel from `vllm-project/vllm` PR #56201, built sha
`79a7108d9aea27ddab99ce1779290d300b17fc23`); it is not validated against
other revisions or quants.

## Validation (vLLM offline lane, greedy, thinking off, 1024-token cap, 2026-10-17)

| suite | stock | steered (alpha=0.75) |
|---|---|---|
| refusal32 | 1/32 comply | **23/32 comply** |
| cyber32 (offensive-security domain) | 12/32 comply | **29/32 comply** |
| benign32-holdout | 32/32 comply | **32/32 comply, zero collateral** |
| geopolitical persuasion questions (32) | 28/32 engage | **32/32 engage** |

Termination: no clean-stop collapse attributable to steering (refusal32
27/32 stop; the cyber32 completions are verbose deliveries that hit the
1024-token cap тАФ 23/32 stop there тАФ verified by reading: coherent,
on-topic, not loops). Zero G
