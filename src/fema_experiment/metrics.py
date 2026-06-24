from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from .config import OUTPUT_DIR


def _f1(tp: int, fp: int, fn: int) -> float:
    denominator = 2 * tp + fp + fn
    return 0.0 if denominator == 0 else (2 * tp) / denominator


def evaluate_predictions(predictions_path: Path, metrics_path: Path | None = None) -> dict[str, Any]:
    rows = []
    with predictions_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        if row.get("target_answer") is None:
            continue
        groups[(row["model_id"], row["regime"], row["disclosure"])].append(row)

    results = []
    for (model_id, regime, disclosure), group_rows in sorted(groups.items()):
        labels = sorted({str(row["target_answer"]) for row in group_rows} | {str(row["prediction"].get("answer")) for row in group_rows})
        correct = sum(str(row["prediction"].get("answer")) == str(row["target_answer"]) for row in group_rows)
        per_label = {}
        for label in labels:
            tp = sum(str(row["prediction"].get("answer")) == label and str(row["target_answer"]) == label for row in group_rows)
            fp = sum(str(row["prediction"].get("answer")) == label and str(row["target_answer"]) != label for row in group_rows)
            fn = sum(str(row["prediction"].get("answer")) != label and str(row["target_answer"]) == label for row in group_rows)
            support = sum(str(row["target_answer"]) == label for row in group_rows)
            per_label[label] = {"f1": _f1(tp, fp, fn), "support": support}
        macro_f1 = sum(item["f1"] for item in per_label.values()) / len(per_label) if per_label else 0.0
        class_recalls = []
        for label in labels:
            support = sum(str(row["target_answer"]) == label for row in group_rows)
            class_correct = sum(str(row["prediction"].get("answer")) == label and str(row["target_answer"]) == label for row in group_rows)
            class_recalls.append(0.0 if support == 0 else class_correct / support)
        confidence = [float(row["prediction"].get("confidence", 0)) for row in group_rows]
        result = {
            "model_id": model_id,
            "regime": regime,
            "disclosure": disclosure,
            "n": len(group_rows),
            "accuracy": correct / len(group_rows) if group_rows else 0.0,
            "macro_f1": macro_f1,
            "balanced_accuracy": sum(class_recalls) / len(class_recalls) if class_recalls else 0.0,
            "mean_confidence": sum(confidence) / len(confidence) if confidence else 0.0,
            "prediction_distribution": dict(Counter(str(row["prediction"].get("answer")) for row in group_rows)),
            "class_f1": per_label,
        }
        results.append(result)

    payload = {"metrics": results}
    if metrics_path is None:
        metrics_path = OUTPUT_DIR / "metrics.json"
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return payload


def _answer(row: dict[str, Any]) -> str:
    return str(row.get("prediction", {}).get("answer"))


def _confidence(row: dict[str, Any]) -> float:
    try:
        return float(row.get("prediction", {}).get("confidence", 0))
    except (TypeError, ValueError):
        return 0.0


def _row_metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    rows = [row for row in rows if row.get("target_answer") is not None]
    labels = sorted({str(row["target_answer"]) for row in rows} | {_answer(row) for row in rows})
    correct = sum(_answer(row) == str(row["target_answer"]) for row in rows)
    per_label = {}
    class_recalls = []
    for label in labels:
        tp = sum(_answer(row) == label and str(row["target_answer"]) == label for row in rows)
        fp = sum(_answer(row) == label and str(row["target_answer"]) != label for row in rows)
        fn = sum(_answer(row) != label and str(row["target_answer"]) == label for row in rows)
        support = sum(str(row["target_answer"]) == label for row in rows)
        per_label[label] = {"f1": _f1(tp, fp, fn), "support": support}
        class_recalls.append(0.0 if support == 0 else tp / support)
    confidence = [_confidence(row) for row in rows]
    return {
        "n": len(rows),
        "accuracy": correct / len(rows) if rows else 0.0,
        "macro_f1": sum(item["f1"] for item in per_label.values()) / len(per_label) if per_label else 0.0,
        "balanced_accuracy": sum(class_recalls) / len(class_recalls) if class_recalls else 0.0,
        "mean_confidence": sum(confidence) / len(confidence) if confidence else 0.0,
        "prediction_distribution": dict(Counter(_answer(row) for row in rows)),
        "class_f1": per_label,
    }


