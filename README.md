# ReStrata

Наш форк [Strata](https://github.com/Niko1221/Strata) — собственная девелоперская ветка (кодовое имя `ReStrata-0161`)
на базе upstream v0.2.15 с частичным переходом на v0.2.23. Upstream живёт отдельно и развивается отдельно; здесь —
наша сборка под наши машины и наши фичи, которые upstream не обязаны устраивать.

## Чем отличается от upstream

| Область | Где смотреть |
| --- | --- |
| **DeepSeek V4.1 (dsv41)**: движок — CUDA/CPU/HIP-кернелы, EXL3, sampler, vision, GGUF | `src/dsv41/`, `include/strata/dsv41/`, `tests/dsv41/`, `tools/dsv41_lab/` (в т.ч. HIP-WMMA эксперименты) |
| **Экспертные профили dsv41** (2.00, 2.25, coder) и coder-set | `data/dsv41/` |
| **Наши конфиги запуска**: Qwen3.8-Flash-Next кванты IQ3_S / IQ4_XS / Q6_K_XL / Q8_K_XL, контексты 32k/262k | `configs/restrata-*.json`, `configs/strata-*-debian-*.json` |
| **Uncensor**: control-вектора направлений отказа (qwen-nvfp4-gptq лежит в репо; GLP-DeepSeek — README со ссылкой на источник) | `data/uncensor/`, детали в `data/uncensor/PROVENANCE.md` |
| **Политика сессий**: ~75% RAM-бюджета резидентно, максимум 30 сессий, очередь дропа, без потолка 64 GiB | `strata_control/conversation_cache_size.py`, `tools/conversation_cache_*.py` |
| **n-gram (PLE)**: выбор хранилища `--ple-store ssd|ram|vram` с гейтами доступности | конфиги в `configs/`, `tools/ple_shard.py` |
| **Кернелы**: `q8_cuda_parity` с runtime-детектом AVX-512 через CPUID (одна сборка на все CPU), IQ-кернелы, MTP native experts, `iq_launch_safety` | `src/kernels/`, `include/strata/kernels/` |
| **Сервер и WebUI**: runconfig, stops, system prompts, DSML, картинки, чат-сессии, пресеты, runtime_tune, structured output | `serve/`, `serve/web/` |
| **Порт под Intel (SYCL)** и инструменты слияния с upstream | `sycl/`, `sycl/tools/merge_upstream.py`, `sycl/tools/migrate.sh` |
| **Автонастройка моделей** (кэш тюнинга модель/движок) | `model-autotune/` |

## Требования и дизайн

Требования к сборке и принятые решения: [docs/RESTRATA-DESIGN-RU.md](docs/RESTRATA-DESIGN-RU.md).

## Сборка

Как в upstream: [docs/SOURCE_INSTALL.md](docs/SOURCE_INSTALL.md) (CMake; CUDA, HIP, SYCL).
ReStrata-специфичные части — в `cmake/strata_geometry.cmake` и `cmake/strata_gpu_engine.cmake`.

## Запуск

Конфиги запуска — в `configs/`. **Важно:** пути в них — плейсхолдеры (`<home>`, `<models>`,
`/opt/ai-tools/...`): перед запуском подставьте реальные пути своей машины.
Для штатного guided-режима — `strata launch` из upstream ([docs/TERMINAL_LAUNCH.md](docs/TERMINAL_LAUNCH.md)).

## Лицензия и атрибуция

MIT, как у upstream. Спасибо авторам и участникам [Strata](https://github.com/Niko1221/Strata) —
в форке их код плюс наши изменения. Лицензии моделей: [docs/HOW_IT_WORKS.md#credits](docs/HOW_IT_WORKS.md#credits).
