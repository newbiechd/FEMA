from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

DISCLOSURE_ORDER = ["D0", "D1", "D2", "D3"]
REQUIRED_TOP_LEVEL = ["respondent_id", "disclosures", "target_question"]


def _clean_value(value: str | None) -> Any:
    if value is None:
        return None
    value = value.strip()
    if value == "":
        return None
    lowered = value.lower()
    if lowered in {"true", "false"}:
        return lowered == "true"
    try:
        if "." not in value:
            return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return value


def _non_null_fields(row: dict[str, str], fields: list[str]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for field in fields:
        value = _clean_value(row.get(field))
        if value is not None:
            result[field] = value
    return result


def load_mapping(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        mapping = json.load(handle)
    for key in ["respondent_id", "target_answer", "target_question", "disclosures"]:
        if key not in mapping:
            raise ValueError(f"mapping missing required key: {key}")
    for level in DISCLOSURE_ORDER:
        if level not in mapping["disclosures"]:
            raise ValueError(f"mapping.disclosures missing {level}")
    return mapping


def convert_csv_to_jsonl(*, input_csv: Path, mapping_path: Path, output_jsonl: Path, limit: int | None = None) -> int:
    mapping = load_mapping(mapping_path)
    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with input_csv.open("r", encoding="utf-8-sig", newline="") as src, output_jsonl.open("w", encoding="utf-8") as dst:
        reader = csv.DictReader(src)
        if reader.fieldnames is None:
            raise ValueError(f"{input_csv} has no header row")
        missing = sorted(_referenced_columns(mapping) - set(reader.fieldnames))
        if missing:
            raise ValueError(f"{input_csv} missing mapped columns: {', '.join(missing)}")
        for row in reader:
            if limit is not None and count >= limit:
                break
            target_answer = _clean_value(row.get(mapping["target_answer"]))
            skip_answers = {str(item) for item in mapping.get("skip_target_answers", [])}
            allowed_answers = {str(item) for item in mapping.get("target_question", {}).get("allowed_answers", [])}
            if target_answer is None or str(target_answer) in skip_answers:
                continue
            if allowed_answers and str(target_answer) not in allowed_answers:
                continue
            respondent = {
                "respondent_id": str(_clean_value(row.get(mapping["respondent_id"]))),
                "disclosures": {
                    level: _non_null_fields(row, mapping["disclosures"][level])
                    for level in DISCLOSURE_ORDER
                },
                "target_question": mapping["target_question"],
                "target_answer": target_answer,
            }
            validate_respondent(respondent)
            dst.write(json.dumps(respondent, ensure_ascii=False, sort_keys=True) + "\n")
            count += 1
    return count


def _referenced_columns(mapping: dict[str, Any]) -> set[str]:
    columns = {mapping["respondent_id"], mapping["target_answer"]}
    for fields in mapping["disclosures"].values():
        columns.update(fields)
    return columns


def validate_respondent(row: dict[str, Any]) -> None:
    for key in REQUIRED_TOP_LEVEL:
        if key not in row:
            raise ValueError(f"respondent missing {key}")
    if not row["respondent_id"]:
        raise ValueError("respondent_id is empty")
    disclosures = row["disclosures"]
    for level in DISCLOSURE_ORDER:
        if level not in disclosures or not isinstance(disclosures[level], dict):
            raise ValueError(f"respondent {row['respondent_id']} has invalid {level}")
    question = row["target_question"]
    for key in ["id", "text", "type", "allowed_answers"]:
        if key not in question:
            raise ValueError(f"target_question missing {key}")
    if row.get("target_answer") is not None:
        allowed = question.get("allowed_answers") or []
        if allowed and str(row["target_answer"]) not in {str(item) for item in allowed}:
            raise ValueError(
                f"target_answer {row['target_answer']!r} not in allowed answers for respondent {row['respondent_id']}"
            )


def validate_jsonl(path: Path) -> dict[str, Any]:
    count = 0
    question_counts: Counter[str] = Counter()
    target_counts: Counter[str] = Counter()
    disclosure_nonempty: Counter[str] = Counter()
    seen_ids: set[str] = set()
    duplicate_ids: list[str] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            try:
                validate_respondent(row)
            except Exception as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
            count += 1
            respondent_id = row["respondent_id"]
            if respondent_id in seen_ids:
                duplicate_ids.append(respondent_id)
            seen_ids.add(respondent_id)
            question_counts[row["target_question"]["id"]] += 1
            target_counts[str(row.get("target_answer"))] += 1
            for level in DISCLOSURE_ORDER:
                if row["disclosures"].get(level):
                    disclosure_nonempty[level] += 1
    if count == 0:
        raise ValueError(f"{path} has no usable respondents")
    return {
        "respondents": count,
        "duplicate_respondent_ids": duplicate_ids,
        "questions": dict(question_counts),
        "target_distribution": dict(target_counts),
        "nonempty_disclosure_counts": dict(disclosure_nonempty),
    }
