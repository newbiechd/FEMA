from __future__ import annotations

import argparse
from pathlib import Path

from .config import DATA_DIR, OUTPUT_DIR, load_disclosure_levels, load_models, load_regimes
from .data_prep import convert_csv_to_jsonl, validate_jsonl
from .metrics import evaluate_dual_order, evaluate_predictions
from .runner import run_experiment


def validate() -> None:
    models = load_models()
    regimes = load_regimes()
    disclosures = load_disclosure_levels()
    model_ids = [model["model_id"] for model in models]
    if len(model_ids) != len(set(model_ids)):
        raise SystemExit("duplicate model_id in configs/models.json")
    if [level["id"] for level in disclosures] != ["D0", "D1", "D2", "D3"]:
        raise SystemExit("disclosure levels must be D0, D1, D2, D3")
    for required in ["main", "low_temp", "thinking"]:
        if required not in regimes:
            raise SystemExit(f"missing regime: {required}")
    print(f"OK: {len(models)} models, {len(regimes)} regimes, {len(disclosures)} disclosure levels")


def main() -> None:
    parser = argparse.ArgumentParser(description="FEMA LLM experiment runner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("validate")

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--data", type=Path, default=DATA_DIR / "respondents.sample.jsonl")
    run_parser.add_argument("--output", type=Path, default=OUTPUT_DIR / "predictions.jsonl")
    run_parser.add_argument("--regime", default="main", choices=["main", "low_temp", "thinking"])
    run_parser.add_argument("--models", nargs="*", default=None)
    run_parser.add_argument("--limit", type=int, default=None)
    run_parser.add_argument("--dry-run", action="store_true")
    run_parser.add_argument("--batch-size", type=int, default=1)

    prepare_parser = subparsers.add_parser("prepare-csv")
    prepare_parser.add_argument("--input", type=Path, required=True)
    prepare_parser.add_argument("--mapping", type=Path, default=Path("configs/data_mapping.example.json"))
    prepare_parser.add_argument("--output", type=Path, default=DATA_DIR / "processed/respondents.jsonl")
    prepare_parser.add_argument("--limit", type=int, default=None)

    data_parser = subparsers.add_parser("validate-data")
    data_parser.add_argument("--data", type=Path, default=DATA_DIR / "processed/respondents.jsonl")

    eval_parser = subparsers.add_parser("evaluate")
    eval_parser.add_argument("--predictions", type=Path, default=OUTPUT_DIR / "predictions.jsonl")
    eval_parser.add_argument("--output", type=Path, default=OUTPUT_DIR / "metrics.json")

    dual_parser = subparsers.add_parser("dual-order-evaluate")
    dual_parser.add_argument("--primary", type=Path, required=True)
    dual_parser.add_argument("--secondary", type=Path, required=True)
    dual_parser.add_argument("--output", type=Path, default=OUTPUT_DIR / "dual_order_metrics.json")

    args = parser.parse_args()
    if args.command == "validate":
        validate()
    elif args.command == "prepare-csv":
        count = convert_csv_to_jsonl(
            input_csv=args.input,
            mapping_path=args.mapping,
            output_jsonl=args.output,
            limit=args.limit,
        )
        print(f"wrote {count} respondents to {args.output}")
    elif args.command == "validate-data":
        summary = validate_jsonl(args.data)
        print(summary)
    elif args.command == "run":
        count = run_experiment(
            data_path=args.data,
            output_path=args.output,
            regime_name=args.regime,
            model_ids=args.models,
            limit=args.limit,
            dry_run=args.dry_run,
            batch_size=args.batch_size,
        )
        print(f"wrote {count} prediction rows to {args.output}")
    elif args.command == "evaluate":
        payload = evaluate_predictions(args.predictions, args.output)
        print(f"wrote {len(payload['metrics'])} metric rows to {args.output}")
    elif args.command == "dual-order-evaluate":
        payload = evaluate_dual_order(args.primary, args.secondary, args.output)
        print(f"wrote dual-order metrics for {payload['n_pairs']} pairs to {args.output}")


if __name__ == "__main__":
    main()
