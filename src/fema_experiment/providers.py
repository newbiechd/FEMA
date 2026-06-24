from __future__ import annotations

import json
import os
import re
from pathlib import Path
import urllib.error
import urllib.request
from typing import Any


class ProviderError(RuntimeError):
    pass


def strip_thinking_text(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE).strip()


def parse_json_response(text: str) -> dict[str, Any]:
    cleaned = strip_thinking_text(text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def dry_run_completion(question: dict[str, Any], respondent_id: str) -> dict[str, Any]:
    allowed = question.get("allowed_answers") or ["yes", "no"]
    answer = allowed[0] if respondent_id.endswith("1") else allowed[-1]
    return {"answer": answer, "confidence": 0.5}


def chat_completion(
    *,
    provider_model: str,
    prompt: str,
    schema: dict[str, Any],
    regime: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    timeout = int(os.getenv("OPENAI_TIMEOUT_SECONDS", "120"))
    if not api_key:
        raise ProviderError("OPENAI_API_KEY is not set; use --dry-run for a local smoke test")
    if provider_model == "TODO":
        raise ProviderError("provider_model is TODO in configs/models.json")

    body: dict[str, Any] = {
        "model": provider_model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": regime["temperature"],
        "top_p": regime["top_p"],
        "max_tokens": regime["max_output_tokens"],
        "frequency_penalty": regime.get("frequency_penalty", 0),
        "presence_penalty": regime.get("presence_penalty", 0),
    }
    if isinstance(regime.get("seed"), int):
        body["seed"] = regime["seed"]
    if regime.get("response_format") == "json_schema":
        body["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "survey_prediction",
                "schema": schema,
                "strict": True,
            },
        }
    if regime.get("thinking"):
        body["extra_body"] = {
            "chat_template_kwargs": {"enable_thinking": True},
            "max_reasoning_tokens": regime.get("max_reasoning_tokens"),
        }
    else:
        body["extra_body"] = {"chat_template_kwargs": {"enable_thinking": False}}

    request = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise ProviderError(f"provider HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise ProviderError(f"provider request failed: {exc.reason}") from exc

    content = raw["choices"][0]["message"]["content"]
    return parse_json_response(content), raw



def _download_modelscope_model(model_id: str) -> str:
    try:
        from modelscope import snapshot_download
    except ImportError as exc:
        raise ProviderError(
            "ModelScope weights require the modelscope package; "
            "install with scripts/install_modelscope_deps.sh"
        ) from exc

    cache_dir = os.getenv("MODELSCOPE_CACHE", str(Path("models/modelscope").resolve()))
    revision = os.getenv("MODELSCOPE_REVISION")
    kwargs: dict[str, Any] = {"model_id": model_id, "cache_dir": cache_dir}
    if revision:
        kwargs["revision"] = revision
    try:
        return str(snapshot_download(**kwargs))
    except Exception as exc:
        raise ProviderError(
            f"failed to download ModelScope model {model_id!r}. "
            "If the repository ID differs, set MODELSCOPE_MODEL_ID, or pre-download "
            "the model and set LOCAL_MODEL_ID=/path/to/model."
        ) from exc


def _resolve_local_model_source(provider_model: str) -> str:
    cache_key = "|".join(
        [
            provider_model,
            os.getenv("LOCAL_MODEL_ID", ""),
            os.getenv("MODELSCOPE_MODEL_ID", ""),
            os.getenv("MODELSCOPE_REVISION", ""),
        ]
    )
    if cache_key in _SOURCE_CACHE:
        return _SOURCE_CACHE[cache_key]
    local_override = os.getenv("LOCAL_MODEL_ID")
    if local_override:
        resolved = local_override
    else:
        modelscope_override = os.getenv("MODELSCOPE_MODEL_ID")
        if modelscope_override:
            resolved = _download_modelscope_model(modelscope_override)
        elif provider_model.startswith("modelscope:"):
            resolved = _download_modelscope_model(provider_model.split(":", 1)[1])
        elif provider_model == "TODO":
            resolved = _download_modelscope_model("Qwen/Qwen3.5-0.8B")
        else:
            resolved = provider_model
    _SOURCE_CACHE[cache_key] = resolved
    return resolved

_SOURCE_CACHE: dict[str, str] = {}
_LOCAL_CACHE: dict[str, tuple[Any, Any]] = {}


def _load_local_model(model_name_or_path: str) -> tuple[Any, Any]:
    model_name_or_path = _resolve_local_model_source(model_name_or_path)
    if model_name_or_path in _LOCAL_CACHE:
        return _LOCAL_CACHE[model_name_or_path]
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise ProviderError(
            "local-transformers backend requires torch and transformers; "
            "install with scripts/install_local_gpu_deps.sh"
        ) from exc

    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name_or_path, trust_remote_code=True)
        dtype = torch.bfloat16 if torch.cuda.is_available() else "auto"
        model = AutoModelForCausalLM.from_pretrained(
            model_name_or_path,
            torch_dtype=dtype,
            trust_remote_code=True,
        )
        if torch.cuda.is_available():
            device = os.getenv("LOCAL_TRANSFORMERS_DEVICE", "cuda:0")
            model.to(device)
    except Exception as exc:
        raise ProviderError(
            f"failed to load local model {model_name_or_path!r}. "
            "For ModelScope, check MODELSCOPE_MODEL_ID and network access; "
            "for an already downloaded model, set LOCAL_MODEL_ID=/path/to/model."
        ) from exc
    model.eval()
    _LOCAL_CACHE[model_name_or_path] = (tokenizer, model)
    return tokenizer, model


def _build_chat_text(tokenizer: Any, prompt: str, thinking: bool) -> str:
    messages = [{"role": "user", "content": prompt}]
    try:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=thinking,
        )
    except TypeError:
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)


