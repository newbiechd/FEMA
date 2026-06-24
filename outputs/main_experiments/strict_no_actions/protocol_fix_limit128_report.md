# Protocol-Fix Limit128 Report

日期：2026-06-23

数据口径：`strict no-actions`

窗口：前 128 个 respondents，共 512 个 respondent-disclosure pair。每个 pair 分别运行 `YES,NO` 与 `NO,YES` 两种标签顺序。

目的：验证双顺序协议是否能揭示并控制当前 prompt/schema 的标签顺序敏感性。

## 1. 总览

| Model | Pair 数 | Agreement | Conflict | YES,NO Macro-F1 | NO,YES Macro-F1 | Consensus Coverage | Consensus Macro-F1 | Confidence-Tiebreak Macro-F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3.5-2B | 512 | 0.7480 | 0.2520 | 0.5499 | 0.5550 | 0.7480 | 0.5795 | 0.5557 |
| Qwen3.5-4B | 512 | 0.8105 | 0.1895 | 0.4505 | 0.5358 | 0.8105 | 0.4820 | 0.4874 |

说明：`Consensus` 只保留两个顺序预测一致的 pair；`Confidence-Tiebreak` 在冲突时选择 confidence 较高的一侧，仅作诊断，因为当前 confidence 跨模型/顺序并不完全可靠。

## 2. 分披露层

### Qwen3.5-2B

| Disclosure | Agreement | YES,NO Dist | NO,YES Dist | YES,NO Macro-F1 | NO,YES Macro-F1 | Consensus n | Consensus Macro-F1 | Confidence-Tiebreak Macro-F1 |
|---|---:|---|---|---:|---:|---:|---:|---:|
| D0 | 1.0000 | NO=128 | NO=128 | 0.3263 | 0.3263 | 128 | 0.3263 | 0.3263 |
| D1 | 0.4609 | NO=103, YES=25 | NO=34, YES=94 | 0.5482 | 0.4667 | 59 | 0.5922 | 0.4667 |
| D2 | 0.8594 | NO=68, YES=60 | NO=50, YES=78 | 0.5937 | 0.6667 | 110 | 0.6544 | 0.6521 |
| D3 | 0.6719 | NO=63, YES=65 | NO=21, YES=107 | 0.6013 | 0.5097 | 86 | 0.5905 | 0.5436 |

### Qwen3.5-4B

| Disclosure | Agreement | YES,NO Dist | NO,YES Dist | YES,NO Macro-F1 | NO,YES Macro-F1 | Consensus n | Consensus Macro-F1 | Confidence-Tiebreak Macro-F1 |
|---|---:|---|---|---:|---:|---:|---:|---:|
| D0 | 1.0000 | NO=128 | NO=128 | 0.3263 | 0.3263 | 128 | 0.3263 | 0.3263 |
| D1 | 0.8359 | NO=127, YES=1 | NO=106, YES=22 | 0.3430 | 0.5152 | 107 | 0.3649 | 0.3430 |
| D2 | 0.6953 | NO=99, YES=29 | NO=60, YES=68 | 0.5230 | 0.5929 | 89 | 0.5936 | 0.5856 |
| D3 | 0.7109 | NO=99, YES=29 | NO=62, YES=66 | 0.5397 | 0.5621 | 91 | 0.5835 | 0.5586 |

## 3. 结论

1. 双顺序协议确认了标签顺序敏感性在 128 respondent 窗口上仍然存在，不是前 32 respondent 的偶然现象。
2. `Consensus-only` 可以作为保守、顺序鲁棒的指标，但会牺牲覆盖率；因此它适合报告为稳定子集表现，而不宜单独替代全量指标。
3. `Confidence-Tiebreak` 覆盖完整，但依赖模型输出的 confidence；目前 4B confidence 曾出现接近 0 的异常，应先做校准再将它作为主协议。
4. 推荐下一步实现正式的双顺序评估管线：每个样本运行两个标签顺序，报告 full-order 指标、agreement/conflict、consensus-only 指标，并将冲突样本单独分析。

## 4. 文件

- `outputs/scratch/protocol_fix_limit128/qwen35_2b_strict_no_yes_limit128.jsonl`
- `outputs/scratch/protocol_fix_limit128/qwen35_2b_strict_yes_no_limit128.jsonl`
- `outputs/scratch/protocol_fix_limit128/qwen35_4b_strict_no_yes_limit128.jsonl`
- `outputs/scratch/protocol_fix_limit128/qwen35_4b_strict_yes_no_limit128.jsonl`
- `outputs/scratch/protocol_fix_limit128/qwen35_2b_strict_no_yes_limit128_metrics.json`
- `outputs/scratch/protocol_fix_limit128/qwen35_2b_strict_yes_no_limit128_metrics.json`
- `outputs/scratch/protocol_fix_limit128/qwen35_4b_strict_no_yes_limit128_metrics.json`
- `outputs/scratch/protocol_fix_limit128/qwen35_4b_strict_yes_no_limit128_metrics.json`
- `outputs/main_experiments/strict_no_actions/protocol_fix_limit128_summary.json`
- `outputs/main_experiments/strict_no_actions/qwen35_2b_protocol_fix_limit128_dual_order_metrics.json`
- `outputs/main_experiments/strict_no_actions/qwen35_4b_protocol_fix_limit128_dual_order_metrics.json`

## 5. Formal CLI Reproduction

本报告的双顺序汇总逻辑已固化到 CLI：

```bash
PYTHONPATH=src .venv/bin/python -m fema_experiment.cli dual-order-evaluate \
  --primary outputs/scratch/protocol_fix_limit128/qwen35_2b_strict_yes_no_limit128.jsonl \
  --secondary outputs/scratch/protocol_fix_limit128/qwen35_2b_strict_no_yes_limit128.jsonl \
  --output outputs/main_experiments/strict_no_actions/qwen35_2b_protocol_fix_limit128_dual_order_metrics.json

PYTHONPATH=src .venv/bin/python -m fema_experiment.cli dual-order-evaluate \
  --primary outputs/scratch/protocol_fix_limit128/qwen35_4b_strict_yes_no_limit128.jsonl \
  --secondary outputs/scratch/protocol_fix_limit128/qwen35_4b_strict_no_yes_limit128.jsonl \
  --output outputs/main_experiments/strict_no_actions/qwen35_4b_protocol_fix_limit128_dual_order_metrics.json
```

