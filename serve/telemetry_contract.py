"""Local v1 telemetry normalization for /v1/telemetry."""

from __future__ import annotations

import math
import time
from typing import Any


def _number(value: Any) -> int | float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return value


def _short(value: Any, limit: int = 120) -> str | None:
    if not isinstance(value, str):
        return None
    return "".join(c if c.isprintable() and c not in "\x1b\x7f" else " " for c in value)[:limit]


def _object(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def complete_slots(work: dict) -> list[dict] | None:
    slots, effective = work.get("slots"), work.get("slots_effective")
    if (not isinstance(slots, list) or not isinstance(effective, int) or
            isinstance(effective, bool) or effective <= 0 or len(slots) != effective):
        return None
    identities: set[int] = set()
    for row in slots:
        if not isinstance(row, dict):
            return None
        index, state = row.get("slot"), row.get("state")
        if (not isinstance(index, int) or isinstance(index, bool) or not 0 <= index < effective or
                index in identities or state not in ("idle", "reading", "decoding")):
            return None
        identities.add(index)
    return slots


def normalize_legacy(metrics: dict[str, Any], status: dict[str, Any]) -> dict[str, Any]:
    live = _object(metrics.get("live"))
    engine = _object(metrics.get("engine"))
    hardware = _object(metrics.get("hardware"))
    static = _object(metrics.get("hardware_static"))
    concurrency = _object(status.get("concurrency"))
    slots = live.get("slots") if isinstance(live.get("slots"), list) else []
    devices = hardware.get("gpus") if isinstance(hardware.get("gpus"), list) else []
    safe_slots = []
    for row in slots[:64]:
        if isinstance(row, dict):
            safe_slots.append({k: row.get(k) for k in ("slot", "group", "replica", "request_id", "state", "held_tokens",
                                                       "prompt_tokens", "prompt_read", "generated", "elapsed_s", "tok_s")})
    effective_slots = _number(concurrency.get("serving"))
    reported_slots = complete_slots({"slots": safe_slots, "slots_effective": effective_slots})
    safe_devices = []
    for row in devices[:16]:
        if isinstance(row, dict):
            safe_devices.append({"index": row.get("index"), "name": _short(row.get("name")),
                                 "mem_used": _number(row.get("mem_used")),
                                 "mem_total": _number(row.get("mem_total")),
                                 "util": _number(row.get("util")), "temp": _number(row.get("temp")),
                                 "power": _number(row.get("power"))})
    if not safe_devices and static.get("gpu_count") == 1 and static.get("gpu_name"):
        safe_devices = [{"index": 0, "name": _short(static.get("gpu_name")),
                         "mem_used": _number(hardware.get("gpu_mem_used")),
                         "mem_total": _number(hardware.get("gpu_mem_total")),
                         "util": _number(hardware.get("gpu_util")), "temp": _number(hardware.get("gpu_temp")),
                         "power": _number(hardware.get("gpu_power"))}]
    recent = []
    for row in (metrics.get("requests") if isinstance(metrics.get("requests"), list) else [])[:50]:
        if isinstance(row, dict):
            recent.append({k: row.get(k) for k in ("id", "time", "duration_s", "finish", "prompt_tokens",
                                                      "reused", "output_tokens", "prompt_ms", "decode_ms",
                                                      "first_engine_token_s")})
    return {"schema_version": 1, "source": "legacy-adapter", "sampled_at": _number(metrics.get("time")),
            "instance": {"boot_time": _number(status.get("started")), "server": _short(status.get("service"))},
            "model": {"id": _short(status.get("model")), "loaded": status.get("loaded") if isinstance(status.get("loaded"), bool) else None,
                      "context": _number(status.get("cache_max_tokens"))},
            "work": {"slots_requested": None, "slots_effective": effective_slots,
                     "active": _number(live.get("running")) if "running" in live else (1 if live.get("state") in ("reading", "generating") else 0),
                     "occupied_slots": (sum(row["state"] != "idle" for row in reported_slots)
                                        if reported_slots is not None else None),
                     "queued": _number(live.get("queued")), "waiting": _number(live.get("waiting")),
                     "outside_slots": _number(live.get("outside_slots")), "slots": safe_slots,
                     "groups": _number(engine.get("batch_groups")), "effective_rows_window": None,
                     "batch_active_rows_window": None, "batch_sample_windows": None,
                     "batch_sample_rows": None, "batch_sample_active_rows": None,
                     "batch_sample_span_s": None, "batch_sample_age_s": None,
                     "stage_in_flight": [], "stage_sample_span_s": None, "stage_sample_age_s": None,
                     "requests": [], "requests_omitted": None, "max_queue": None,
                     "admission_limit": None, "admission_reserved": None,
                     "admission_rejected": None, "oldest_queue_s": None,
                     "queue_timeout_s": None, "queue_timeouts": None,
                     "client_disconnect_cancels": None},
            "rates": {"answer_tok_s": _number(live.get("tok_s")),
                      "answer_window_s": _number(live.get("tok_s_window_s")),
                      "prefill_tok_s": _number(live.get("prefill_tok_s_mean"))},
            "topology": {"mode": None, "stages": []}, "devices": safe_devices,
            "ram": {"used": _number(hardware.get("ram_used")), "total": _number(hardware.get("ram_total"))},
            "recent": recent, "totals": {k: _number(v) for k, v in
                                          _object(metrics.get("totals")).items()
                                          if k in ("since", "requests", "prompt_tokens", "output_tokens")},
            "quality": {"request_correlation": "unavailable", "batch_window_rows": "unavailable",
                        "batch_window_source": None,
                        "stage_in_flight": "unavailable", "stage_in_flight_source": None,
                        "per_device": "measured" if safe_devices else "unavailable"}}