def local_transformers_completion(
    *,
    provider_model: str,
    prompt: str,
    schema: dict[str, Any],
    regime: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    del schema
    tokenizer, model = _load_local_model(provider_model)

    try:
        import torch
    except ImportError as exc:
        raise ProviderError("torch is required for local-transformers backend") from exc

    if isinstance(regime.get("seed"), int):
        torch.manual_seed(regime["seed"])
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(regime["seed"])

    text = _build_chat_text(tokenizer, prompt, bool(regime.get("thinking")))
    inputs = tokenizer([text], return_tensors="pt")
    device = next(model.parameters()).device
    inputs = {key: value.to(device) for key, value in inputs.items()}
    do_sample = float(regime.get("temperature", 0)) > 0
    generation_kwargs = {
        "max_new_tokens": int(regime.get("max_output_tokens", 128)),
        "do_sample": do_sample,
        "pad_token_id": tokenizer.eos_token_id,
    }
    if do_sample:
        generation_kwargs["temperature"] = float(regime["temperature"])
        generation_kwargs["top_p"] = float(regime.get("top_p", 1.0))

    with torch.inference_mode():
        output_ids = model.generate(**inputs, **generation_kwargs)
    generated_ids = output_ids[0, inputs["input_ids"].shape[-1] :]
    text_out = tokenizer.decode(generated_ids, skip_special_tokens=True).strip()
    parsed = parse_json_response(text_out)
    raw = {
        "backend": "local-transformers",
        "model": provider_model,
        "generated_text": text_out,
        "input_tokens": int(inputs["input_ids"].shape[-1]),
        "output_tokens": int(generated_ids.shape[-1]),
        "cuda_available": bool(torch.cuda.is_available()),
    }
    if torch.cuda.is_available():
        raw["max_memory_allocated_bytes"] = int(torch.cuda.max_memory_allocated())
    return parsed, raw


def local_transformers_batch_completions(
    *,
    provider_model: str,
    prompts: list[str],
    schemas: list[dict[str, Any]],
    regime: dict[str, Any],
) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    del schemas
    tokenizer, model = _load_local_model(provider_model)
    try:
        import torch
    except ImportError as exc:
        raise ProviderError("torch is required for local-transformers backend") from exc

    if isinstance(regime.get("seed"), int):
        torch.manual_seed(regime["seed"])
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(regime["seed"])

    old_padding_side = getattr(tokenizer, "padding_side", "right")
    tokenizer.padding_side = "left"
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    texts = [_build_chat_text(tokenizer, prompt, bool(regime.get("thinking"))) for prompt in prompts]
    inputs = tokenizer(texts, return_tensors="pt", padding=True)
    device = next(model.parameters()).device
    inputs = {key: value.to(device) for key, value in inputs.items()}
    do_sample = float(regime.get("temperature", 0)) > 0
    generation_kwargs = {
        "max_new_tokens": int(regime.get("max_output_tokens", 128)),
        "do_sample": do_sample,
        "pad_token_id": tokenizer.pad_token_id,
        "eos_token_id": tokenizer.eos_token_id,
    }
    if do_sample:
        generation_kwargs["temperature"] = float(regime["temperature"])
        generation_kwargs["top_p"] = float(regime.get("top_p", 1.0))

    with torch.inference_mode():
        output_ids = model.generate(**inputs, **generation_kwargs)
    prompt_width = inputs["input_ids"].shape[-1]
    results: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for idx in range(len(prompts)):
        generated_ids = output_ids[idx, prompt_width:]
        text_out = tokenizer.decode(generated_ids, skip_special_tokens=True).strip()
        parsed = parse_json_response(text_out)
        raw = {
            "backend": "local-transformers-batch",
            "model": provider_model,
            "generated_text": text_out,
            "input_tokens": int(inputs["attention_mask"][idx].sum().item()),
            "output_tokens": int(generated_ids.shape[-1]),
            "batch_size": len(prompts),
            "cuda_available": bool(torch.cuda.is_available()),
        }
        if torch.cuda.is_available():
            raw["max_memory_allocated_bytes"] = int(torch.cuda.max_memory_allocated())
        results.append((parsed, raw))
    tokenizer.padding_side = old_padding_side
    return results
