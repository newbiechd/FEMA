# Label Order Diagnostic Report

日期：2026-06-23

数据口径：`strict no-actions`

诊断窗口：前 32 个 respondents，共 128 条预测（32 respondents x D0-D3）。

目的：检查当前二分类目标 `B4` 的 prompt/schema 是否对 `Allowed answers` 的顺序敏感。主实验使用数据映射中的原始顺序；诊断将 allowed answers 改为 `["NO", "YES"]`，其他设置保持一致。

## 1. 总体分布变化

| Model | 主实验同窗口分布 | `NO, YES` 诊断分布 | answer 变化条数 |
|---|---:|---:|---:|
| Qwen3.5-0.8B | YES=112, NO=16 | YES=83, NO=45 | 29/128 |
| Qwen3.5-2B | NO=91, YES=37 | NO=60, YES=68 | 31/128 |
| Qwen3.5-4B | NO=116, YES=12 | NO=91, YES=37 | 25/128 |

## 2. 分披露层分布

### Qwen3.5-0.8B

| Disclosure | 主实验同窗口 | `NO, YES` 诊断 |
|---|---:|---:|
| D0 | YES=32 | NO=11, YES=21 |
| D1 | NO=8, YES=24 | NO=25, YES=7 |
| D2 | YES=25, NO=7 | YES=24, NO=8 |
| D3 | YES=31, NO=1 | YES=31, NO=1 |

### Qwen3.5-2B

| Disclosure | 主实验同窗口 | `NO, YES` 诊断 |
|---|---:|---:|
| D0 | NO=32 | NO=32 |
| D1 | NO=26, YES=6 | NO=8, YES=24 |
| D2 | NO=18, YES=14 | YES=17, NO=15 |
| D3 | YES=17, NO=15 | YES=27, NO=5 |

### Qwen3.5-4B

| Disclosure | 主实验同窗口 | `NO, YES` 诊断 |
|---|---:|---:|
| D0 | NO=32 | NO=32 |
| D1 | NO=32 | NO=25, YES=7 |
| D2 | NO=26, YES=6 | NO=18, YES=14 |
| D3 | NO=26, YES=6 | YES=16, NO=16 |

## 3. 诊断指标

### Qwen3.5-0.8B `NO, YES`

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Prediction Distribution |
|---|---:|---:|---:|---:|---|
| D0 | 32 | 0.4062 | 0.4057 | 0.4417 | NO=11, YES=21 |
| D1 | 32 | 0.6562 | 0.5883 | 0.5917 | NO=25, YES=7 |
| D2 | 32 | 0.5000 | 0.4921 | 0.5667 | NO=8, YES=24 |
| D3 | 32 | 0.3438 | 0.2558 | 0.4583 | NO=1, YES=31 |

### Qwen3.5-2B `NO, YES`

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Prediction Distribution |
|---|---:|---:|---:|---:|---|
| D0 | 32 | 0.6250 | 0.3846 | 0.5000 | NO=32 |
| D1 | 32 | 0.3750 | 0.3651 | 0.4333 | NO=8, YES=24 |
| D2 | 32 | 0.7188 | 0.7163 | 0.7417 | NO=15, YES=17 |
| D3 | 32 | 0.4062 | 0.3764 | 0.4917 | NO=5, YES=27 |

### Qwen3.5-4B `NO, YES`

| Disclosure | n | Accuracy | Macro-F1 | Balanced Accuracy | Prediction Distribution |
|---|---:|---:|---:|---:|---|
| D0 | 32 | 0.6250 | 0.3846 | 0.5000 | NO=32 |
| D1 | 32 | 0.6562 | 0.5883 | 0.5917 | NO=25, YES=7 |
| D2 | 32 | 0.6250 | 0.6113 | 0.6167 | NO=18, YES=14 |
| D3 | 32 | 0.6250 | 0.6190 | 0.6333 | NO=16, YES=16 |

## 4. 结论

三个已完成的 Qwen3.5 dense scaling 点都存在标签顺序敏感性，且变化幅度达到 25-31/128 条。当前单一 allowed-answer 顺序的主实验结果可以作为第一轮结果保留，但不宜直接作为最终规模效应结论。

关键判断：

1. 4B 的强 `NO` 偏置不是 batch size 导致；answer-only 与 label-order 诊断均能改变其预测分布。
2. 2B 虽然在主实验中表现最好，但同样对标签顺序敏感，尤其 D1 和 D3。
3. 0.8B 原主实验偏 `YES`，改成 `NO, YES` 后明显回落，说明标签顺序影响不是单向的。
4. 后续正式实验应加入标签顺序鲁棒性控制，例如双顺序复跑、顺序平衡抽样，或专门的二分类校准模板。

## 5. 建议下一步

建议先不要直接扩大到 9B。下一步优先做一个小规模 protocol-fix 实验：在同一 32 或 128 respondent 窗口上测试顺序平衡/双顺序聚合方案，确认协议稳定后再决定是否对 2B、4B 或更大模型做全量复跑。

相关文件：

- `outputs/scratch/qwen35_08b_strict_label_order_no_yes_limit32.jsonl`
- `outputs/scratch/qwen35_08b_strict_label_order_no_yes_limit32_metrics.json`
- `outputs/scratch/qwen35_2b_strict_label_order_no_yes_limit32.jsonl`
- `outputs/scratch/qwen35_2b_strict_label_order_no_yes_limit32_metrics.json`
- `outputs/scratch/qwen35_4b_strict_label_order_no_yes_limit32.jsonl`
- `outputs/scratch/qwen35_4b_strict_label_order_no_yes_limit32_metrics.json`
