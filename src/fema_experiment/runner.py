from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
from typing import Any

from .config import append_jsonl, load_disclosure_levels, load_models, load_regimes, read_jsonl
from .prompt import build_prompt
from .providers import chat_completion, dry_run_completion, local_transformers_batch_completions, local_transformers_completion


def _prediction_row(
    *,
    model: dict[str, Any],
    regime: dict[str, Any],
    regime_name: str,
    respondent: dict[str, Any],
    disclosure_id: str,
    prompt: str,
    parsed: dict[str, Any],
    raw: dict[str, Any],
) -> dict[str, Any]:
    prompt_hash = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
    return {
        "run_timestamp_utc": dt.datetime.now(dt.UTC).isoformat(),
        "model_id": model["model_id"],
        "provider": model["provider"],
        "provider_model": model["provider_model"],
        "revision": model["revision"],
        "regime": regime_name,
        "thinking": regime["thinking"],
        "temperature": regime["temperature"],
        "top_p": regime["top_p"],
        "max_output_tokens": regime["max_output_tokens"],
        "respondent_id": respondent["respondent_id"],
        "question_id": respondent["target_question"]["id"],
        "disclosure": disclosure_id,
        "prompt_sha256": prompt_hash,
        "prediction": parsed,
        "target_answer": respondent.get("target_answer"),
        "raw_response": raw,
    }


def selected_models(model_ids: list[str] | None) -> list[dict[str, Any]]:
    models = load_models()
    if not model_ids:
        return models
    wanted = set(model_ids)
    found = [model for model in models if model["model_id"] in wanted]
    missing = sorted(wanted - {model["model_id"] for model in found})
    if missing:
        raise ValueError(f"unknown model(s): {', '.join(missing)}")
    return found


def run_experiment(
    *,
    data_path: Path,
    output_path: Path,
    regime_name: str,
    model_ids: list[str] | None = None,
    limit: int | None = None,
    dry_run: bool = False,
    batch_size: int = 1,
) -> int:
    regimes = load_regimes()
    if regime_name not in regimes:
        raise ValueError(f"unknown regime: {regime_name}")
    regime = regimes[regime_name]
    models = selected_models(model_ids)
    respondents = read_jsonl(data_path)
    if limit is not None:
        respondents = respondents[:limit]
    disclosure_ids = [level["id"] for level in load_disclosure_levels()]
    row_count = 0

    for model in models:
        tasks: list[dict[str, Any]] = []
        for respondent in respondents:
            for disclosure_id in disclosure_ids:
                prompt, schema = build_prompt(respondent, disclosure_id)
                tasks.append({
                    "respondent": respondent,
                    "disclosure_id": disclosure_id,
                    "prompt": prompt,
                    "schema": schema,
                })

        if model.get("provider") == "local-transformers" and not dry_run and batch_size > 1:
            for start in range(0, len(tasks), batch_size):
                chunk = tasks[start : start + batch_size]
                completions = local_transformers_batch_completions(
                    provider_model=model["provider_model"],
                    prompts=[task["prompt"] for task in chunk],
                    schemas=[task["schema"] for task in chunk],
                    regime=regime,
                )
                rows = []
                for task, (parsed, raw) in zip(chunk, completions):
                    respondent = task["respondent"]
                    prompt = task["prompt"]
                    rows.append(_prediction_row(
                        model=model,
                        regime=regime,
                        regime_name=regime_name,
                        respondent=respondent,
                        disclosure_id=task["disclosure_id"],
                        prompt=prompt,
                        parsed=parsed,
                        raw=raw,
                    ))
                append_jsonl(output_path, rows)
                row_count += len(rows)
            continue

        for task in tasks:
            respondent = task["respondent"]
            disclosure_id = task["disclosure_id"]
            prompt = task["prompt"]
            schema = task["schema"]
            if dry_run:
                parsed = dry_run_completion(respondent["target_question"], respondent["respondent_id"])
                raw: dict[str, Any] = {"dry_run": True}
            elif model.get("provider") == "local-transformers":
                parsed, raw = local_transformers_completion(
                    provider_model=model["provider_model"],
                    prompt=prompt,
                    schema=schema,
                    regime=regime,
                )
            else:
                parsed, raw = chat_completion(
                    provider_model=model["provider_model"],
                    prompt=prompt,
                    schema=schema,
                    regime=regime,
                )
            row = _prediction_row(
                model=model,
                regime=regime,
                regime_name=regime_name,
                respondent=respondent,
                disclosure_id=disclosure_id,
                prompt=prompt,
                parsed=parsed,
                raw=raw,
            )
            append_jsonl(output_path, [row])
            row_count += 1
    return row_count
