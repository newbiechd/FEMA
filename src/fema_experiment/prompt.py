from __future__ import annotations

import json
from typing import Any


DISCLOSURE_ORDER = ["D0", "D1", "D2", "D3"]


def cumulative_profile(respondent: dict[str, Any], disclosure_id: str) -> dict[str, Any]:
    if disclosure_id not in DISCLOSURE_ORDER:
        raise ValueError(f"unknown disclosure level: {disclosure_id}")
    disclosures = respondent.get("disclosures", {})
    profile: dict[str, Any] = {}
    for level in DISCLOSURE_ORDER[: DISCLOSURE_ORDER.index(disclosure_id) + 1]:
        profile.update(disclosures.get(level, {}))
    profile.pop("target_answer", None)
    profile.pop("target_answer_hidden", None)
    return profile


def json_schema_for_question(question: dict[str, Any]) -> dict[str, Any]:
    question_type = question.get("type", "binary")
    allowed = question.get("allowed_answers", [])
    answer_schema: dict[str, Any]
    if question_type == "likert":
        answer_schema = {"type": "integer", "minimum": 1, "maximum": 5}
    elif allowed:
        answer_schema = {"type": "string", "enum": allowed}
    else:
        answer_schema = {"type": "string"}
    return {
        "type": "object",
        "properties": {
            "answer": answer_schema,
            "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        },
        "required": ["answer", "confidence"],
        "additionalProperties": False,
    }


def build_prompt(respondent: dict[str, Any], disclosure_id: str) -> tuple[str, dict[str, Any]]:
    profile = cumulative_profile(respondent, disclosure_id)
    question = respondent["target_question"]
    schema = json_schema_for_question(question)
    prompt = f"""You are given a respondent profile from a disaster preparedness survey.
Your task is to predict the respondent's answer to the target survey question.
Use only the information provided.
Return JSON only. Do not explain.

Respondent profile:
{json.dumps(profile, ensure_ascii=False, indent=2, sort_keys=True)}

Target question:
{question["text"]}

Allowed answers:
{json.dumps(question.get("allowed_answers", []), ensure_ascii=False)}

Return exactly:
{{
  "answer": "...",
  "confidence": 0.0
}}"""
    return prompt, schema
