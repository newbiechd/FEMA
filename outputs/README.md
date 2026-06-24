# Outputs

This directory keeps retained main experiment runs.

## Main Experiments

| Run | Directory | Description |
|---|---|---|
| Qwen3.5-0.8B clean main | `outputs/main_experiments/clean_main/` | D3 derived leakage variables removed; D2 raw target-adjacent predictors retained. |
| Qwen3.5-0.8B strict no-actions | `outputs/main_experiments/strict_no_actions/` | D3 derived leakage variables removed; D2 target-adjacent raw action/resource variables also removed. |
| Qwen3.5-2B strict no-actions | `outputs/main_experiments/strict_no_actions/` | Same strict no-actions口径, used for dense scaling comparison. |
| Qwen3.5-4B strict no-actions | `outputs/main_experiments/strict_no_actions/` | Same strict no-actions口径; weaker than 2B in this run due to strong NO bias. |
| Label-order diagnostics | `outputs/main_experiments/strict_no_actions/label_order_diagnostic_report.md` | Small-window prompt/schema sensitivity check for 0.8B, 2B, and 4B. |
| Protocol-fix limit128 | `outputs/main_experiments/strict_no_actions/protocol_fix_limit128_report.md` | Dual-order YES/NO vs NO/YES stability check for 2B and 4B on 128 respondents; reproducible via `dual-order-evaluate`. |

Each run directory contains:

- prediction JSONL
- metrics JSON
- Markdown report

Temporary dry-run, speed-test, pilot, terminal-test, and interrupted partial outputs were removed.
