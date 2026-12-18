# Uncensor control vector

Файл `qwen-nvfp4-gptq-uncensored.gguf` (+ `.json`) — скачан как есть из
https://github.com/sergqwer/strata-nvfp4/tree/main/data/uncensor (коммит main на момент загрузки).

- Формат: GGUF `controlvector`, `controlvector.model_hint = qwen4exp`, 26 тензоров
  `direction.8 .. direction.33`, каждый 2560 float32 (267 552 байта).
- Механизм: движок снимает направление отказа из hyper-connection остаточного потока
  после каждого слоя 8..33 (`h -= s (h·v) v`), `--cvec-mode project --cvec-dir per-layer`.
- Флаги движка (из JSON и конфига-эталона):
  `--control-vector-scaled <этот gguf>:1.0 --control-vector-layer-range 8 33 --cvec-mode project --cvec-dir per-layer`
  плюс `env.STRATA_HC_Q8=1` (Q8_0-проекции hyper-connection — скорость; в эталонном конфиге идёт вместе с вектором).
- Лицензия вектора: Qwen Community License 1.0 (построен только из GPTQ-кванта BF16-весов Qwen, без NVIDIA-весов).

Лаунчер START-CATALOG-MODEL.ps1 подключает вектор по умолчанию для всех профилей `qwen4exp`
(Qwen3.8-Flash-Next). Upstream не измерял вектор на Swift 1.5 / Coder (другие веса) — для них он
применяется на свой риск и об этом предупреждает при запуске.

## DeepSeek V4.1 Flash: GLP-вектор (2026-12-01)

Файл `glp.deepseek-v41-flash-1017-GLP-39-L1-39-a0.75.gguf` — скачан через браузер (репа gated=auto,
Responsible Use Agreement) из
https://huggingface.co/msuiche/DeepSeek-V4.1-Flash-1017-abliterated-cyber-GLP-39-L1-39-a0.75 (main).
Каноническое место (по указу пользователя, один экземпляр): `<models>\refusal-directions\`
(там же `GLM-5.3-Flash-refusal-direction.gguf`); в этом каталоге лежит только его README
(`glp.deepseek-v41-flash-1017.README.md`). Лаунчер указывает на канонический путь.

- SHA256: `9C66D47701E0CEB42C33906F2D3789C0F1F16B21E7D97185F20F7F3F09FBF5CF`, размер 803 392 байта.
  Внутренняя контрольная сумма содержимого (в метаданных файла): `glp.content_sha256 = 4c0c2caa...9750`.
- Формат: GGUF `controlvector`, `controlvector.model_hint = deepseek_v41`, 39 тензоров
  `direction.1 .. direction.39`, каждый 5120 float32; `glp.mode = project`, `glp.rank = 1`,
  `glp.orthonormal = true`, `glp.alpha_default = 0.75` (альфа запечена в вектор),
  hook `residual_stream_post_layer` (post-layer hc-fold, mean по 4 hc-копиям, pre-engram).
- Механизм: `h -= alpha * (h·d) d`, слои 1..39 (0-based). НЕ аддитивный — аддитивный потребитель
  обязан отказаться его применять.
- База: ровно `deepseek-ai/DeepSeek-V4.1-Flash-1017` (ревизия `1bae0e10...`), выведен и калиброван
  на FP8+MXFP4 чекпоинте через vLLM; на квантах и других ревизиях не валидирован.
- Лицензия: MIT.
- Лаунчер подключает его по умолчанию (с правом отказа) для профилей `deepseek41`; флаги:
  `--control-vector-scaled <этот gguf>:1.0 --control-vector-layer-range 1 39 --cvec-mode project --cvec-dir per-layer`.
  Внимание: движок новой раскладки архитектуру `deepseek41` ещё не умеет (перенос не сделан) —
  ветка в лаунчере готова и заработает вместе с переносом DS-движка.