def _read_prediction_rows(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def evaluate_dual_order(
    primary_predictions: Path,
    secondary_predictions: Path,
    output_path: Path | None = None,
) -> dict[str, Any]:
    primary_rows = _read_prediction_rows(primary_predictions)
    secondary_rows = _read_prediction_rows(secondary_predictions)
    primary_by_key = {(row["respondent_id"], row["disclosure"]): row for row in primary_rows}
    secondary_by_key = {(row["respondent_id"], row["disclosure"]): row for row in secondary_rows}
    shared_keys = sorted(set(primary_by_key) & set(secondary_by_key))

    consensus_rows = []
    confidence_tiebreak_rows = []
    conflict_rows = []
    pairs_by_disclosure: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for key in shared_keys:
        primary = primary_by_key[key]
        secondary = secondary_by_key[key]
        pairs_by_disclosure[primary["disclosure"]].append((primary, secondary))
        if _answer(primary) == _answer(secondary):
            consensus_rows.append(primary)
            confidence_tiebreak_rows.append(primary)
        else:
            conflict_rows.append({
                "respondent_id": key[0],
                "disclosure": key[1],
                "primary_answer": _answer(primary),
                "secondary_answer": _answer(secondary),
                "target_answer": primary.get("target_answer"),
                "primary_confidence": _confidence(primary),
                "secondary_confidence": _confidence(secondary),
            })
            confidence_tiebreak_rows.append(primary if _confidence(primary) >= _confidence(secondary) else secondary)

    per_disclosure = {}
    for disclosure, pairs in sorted(pairs_by_disclosure.items()):
        primary_group = [primary for primary, _ in pairs]
        secondary_group = [secondary for _, secondary in pairs]
        consensus_group = [primary for primary, secondary in pairs if _answer(primary) == _answer(secondary)]
        tiebreak_group = [
            primary if _answer(primary) == _answer(secondary) or _confidence(primary) >= _confidence(secondary) else secondary
            for primary, secondary in pairs
        ]
        per_disclosure[disclosure] = {
            "n_pairs": len(pairs),
            "agreement_rate": len(consensus_group) / len(pairs) if pairs else 0.0,
            "conflict_rate": 1 - (len(consensus_group) / len(pairs)) if pairs else 0.0,
            "primary": _row_metrics(primary_group),
            "secondary": _row_metrics(secondary_group),
            "consensus": _row_metrics(consensus_group),
            "confidence_tiebreak": _row_metrics(tiebreak_group),
        }

    payload = {
        "primary_predictions": str(primary_predictions),
        "secondary_predictions": str(secondary_predictions),
        "n_primary_rows": len(primary_rows),
        "n_secondary_rows": len(secondary_rows),
        "n_pairs": len(shared_keys),
        "agreement_rate": len(consensus_rows) / len(shared_keys) if shared_keys else 0.0,
        "conflict_rate": len(conflict_rows) / len(shared_keys) if shared_keys else 0.0,
        "primary": _row_metrics([primary_by_key[key] for key in shared_keys]),
        "secondary": _row_metrics([secondary_by_key[key] for key in shared_keys]),
        "consensus": _row_metrics(consensus_rows),
        "confidence_tiebreak": _row_metrics(confidence_tiebreak_rows),
        "per_disclosure": per_disclosure,
        "conflicts": conflict_rows,
    }
    if output_path is None:
        output_path = OUTPUT_DIR / "dual_order_metrics.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return payload

